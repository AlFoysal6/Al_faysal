#!/usr/bin/env python3
"""
crawl_site.py — CRO signal extractor for CRO Revenue Autopilot.

Fetches a site's key revenue pages and extracts the raw evidence needed to score
the Five Pillars. It does NOT judge anything. It reports what is present, what is
absent, and where it sits on the page. Judgement is the model's job — this script
exists so that judgement is grounded in what the page actually says rather than in
what an ecommerce site of that category usually says.

Usage:
    python3 crawl_site.py https://example.com --out crawl.json
    python3 crawl_site.py https://example.com --out crawl.json --max-pages 8
    python3 crawl_site.py https://example.com --out crawl.json --pages https://example.com/products/x

Output: a JSON file plus a short human-readable summary on stdout.

Dependencies: requests, beautifulsoup4. Install with:
    pip install requests beautifulsoup4 --break-system-packages
"""

import argparse
import json
import re
import sys
import time
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    sys.exit(
        "Missing dependencies. Run:\n"
        "  pip install requests beautifulsoup4 --break-system-packages"
    )

# A real mobile UA. Most ecommerce sites serve different markup, different popup
# behaviour and different buy-box ordering to mobile, and mobile is usually where
# the revenue and the friction both live — so this is the default view.
MOBILE_UA = (
    "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
)
DESKTOP_UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
)

TIMEOUT = 20

# ---------------------------------------------------------------------------
# Signal dictionaries.
# These are deliberately broad. A false positive that the model can dismiss by
# reading the surrounding text is cheaper than a false negative that makes the
# model claim a site has no guarantee when it has one three words from a match.
# ---------------------------------------------------------------------------

TRUST_PATTERNS = {
    "money_back_guarantee": r"(money[- ]back|satisfaction guarantee|risk[- ]free|refund guarantee|\d+[- ]day guarantee|love it or)",
    "free_returns": r"(free returns?|easy returns?|hassle[- ]free returns?|free exchanges?)",
    "free_shipping": r"free (shipping|delivery)",
    "secure_checkout": r"(secure checkout|ssl|256[- ]bit|encrypted|safe checkout)",
    "warranty": r"(lifetime warranty|\d+[- ]year warranty|warranty included)",
    "made_in": r"(made in (the )?(usa|uk|canada|australia|italy|germany))",
    "certifications": r"(fda[- ]approved|gmp|organic certified|usda|cruelty[- ]free|vegan certified|b corp|third[- ]party tested|clinically (tested|proven))",
    "as_seen_in": r"(as seen (in|on)|featured in|press|forbes|vogue|techcrunch|new york times)",
}

SOCIAL_PROOF_PATTERNS = {
    "star_rating": r"(\d\.\d)\s*(out of 5|/\s*5|stars?)",
    "review_count": r"([\d,]{2,})\+?\s*(reviews?|ratings?|verified reviews?)",
    "customer_count": r"([\d,]{3,})\+?\s*(happy |satisfied |)(customers?|users?|people|sold)",
    "ugc_marker": r"(customer photos?|as worn by|real customers?|#\w+ on instagram|tagged us)",
    "testimonial_marker": r"(what (our )?customers? (are )?say|testimonial|reviewed by|verified buyer|verified purchase)",
}

URGENCY_PATTERNS = {
    "scarcity": r"(only \d+ left|low stock|almost (sold )?out|selling fast|\d+ in stock|limited stock)",
    "time_scarcity": r"(ends (today|tonight|soon)|limited time|today only|\d+:\d+:\d+|hurry|last chance|sale ends)",
    "shipping_deadline": r"(order (within|in the next)|ships? (today|tomorrow)|get it by|arrives by|cut[- ]?off)",
}

OFFER_PATTERNS = {
    "bundle": r"(bundle|buy \d+ get|save when you buy|kit|set of \d|multi[- ]pack|value pack|frequently bought)",
    "threshold": r"(free shipping (on )?(orders? )?(over|above|\$)|spend \$?\d+|orders? over \$?\d+|\$\d+\+? orders?)",
    "free_gift": r"(free gift|gift with purchase|complimentary|free (bonus|sample|ebook|guide|shipping bag))",
    "subscription": r"(subscribe (and|&) save|subscription|auto[- ]?(ship|deliver)|recurring|save \d+% every)",
    "discount_code": r"(use code|promo code|coupon|discount code|\b\d{1,2}% off\b)",
    "bnpl": r"(klarna|afterpay|affirm|sezzle|shop pay installments?|zip\b|4 interest[- ]free|pay in 4|split into)",
}

CTA_PATTERNS = r"(add to (cart|bag)|buy now|shop now|get yours|order now|add to basket|start (now|here)|claim|checkout|subscribe|get started|try (it|now)|book (a|now))"

POPUP_HINTS = {
    "klaviyo": r"klaviyo",
    "privy": r"privy",
    "justuno": r"justuno",
    "optimonk": r"optimonk",
    "omnisend": r"omnisend",
    "attentive": r"attentivemobile|attn\.tv",
    "postscript": r"postscript",
    "mailchimp": r"(mailchimp|mc\.js|list-manage)",
    "wisepops": r"wisepops",
    "generic_modal": r"(exit[- ]intent|newsletter[- ]?(popup|modal)|subscribe[- ]?modal|popup)",
}

ANALYTICS_HINTS = {
    "ga4": r"(gtag/js\?id=G-|googletagmanager\.com/gtag)",
    "gtm": r"googletagmanager\.com/gtm\.js",
    "meta_pixel": r"(connect\.facebook\.net|fbevents\.js|fbq\()",
    "tiktok_pixel": r"(analytics\.tiktok\.com|ttq\.)",
    "hotjar": r"(static\.hotjar\.com|hjid)",
    "clarity": r"clarity\.ms",
    "fullstory": r"(fullstory\.com|FS\.identify)",
    "lucky_orange": r"luckyorange",
    "posthog": r"(posthog|app\.posthog\.com)",
    "mixpanel": r"mixpanel",
    "amplitude": r"amplitude",
    "triplewhale": r"triplewhale",
    "northbeam": r"northbeam",
    "yotpo": r"yotpo",
    "judgeme": r"judge\.me",
    "okendo": r"okendo",
    "stamped": r"stamped\.io",
    "loox": r"loox",
    "rebuy": r"rebuyengine",
    "zipify": r"zipify",
    "gorgias": r"gorgias",
    "zendesk": r"(zendesk|zdassets)",
    "intercom": r"intercom",
}

PLATFORM_HINTS = {
    "shopify": r"(cdn\.shopify\.com|Shopify\.theme|myshopify\.com|shopify-section)",
    "woocommerce": r"(woocommerce|wp-content/plugins/woocommerce)",
    "bigcommerce": r"(bigcommerce|cdn\d+\.bigcommerce)",
    "magento": r"(magento|mage/)",
    "squarespace": r"(squarespace|static1\.squarespace)",
    "wix": r"(wix\.com|wixstatic)",
    "webflow": r"(webflow|assets\.website-files)",
    "salesforce_cc": r"(demandware|salesforce commerce)",
}


def compile_all(d):
    return {k: re.compile(v, re.I) for k, v in d.items()}


TRUST_RX = compile_all(TRUST_PATTERNS)
PROOF_RX = compile_all(SOCIAL_PROOF_PATTERNS)
URGENCY_RX = compile_all(URGENCY_PATTERNS)
OFFER_RX = compile_all(OFFER_PATTERNS)
POPUP_RX = compile_all(POPUP_HINTS)
ANALYTICS_RX = compile_all(ANALYTICS_HINTS)
PLATFORM_RX = compile_all(PLATFORM_HINTS)
CTA_RX = re.compile(CTA_PATTERNS, re.I)


def find_hits(rx_map, text, want_match=False):
    """Return dict of signal -> first matching snippet (or True)."""
    out = {}
    for name, rx in rx_map.items():
        m = rx.search(text)
        if m:
            if want_match:
                start = max(0, m.start() - 60)
                end = min(len(text), m.end() + 60)
                out[name] = re.sub(r"\s+", " ", text[start:end]).strip()
            else:
                out[name] = True
    return out


def fetch(url, ua, session):
    t0 = time.time()
    try:
        r = session.get(
            url,
            headers={
                "User-Agent": ua,
                "Accept": "text/html,application/xhtml+xml",
                "Accept-Language": "en-US,en;q=0.9",
            },
            timeout=TIMEOUT,
        )
        elapsed = round(time.time() - t0, 2)
        return {
            "ok": r.status_code < 400,
            "status": r.status_code,
            "final_url": r.url,
            "html": r.text,
            "bytes": len(r.content),
            "ttfb_total_seconds": elapsed,
            "server": r.headers.get("server"),
            "cache_control": r.headers.get("cache-control"),
        }
    except Exception as e:
        return {
            "ok": False,
            "status": None,
            "final_url": url,
            "html": "",
            "bytes": 0,
            "ttfb_total_seconds": round(time.time() - t0, 2),
            "error": f"{type(e).__name__}: {e}",
        }


def visible_text(soup):
    for tag in soup(["script", "style", "noscript", "svg", "template"]):
        tag.decompose()
    return re.sub(r"\n{2,}", "\n", soup.get_text("\n", strip=True))


def above_fold_text(soup, chars=1200):
    """Approximate what a visitor reads before scrolling.

    Not pixel-accurate — no renderer here — but the first ~1200 characters of body
    text after nav is a workable proxy for the hero, and it is where the Gator
    decides whether to keep reading. Reported separately so the model can judge
    whether the dream outcome actually appears before the fold or is buried.
    """
    body = soup.body or soup
    txt = re.sub(r"\s+", " ", body.get_text(" ", strip=True))
    return txt[:chars]


def extract_page(url, html, meta):
    soup = BeautifulSoup(html, "html.parser")
    raw = html
    text = visible_text(BeautifulSoup(html, "html.parser"))
    lowered = text.lower()

    headings = {
        f"h{i}": [
            re.sub(r"\s+", " ", h.get_text(" ", strip=True))[:220]
            for h in soup.find_all(f"h{i}")
        ][:12]
        for i in range(1, 4)
    }

    # CTAs: buttons, links and inputs whose label reads like a conversion action.
    ctas = []
    for el in soup.find_all(["button", "a", "input"]):
        label = (
            el.get("value")
            or el.get("aria-label")
            or el.get_text(" ", strip=True)
            or ""
        )
        label = re.sub(r"\s+", " ", label).strip()
        if label and CTA_RX.search(label) and len(label) < 60:
            ctas.append(label)
    # dedupe, preserve order
    seen = set()
    ctas = [c for c in ctas if not (c.lower() in seen or seen.add(c.lower()))][:20]

    forms = []
    for f in soup.find_all("form"):
        fields = [
            {
                "type": (i.get("type") or i.name),
                "name": i.get("name"),
                "placeholder": i.get("placeholder"),
                "required": i.has_attr("required"),
            }
            for i in f.find_all(["input", "select", "textarea"])
            if (i.get("type") or "") not in ("hidden",)
        ]
        if fields:
            forms.append({"action": f.get("action"), "field_count": len(fields), "fields": fields[:15]})

    imgs = soup.find_all("img")
    lazy = sum(1 for i in imgs if i.get("loading") == "lazy")
    no_alt = sum(1 for i in imgs if not (i.get("alt") or "").strip())

    viewport = soup.find("meta", attrs={"name": "viewport"})
    title = soup.find("title")
    desc = soup.find("meta", attrs={"name": "description"})

    # Structured data is where price, rating and availability usually live cleanly.
    ld = []
    for s in soup.find_all("script", attrs={"type": "application/ld+json"}):
        try:
            parsed = json.loads(s.string or "{}")
            ld.append(parsed)
        except Exception:
            pass

    prices = re.findall(r"[\$£€]\s?\d[\d,]*(?:\.\d{2})?", text)[:25]

    scripts = soup.find_all("script")
    ext_scripts = [s.get("src") for s in scripts if s.get("src")]

    page = {
        "url": url,
        "final_url": meta.get("final_url"),
        "status": meta.get("status"),
        "error": meta.get("error"),
        "load_seconds": meta.get("ttfb_total_seconds"),
        "html_bytes": meta.get("bytes"),
        "title": title.get_text(strip=True) if title else None,
        "meta_description": desc.get("content") if desc else None,
        "has_viewport_meta": bool(viewport),
        "viewport_content": viewport.get("content") if viewport else None,
        "headings": headings,
        "above_fold_text": above_fold_text(soup),
        "cta_labels": ctas,
        "cta_count": len(ctas),
        "forms": forms[:6],
        "image_count": len(imgs),
        "images_lazy_loaded": lazy,
        "images_missing_alt": no_alt,
        "external_script_count": len(ext_scripts),
        "external_scripts_sample": ext_scripts[:25],
        "prices_found": prices,
        "structured_data_types": sorted(
            {
                (d.get("@type") if isinstance(d, dict) else None)
                for d in ld
                if isinstance(d, dict)
            }
            - {None}
        ),
        "signals": {
            "trust": find_hits(TRUST_RX, lowered, want_match=True),
            "social_proof": find_hits(PROOF_RX, lowered, want_match=True),
            "urgency": find_hits(URGENCY_RX, lowered, want_match=True),
            "offer": find_hits(OFFER_RX, lowered, want_match=True),
        },
        "tech": {
            "popup_tools": list(find_hits(POPUP_RX, raw)),
            "analytics_and_apps": list(find_hits(ANALYTICS_RX, raw)),
        },
        "text_excerpt": text[:6000],
        "text_length": len(text),
    }
    return page


def discover_links(base_url, html):
    soup = BeautifulSoup(html, "html.parser")
    host = urlparse(base_url).netloc
    links = []
    for a in soup.find_all("a", href=True):
        href = urljoin(base_url, a["href"])
        if urlparse(href).netloc != host:
            continue
        links.append((href.split("#")[0], a.get_text(" ", strip=True)[:80]))
    return links


def classify_links(links):
    """Pick the pages that actually carry revenue.

    Priority is product > collection > cart > offer-ish pages. A homepage audit
    alone tells you almost nothing about where money leaks; the product page and
    the cart are where the Judge wakes up.
    """
    buckets = {"product": [], "collection": [], "cart": [], "other": []}
    for href, label in links:
        p = href.lower()
        if re.search(r"/(products?|item|p)/", p):
            buckets["product"].append(href)
        elif re.search(r"/(collections?|shop|category|catalog|all)/?", p):
            buckets["collection"].append(href)
        elif re.search(r"/(cart|basket|bag)/?$", p):
            buckets["cart"].append(href)
        else:
            buckets["other"].append(href)
    for k in buckets:
        seen = set()
        buckets[k] = [u for u in buckets[k] if not (u in seen or seen.add(u))]
    return buckets


def try_shopify_products(base_url, session, ua, limit=12):
    """Shopify exposes /products.json publicly on most stores.

    When it works this is far better evidence than scraping tiles: real prices,
    variant counts, and product types, which feed bundle and threshold maths
    directly instead of being guessed.
    """
    url = urljoin(base_url, "/products.json?limit=%d" % limit)
    try:
        r = session.get(url, headers={"User-Agent": ua}, timeout=TIMEOUT)
        if r.status_code != 200 or "application/json" not in r.headers.get("content-type", ""):
            return None
        data = r.json().get("products", [])
        out = []
        for p in data:
            variants = p.get("variants", [])
            prices = [float(v["price"]) for v in variants if v.get("price")]
            out.append(
                {
                    "title": p.get("title"),
                    "type": p.get("product_type"),
                    "tags": (p.get("tags") or [])[:8],
                    "variant_count": len(variants),
                    "price_min": min(prices) if prices else None,
                    "price_max": max(prices) if prices else None,
                    "available": any(v.get("available") for v in variants),
                    "image_count": len(p.get("images", [])),
                    "handle": p.get("handle"),
                }
            )
        return out
    except Exception:
        return None


def check_robots_and_speed(base_url, session, ua):
    out = {}
    try:
        r = session.get(urljoin(base_url, "/robots.txt"), headers={"User-Agent": ua}, timeout=10)
        out["robots_accessible"] = r.status_code == 200
        out["sitemap_declared"] = bool(re.search(r"sitemap:", r.text, re.I)) if r.status_code == 200 else False
    except Exception:
        out["robots_accessible"] = False
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("url")
    ap.add_argument("--out", default="crawl.json")
    ap.add_argument("--max-pages", type=int, default=6)
    ap.add_argument("--pages", nargs="*", default=[], help="extra URLs to force-crawl")
    ap.add_argument("--desktop", action="store_true", help="also fetch homepage as desktop")
    args = ap.parse_args()

    url = args.url if args.url.startswith("http") else "https://" + args.url
    session = requests.Session()

    result = {
        "input_url": url,
        "crawled_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "viewport": "mobile",
        "pages": [],
        "notes": [],
    }

    home = fetch(url, MOBILE_UA, session)
    if not home["ok"]:
        result["notes"].append(
            f"Homepage fetch failed ({home.get('status')} {home.get('error','')}). "
            "The site may block automated requests, require JS rendering, or be geo-gated. "
            "Fall back to manual evidence collection."
        )
        with open(args.out, "w") as f:
            json.dump(result, f, indent=2)
        print(json.dumps({"ok": False, "notes": result["notes"]}, indent=2))
        return

    base = home["final_url"]
    result["resolved_url"] = base
    result["platform"] = list(find_hits(PLATFORM_RX, home["html"]))
    result["pages"].append(extract_page(url, home["html"], home))

    links = discover_links(base, home["html"])
    buckets = classify_links(links)
    result["nav_link_sample"] = [l[1] for l in links if l[1]][:40]
    result["link_counts"] = {k: len(v) for k, v in buckets.items()}

    targets = []
    targets += buckets["product"][:2]
    targets += buckets["collection"][:1]
    targets += buckets["cart"][:1]
    targets += [u for u in args.pages]
    # de-dupe against homepage
    seen = {base.rstrip("/")}
    queue = []
    for t in targets:
        if t.rstrip("/") not in seen:
            seen.add(t.rstrip("/"))
            queue.append(t)
    queue = queue[: max(0, args.max_pages - 1)]

    for t in queue:
        time.sleep(0.6)  # be a polite crawler
        page = fetch(t, MOBILE_UA, session)
        if page["ok"]:
            result["pages"].append(extract_page(t, page["html"], page))
        else:
            result["pages"].append(
                {"url": t, "status": page.get("status"), "error": page.get("error"), "ok": False}
            )

    if args.desktop:
        d = fetch(base, DESKTOP_UA, session)
        if d["ok"]:
            dp = extract_page(base + " [desktop]", d["html"], d)
            dp["viewport"] = "desktop"
            result["pages"].append(dp)

    if "shopify" in result["platform"]:
        prods = try_shopify_products(base, session, MOBILE_UA)
        if prods:
            result["shopify_products"] = prods
            prices = [p["price_min"] for p in prods if p["price_min"]]
            if prices:
                result["catalog_price_stats"] = {
                    "count": len(prices),
                    "min": min(prices),
                    "max": max(prices),
                    "mean": round(sum(prices) / len(prices), 2),
                    "median": round(sorted(prices)[len(prices) // 2], 2),
                }

    result.update(check_robots_and_speed(base, session, MOBILE_UA))

    # Roll up which signals were found anywhere vs nowhere. "Absent everywhere"
    # is the single most actionable output of this script.
    all_sig = {"trust": set(), "social_proof": set(), "urgency": set(), "offer": set()}
    tech = set()
    for p in result["pages"]:
        for cat in all_sig:
            all_sig[cat] |= set(p.get("signals", {}).get(cat, {}).keys())
        tech |= set(p.get("tech", {}).get("analytics_and_apps", []))
        tech |= set(p.get("tech", {}).get("popup_tools", []))

    result["signal_rollup"] = {
        cat: {
            "present": sorted(found),
            "absent": sorted(set(src.keys()) - found),
        }
        for cat, found, src in [
            ("trust", all_sig["trust"], TRUST_PATTERNS),
            ("social_proof", all_sig["social_proof"], SOCIAL_PROOF_PATTERNS),
            ("urgency", all_sig["urgency"], URGENCY_PATTERNS),
            ("offer", all_sig["offer"], OFFER_PATTERNS),
        ]
    }
    result["detected_stack"] = sorted(tech)

    with open(args.out, "w") as f:
        json.dump(result, f, indent=2)

    # Human-readable summary so the operator can sanity-check before analysing.
    print(f"Crawled: {base}")
    print(f"Platform: {', '.join(result['platform']) or 'unknown'}")
    print(f"Pages fetched: {len([p for p in result['pages'] if p.get('status') == 200])}/{len(result['pages'])}")
    print(f"Stack detected: {', '.join(result['detected_stack']) or 'none detected'}")
    for cat, v in result["signal_rollup"].items():
        print(f"  {cat:14} present: {', '.join(v['present']) or '—'}")
        print(f"  {'':14} ABSENT : {', '.join(v['absent']) or '—'}")
    if result.get("catalog_price_stats"):
        print(f"Catalog prices: {result['catalog_price_stats']}")
    print(f"\nFull evidence written to {args.out}")


if __name__ == "__main__":
    main()
