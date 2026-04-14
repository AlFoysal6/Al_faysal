import re
from dataclasses import dataclass, field

from analyzer.scraper import PageData
from config import CATEGORY_LABELS


@dataclass
class CategoryResult:
    key: str
    label: str
    rule_score: int
    issues: list = field(default_factory=list)
    positives: list = field(default_factory=list)
    raw_signals: dict = field(default_factory=dict)


def _clamp(value: int, lo: int = 0, hi: int = 100) -> int:
    return max(lo, min(hi, value))


# ---------------------------------------------------------------------------
# 1. Page Speed
# ---------------------------------------------------------------------------

def check_page_speed(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 50

    # Load time scoring
    t = page.load_time_ms
    if t < 800:
        score += 25
        positives.append(f"Fast server response time ({t:.0f}ms)")
    elif t < 2000:
        score += 15
        positives.append(f"Acceptable server response time ({t:.0f}ms)")
    elif t < 3000:
        score += 5
        issues.append(f"Slow server response ({t:.0f}ms) — aim for under 2 seconds")
    else:
        issues.append(f"Very slow server response ({t:.0f}ms) — this alone kills conversions")

    # Render-blocking scripts in <head>
    head = soup.find("head") or soup
    blocking_scripts = [
        s for s in head.find_all("script", src=True)
        if not s.get("defer") and not s.get("async")
    ]
    deduction = min(len(blocking_scripts) * 5, 20)
    score -= deduction
    if blocking_scripts:
        issues.append(
            f"{len(blocking_scripts)} render-blocking <script> tag(s) in <head> — add defer or async"
        )
    else:
        positives.append("No render-blocking scripts in <head>")

    # Images without lazy loading
    all_imgs = soup.find_all("img")
    non_lazy = [img for img in all_imgs if not img.get("loading")]
    deduction = min(len(non_lazy) * 3, 15)
    score -= deduction
    if non_lazy:
        issues.append(
            f"{len(non_lazy)} image(s) missing loading=\"lazy\" — add lazy loading to improve initial load"
        )
    else:
        positives.append("All images use lazy loading")

    # Excess stylesheets in head
    stylesheets = head.find_all("link", rel=lambda r: r and "stylesheet" in r)
    excess = max(0, len(stylesheets) - 3)
    score -= min(excess * 3, 15)
    if len(stylesheets) > 3:
        issues.append(f"{len(stylesheets)} stylesheets loaded — consider combining them to reduce HTTP requests")

    # Viewport meta
    viewport = soup.find("meta", attrs={"name": "viewport"})
    if viewport:
        score += 5
        positives.append("Viewport meta tag present")
    else:
        issues.append("Missing viewport meta tag — mobile rendering will be broken")

    return CategoryResult(
        key="page_speed",
        label=CATEGORY_LABELS["page_speed"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "load_time_ms": t,
            "blocking_scripts": len(blocking_scripts),
            "non_lazy_images": len(non_lazy),
            "stylesheets": len(stylesheets),
            "image_count": len(all_imgs),
        },
    )


# ---------------------------------------------------------------------------
# 2. Hero Section
# ---------------------------------------------------------------------------

def check_hero_section(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 30

    body = soup.find("body") or soup
    body_text = body.get_text(" ", strip=True)[:3000]
    raw_html = str(body)

    # H1 check
    h1_tags = soup.find_all("h1")
    if h1_tags:
        h1_text = h1_tags[0].get_text(strip=True)
        words = len(h1_text.split())
        char_len = len(h1_text)

        score += 15
        if words > 3:
            score += 5

        if 30 <= char_len <= 80:
            score += 10
            positives.append(f"H1 length is ideal ({char_len} chars): \"{h1_text[:60]}\"")
        elif char_len < 10:
            score -= 10
            issues.append(f"H1 is too short ({char_len} chars) — expand your value proposition")
        elif char_len > 120:
            score -= 5
            issues.append(f"H1 is too long ({char_len} chars) — trim to 80 chars for impact")
        else:
            positives.append(f"H1 present: \"{h1_text[:60]}\"")
    else:
        issues.append("No <h1> tag found — visitors can't immediately understand your offer")

    # Hero image: img in first 20% of body HTML
    cutoff = max(len(raw_html) // 5, 2000)
    early_html = raw_html[:cutoff]
    if re.search(r"<img\b", early_html, re.IGNORECASE):
        score += 10
        positives.append("Hero image detected in the top section of the page")
    else:
        issues.append("No image detected in the hero/above-fold area — product visuals drive DTC conversions")

    # Primary CTA in hero area
    cta_patterns = re.compile(
        r"\b(buy|shop|get|order|try|start|claim|grab|add to cart|checkout)\b",
        re.IGNORECASE,
    )
    early_text = body_text[:1500]
    cta_match = cta_patterns.search(early_text)
    if cta_match:
        score += 15
        positives.append(f"Primary CTA detected above the fold (\"{cta_match.group()}\"-style language)")
    else:
        issues.append("No clear primary CTA detected in the hero area — add a strong action button above the fold")

    # Above-fold CTA: button/link in first 1500 chars of HTML
    early_html_cta = raw_html[:1500]
    if re.search(r"<(button|a)\b[^>]*>(.*?)</(button|a)>", early_html_cta, re.IGNORECASE | re.DOTALL):
        score += 10
        positives.append("Clickable element found in above-fold HTML")

    h1_text_preview = h1_tags[0].get_text(strip=True) if h1_tags else ""
    return CategoryResult(
        key="hero_section",
        label=CATEGORY_LABELS["hero_section"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "h1_count": len(h1_tags),
            "h1_text": h1_text_preview[:200],
            "has_hero_image": bool(re.search(r"<img\b", early_html, re.IGNORECASE)),
            "early_text_preview": body_text[:300],
        },
    )


# ---------------------------------------------------------------------------
# 3. Trust & Social Proof
# ---------------------------------------------------------------------------

def check_trust_proof(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 20
    text = (soup.get_text(" ", strip=True) or "").lower()
    html_lower = str(soup).lower()

    # SSL
    if page.url.startswith("https://"):
        score += 8
        positives.append("Page served over HTTPS (SSL)")
    else:
        issues.append("Page not served over HTTPS — missing SSL kills buyer trust")

    # Star ratings
    if re.search(r"[★☆⭐]|\d\.\d\s*(stars?|out of)|\([\d,]+\s*(reviews?|ratings?)\)", text):
        score += 15
        positives.append("Star ratings or review counts detected")
    else:
        issues.append("No star ratings or review counts visible — social proof is essential for DTC")

    # Money-back / guarantee
    guarantee_words = ["money-back", "money back", "30-day", "60-day", "90-day", "guarantee", "risk-free"]
    found_guarantees = [w for w in guarantee_words if w in text]
    if found_guarantees:
        score += 12
        positives.append(f"Guarantee language found ({', '.join(found_guarantees[:2])})")
    else:
        issues.append("No money-back guarantee visible — prominently display your return policy to reduce hesitation")

    # Free returns / easy returns
    if re.search(r"free returns?|easy returns?|hassle.free|free shipping", text):
        score += 8
        positives.append("Free returns or free shipping messaging detected")
    else:
        issues.append("No free returns/shipping messaging — these reduce purchase anxiety significantly")

    # Trust badges
    trust_badge_terms = ["secure checkout", "ssl", "verified", "mcafee", "norton", "trust", "safe payment"]
    if any(t in text for t in trust_badge_terms):
        score += 10
        positives.append("Trust badge language detected (secure checkout, verified, etc.)")
    else:
        issues.append("No trust badges visible — add SSL, payment security, or verified badges near the CTA")

    # Testimonials / blockquotes
    if soup.find("blockquote") or re.search(r'"\s*[A-Z][^"]{20,}\s*"[\s\S]{0,50}[-—]\s*[A-Z]', str(soup)):
        score += 10
        positives.append("Customer testimonials or quoted reviews detected")
    else:
        issues.append("No testimonials found — customer quotes are powerful conversion drivers")

    # Press / media mentions
    if re.search(r"as seen in|featured in|press|media|Forbes|TechCrunch|Vogue", text, re.IGNORECASE):
        score += 8
        positives.append("Press or media mentions detected")

    # Review count (numeric social proof)
    if re.search(r"[\d,]{3,}\s*(reviews?|customers?|orders?|sold)", text):
        score += 8
        positives.append("Numeric social proof (review/customer count) detected")
    else:
        issues.append("No numeric social proof visible — add total review count or \"X customers served\"")

    return CategoryResult(
        key="trust_proof",
        label=CATEGORY_LABELS["trust_proof"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "has_ssl": page.url.startswith("https://"),
            "has_ratings": bool(re.search(r"[★☆⭐]|\d\.\d\s*stars?", text)),
            "has_guarantee": bool(found_guarantees),
            "guarantee_terms": found_guarantees,
        },
    )


# ---------------------------------------------------------------------------
# 4. Product Presentation
# ---------------------------------------------------------------------------

def check_product_presentation(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 20
    text = soup.get_text(" ", strip=True).lower()

    # Image count
    images = soup.find_all("img")
    img_count = len(images)
    if img_count >= 5:
        score += 15
        positives.append(f"{img_count} product images detected — good visual coverage")
    elif img_count >= 3:
        score += 10
        positives.append(f"{img_count} images found — consider adding more angles")
    elif img_count >= 1:
        score += 5
        issues.append(f"Only {img_count} image(s) found — DTC pages need 3–6+ product images (multiple angles)")
    else:
        issues.append("No product images found — product photography is the #1 DTC conversion lever")

    # Price detection
    price_pattern = re.compile(r"\$[\d,]+\.?\d*|£[\d,]+|€[\d,]+|\d+\.\d{2}\s*(USD|GBP|EUR)", re.IGNORECASE)
    price_matches = price_pattern.findall(text)
    if price_matches:
        score += 15
        positives.append(f"Price visible on page ({price_matches[0]})")
    else:
        issues.append("No price visible — hiding the price creates friction and distrust")

    # Urgency / scarcity
    scarcity_pattern = re.compile(
        r"only\s+\d+\s+left|limited\s+(stock|edition|time)|selling\s+fast|low\s+stock|"
        r"hurry|ends?\s+(soon|today)|limited\s+quantity|almost\s+gone",
        re.IGNORECASE,
    )
    if scarcity_pattern.search(text):
        score += 10
        positives.append("Urgency or scarcity messaging detected")
    else:
        issues.append("No urgency/scarcity signals — limited-time or low-stock messaging increases conversion rates")

    # Discount / sale
    if re.search(r"\b(sale|off|\bsave\b|discount|was\s+\$|original\s+price)\b", text, re.IGNORECASE):
        score += 8
        positives.append("Sale or discount messaging detected")

    # Product description
    paragraphs = soup.find_all("p")
    total_desc_words = sum(len(p.get_text(strip=True).split()) for p in paragraphs)
    if total_desc_words > 200:
        score += 10
        positives.append(f"Product description present ({total_desc_words} words in paragraph text)")
    elif total_desc_words > 80:
        score += 5
        issues.append("Product description is brief — expand with benefits, ingredients, or how-it-works content")
    else:
        issues.append("Very little product description text — add detailed copy to justify the purchase")

    # Alt text on images
    imgs_with_alt = [img for img in images if img.get("alt", "").strip()]
    if img_count > 0 and len(imgs_with_alt) / img_count >= 0.5:
        score += 5
        positives.append("Most images have alt text")
    elif img_count > 0:
        issues.append("Most product images lack alt text — add descriptive alt text for accessibility and SEO")

    return CategoryResult(
        key="product_presentation",
        label=CATEGORY_LABELS["product_presentation"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "image_count": img_count,
            "has_price": bool(price_matches),
            "price_sample": price_matches[0] if price_matches else None,
            "has_scarcity": bool(scarcity_pattern.search(text)),
            "desc_word_count": total_desc_words,
        },
    )


# ---------------------------------------------------------------------------
# 5. CTA Optimization
# ---------------------------------------------------------------------------

def check_cta_optimization(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 20

    # Collect all buttons and styled links
    buttons = soup.find_all("button")
    btn_links = soup.find_all("a", class_=re.compile(r"btn|button|cta", re.IGNORECASE))
    all_ctas = buttons + btn_links

    cta_count = len(all_ctas)
    if 1 <= cta_count <= 3:
        score += 20
        positives.append(f"{cta_count} CTA button(s) found — focused and not overwhelming")
    elif cta_count == 0:
        score -= 20
        issues.append("No CTA buttons detected — every landing page needs a clear call-to-action")
    elif cta_count <= 6:
        score += 5
        issues.append(f"{cta_count} CTA buttons found — consider reducing to 1–3 primary CTAs to focus the visitor")
    else:
        score -= 10
        issues.append(f"{cta_count} CTA-style elements found — too many CTAs create decision paralysis")

    # CTA copy quality
    weak_words = re.compile(r"^(click here|submit|go|send|continue|next|ok|yes)$", re.IGNORECASE)
    strong_words = re.compile(r"\b(get|start|claim|grab|try|order|buy|shop|add|checkout|save)\b", re.IGNORECASE)

    cta_texts = [c.get_text(strip=True) for c in all_ctas if c.get_text(strip=True)]
    weak_ctas = [t for t in cta_texts if weak_words.match(t)]
    strong_ctas = [t for t in cta_texts if strong_words.search(t)]

    if strong_ctas:
        score += 10
        quoted = ", ".join('"' + t + '"' for t in strong_ctas[:2])
        positives.append(f"Strong CTA copy detected: {quoted}")
    if weak_ctas:
        score -= 10
        quoted_weak = ", ".join('"' + t + '"' for t in weak_ctas[:2])
        issues.append(f"Weak CTA copy found ({quoted_weak}) — use action verbs like \"Get\", \"Shop\", \"Claim\"")

    # CTA text length
    ideal_ctas = [t for t in cta_texts if 2 <= len(t.split()) <= 6]
    if ideal_ctas:
        score += 10
        positives.append("CTA button text length is appropriate (2–6 words)")
    elif cta_texts:
        issues.append("CTA button text is either too long or too short — ideal is 2–6 words")

    # Checkout-oriented hrefs
    checkout_href = soup.find("a", href=re.compile(r"/cart|/checkout|/buy|/order|/shop", re.IGNORECASE))
    if checkout_href:
        score += 10
        positives.append("CTA links directly to cart or checkout")
    else:
        issues.append("No CTA linking to /cart or /checkout — make the path to purchase direct")

    return CategoryResult(
        key="cta_optimization",
        label=CATEGORY_LABELS["cta_optimization"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "cta_count": cta_count,
            "cta_texts": cta_texts[:5],
            "strong_cta_count": len(strong_ctas),
            "weak_cta_count": len(weak_ctas),
        },
    )


# ---------------------------------------------------------------------------
# 6. Mobile Experience
# ---------------------------------------------------------------------------

def check_mobile_experience(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 20

    # Viewport meta
    viewport = soup.find("meta", attrs={"name": "viewport"})
    if viewport and "width=device-width" in (viewport.get("content") or ""):
        score += 25
        positives.append("Viewport meta tag correctly configured for mobile")
    elif viewport:
        score += 10
        issues.append("Viewport meta tag present but missing width=device-width")
    else:
        issues.append("No viewport meta tag — page will not scale correctly on mobile")

    # Responsive images
    imgs = soup.find_all("img")
    fluid_imgs = [
        img for img in imgs
        if "img-fluid" in (img.get("class") or [])
        or "responsive" in " ".join(img.get("class") or []).lower()
        or "100%" in (img.get("style") or "")
        or "max-width" in (img.get("style") or "")
    ]
    if imgs:
        if len(fluid_imgs) / len(imgs) >= 0.4:
            score += 10
            positives.append("Responsive image classes detected")
        else:
            issues.append("Few images use responsive classes — add img-fluid or max-width:100% for mobile display")

    # Mobile-friendly input types
    inputs = soup.find_all("input")
    mobile_inputs = [i for i in inputs if i.get("type") in ("tel", "email", "number", "search")]
    if inputs and mobile_inputs:
        score += 5
        positives.append("Mobile-optimized input types (tel, email) found")
    elif inputs:
        issues.append("Form inputs don't specify mobile-friendly types (tel, email) — this helps mobile keyboard selection")

    # Excessive tap targets warning
    tappable = soup.find_all(["a", "button"])
    if len(tappable) > 40:
        issues.append(f"{len(tappable)} tappable elements found — crowded tap targets cause mis-taps on mobile")
    else:
        positives.append(f"Reasonable number of tappable elements ({len(tappable)})")

    # Tiny font sizes in inline styles
    tiny_font = re.findall(r"font-size\s*:\s*(\d+)px", str(soup))
    tiny_sizes = [int(s) for s in tiny_font if int(s) < 12]
    if tiny_sizes:
        score -= 10
        issues.append(f"Font sizes below 12px detected ({tiny_sizes[:3]}) — too small to read on mobile")
    else:
        score += 5
        positives.append("No excessively small font sizes detected")

    # Apple mobile capable meta (bonus)
    if soup.find("meta", attrs={"name": "apple-mobile-web-app-capable"}):
        score += 5
        positives.append("Apple mobile web app meta tag present")

    return CategoryResult(
        key="mobile_experience",
        label=CATEGORY_LABELS["mobile_experience"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "has_viewport": bool(viewport),
            "tappable_count": len(tappable),
            "image_count": len(imgs),
            "fluid_image_count": len(fluid_imgs),
            "mobile_input_count": len(mobile_inputs),
        },
    )


# ---------------------------------------------------------------------------
# 7. Copywriting & Messaging
# ---------------------------------------------------------------------------

def check_copywriting(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 30

    body_text = (soup.find("body") or soup).get_text(" ", strip=True)

    # Benefit-oriented language
    benefit_words = re.compile(
        r"\b(you|your|feel|look|get|achieve|experience|enjoy|discover|transform|improve|boost)\b",
        re.IGNORECASE,
    )
    benefit_matches = set(benefit_words.findall(body_text[:2000]))
    benefit_score = min(len(benefit_matches) * 2, 20)
    score += benefit_score
    if benefit_score >= 10:
        positives.append("Good use of benefit-focused, reader-centric language (\"you\", \"your\", \"feel\")")
    else:
        issues.append("Copy is light on benefit-oriented language — address the reader directly with \"you\" and \"your\"")

    # Feature-heavy warning
    feature_terms = re.compile(r"\bfeatures?:|specifications?:|dimensions?:|weight:|size:\b", re.IGNORECASE)
    feature_matches = feature_terms.findall(body_text)
    if len(feature_matches) > 2:
        score -= 10
        issues.append("Copy leans heavily on features/specifications — lead with benefits, not specs")
    elif feature_matches:
        issues.append("Some feature-heavy copy detected — balance specs with benefit-driven language")

    # Emotional triggers
    emotional = re.compile(
        r"\b(love|transform|imagine|never again|finally|secret|proven|guaranteed|powerful|"
        r"effortless|instant|breakthrough|life-changing)\b",
        re.IGNORECASE,
    )
    emotional_hits = set(emotional.findall(body_text[:3000]))
    trigger_score = min(len(emotional_hits) * 3, 15)
    score += trigger_score
    if emotional_hits:
        positives.append(f"Emotional trigger words found: {', '.join(list(emotional_hits)[:4])}")
    else:
        issues.append("No emotional trigger words detected — add language that resonates on a feeling level")

    # Readability: average sentence length
    sentences = re.split(r"[.!?]+", body_text[:3000])
    sentences = [s.strip() for s in sentences if len(s.strip().split()) > 3]
    if sentences:
        avg_len = sum(len(s.split()) for s in sentences) / len(sentences)
        if avg_len <= 20:
            score += 10
            positives.append(f"Sentences are concise (avg {avg_len:.0f} words) — good readability")
        else:
            issues.append(f"Sentences are long (avg {avg_len:.0f} words) — break them up for easier scanning")

    # Exclamation overuse in headlines
    headlines = soup.find_all(["h1", "h2", "h3"])
    headline_text = " ".join(h.get_text() for h in headlines)
    if headline_text.count("!") > 3:
        score -= 5
        issues.append("Excessive exclamation marks in headlines — overuse reduces credibility")

    # ALL CAPS in body text (not headings)
    caps_blocks = re.findall(r"\b[A-Z]{4,}\b", body_text)
    if len(caps_blocks) > 5:
        score -= 5
        issues.append("Excessive ALL CAPS text detected — use sparingly, it reads as shouting")

    headline_preview = " | ".join(h.get_text(strip=True) for h in headlines[:3])
    return CategoryResult(
        key="copywriting",
        label=CATEGORY_LABELS["copywriting"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "headline_text": headline_preview[:300],
            "copy_preview": body_text[:500],
            "benefit_word_count": len(benefit_matches),
            "emotional_triggers": list(emotional_hits)[:6],
            "avg_sentence_length": round(avg_len, 1) if sentences else None,
        },
    )


# ---------------------------------------------------------------------------
# 8. Checkout & Friction
# ---------------------------------------------------------------------------

def check_checkout_friction(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 20
    text = soup.get_text(" ", strip=True).lower()

    # Guest checkout
    if re.search(r"guest\s*checkout|checkout as guest|no account (needed|required)", text, re.IGNORECASE):
        score += 15
        positives.append("Guest checkout option detected")
    else:
        issues.append("No guest checkout option visible — forced account creation is a top abandonment reason")

    # Payment method variety
    payment_methods = {
        "paypal": "PayPal",
        "apple pay": "Apple Pay",
        "google pay": "Google Pay",
        "klarna": "Klarna",
        "afterpay": "Afterpay",
        "affirm": "Affirm",
        "visa": "Visa",
        "mastercard": "Mastercard",
        "amex": "American Express",
        "shop pay": "Shop Pay",
    }
    found_payments = [label for key, label in payment_methods.items() if key in text]
    payment_score = min(len(found_payments) * 3, 24)
    score += payment_score
    if found_payments:
        positives.append(f"Payment methods detected: {', '.join(found_payments[:4])}")
    else:
        issues.append("No payment method logos or text found — displaying payment options builds checkout confidence")

    # Form field count (fewer = less friction)
    visible_inputs = [
        i for i in soup.find_all("input")
        if i.get("type", "text") not in ("hidden", "submit", "button", "checkbox", "radio")
    ]
    field_count = len(visible_inputs)
    if field_count == 0:
        issues.append("No checkout form found on this page — may be handled on a separate page")
    elif field_count <= 5:
        score += 15
        positives.append(f"Checkout form is concise ({field_count} fields)")
    elif field_count <= 10:
        score += 8
        issues.append(f"{field_count} form fields detected — consider reducing for less friction")
    else:
        issues.append(f"{field_count} form fields detected — long forms kill conversions; reduce to essentials only")

    # Security near form
    if re.search(r"100%\s*secure|secure checkout|encrypted|your (info|data) is safe", text, re.IGNORECASE):
        score += 10
        positives.append("Secure checkout language near the form")
    elif soup.find("form"):
        issues.append("No security reassurance near the checkout form — add \"100% Secure Checkout\" text")

    # Distraction: nav after form
    forms = soup.find_all("form")
    if forms:
        for form in forms:
            for sibling in form.find_all_next(["nav", "header"]):
                score -= 10
                issues.append("Navigation links appear near/after checkout form — remove distractions during checkout")
                break

    return CategoryResult(
        key="checkout_friction",
        label=CATEGORY_LABELS["checkout_friction"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "field_count": field_count,
            "payment_methods": found_payments,
            "has_guest_checkout": bool(re.search(r"guest", text)),
            "has_form": bool(soup.find("form")),
        },
    )


# ---------------------------------------------------------------------------
# 9. SEO & Metadata
# ---------------------------------------------------------------------------

def check_seo_metadata(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 10

    # Title tag
    title_tag = soup.find("title")
    if title_tag:
        title_text = title_tag.get_text(strip=True)
        title_len = len(title_text)
        if 30 <= title_len <= 65:
            score += 15
            positives.append(f"Title tag length is ideal ({title_len} chars): \"{title_text[:50]}\"")
        else:
            score += 8
            issues.append(
                f"Title tag is {'too short' if title_len < 30 else 'too long'} ({title_len} chars) "
                f"— optimal is 30–65 chars"
            )
    else:
        issues.append("No <title> tag found — required for SEO and browser tab display")

    # Meta description
    meta_desc = soup.find("meta", attrs={"name": "description"})
    if meta_desc:
        desc_content = meta_desc.get("content", "")
        desc_len = len(desc_content)
        if 70 <= desc_len <= 155:
            score += 15
            positives.append(f"Meta description length is ideal ({desc_len} chars)")
        else:
            score += 8
            issues.append(
                f"Meta description is {'too short' if desc_len < 70 else 'too long'} ({desc_len} chars) "
                f"— optimal is 70–155 chars"
            )
    else:
        issues.append("No meta description tag — add one to improve click-through rate from search results")

    # OG tags
    og_title = soup.find("meta", property="og:title")
    og_image = soup.find("meta", property="og:image")
    og_desc = soup.find("meta", property="og:description")
    if og_title:
        score += 8
        positives.append("og:title tag present (good for social sharing)")
    else:
        issues.append("Missing og:title — add Open Graph tags for better social media previews")
    if og_image:
        score += 8
        positives.append("og:image tag present")
    else:
        issues.append("Missing og:image — social shares will display no image without this")
    if og_desc:
        score += 5

    # Product schema JSON-LD
    ld_scripts = soup.find_all("script", type="application/ld+json")
    has_product_schema = any(
        '"@type"' in s.get_text() and "Product" in s.get_text()
        for s in ld_scripts
    )
    if has_product_schema:
        score += 15
        positives.append("Product schema (JSON-LD) detected — enables rich results in Google Shopping")
    else:
        issues.append("No Product schema markup — add JSON-LD Product schema for Google Shopping rich results")

    # Canonical
    canonical = soup.find("link", rel="canonical")
    if canonical:
        score += 8
        positives.append("Canonical tag present")
    else:
        issues.append("No canonical tag — add one to prevent duplicate content issues")

    # H1 count
    h1s = soup.find_all("h1")
    if len(h1s) == 1:
        score += 10
        positives.append("Exactly one H1 tag (SEO best practice)")
    elif len(h1s) == 0:
        issues.append("No H1 tag — required for SEO hierarchy")
    else:
        issues.append(f"{len(h1s)} H1 tags found — use exactly one H1 per page")

    return CategoryResult(
        key="seo_metadata",
        label=CATEGORY_LABELS["seo_metadata"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "title": title_tag.get_text(strip=True)[:100] if title_tag else None,
            "has_meta_desc": bool(meta_desc),
            "has_og_tags": bool(og_title and og_image),
            "has_product_schema": has_product_schema,
            "h1_count": len(h1s),
        },
    )


# ---------------------------------------------------------------------------
# 10. Navigation & Distraction
# ---------------------------------------------------------------------------

def check_navigation_distraction(page: PageData) -> CategoryResult:
    soup = page.soup
    issues, positives = [], []
    score = 40

    # Nav link count
    nav_tags = soup.find_all("nav")
    nav_links = []
    for nav in nav_tags:
        nav_links.extend(nav.find_all("a"))
    nav_count = len(nav_links)

    if nav_count == 0:
        score += 20
        positives.append("No navigation bar found — clean, distraction-free layout")
    elif nav_count <= 2:
        score += 15
        positives.append(f"Minimal navigation ({nav_count} links) — focused layout")
    elif nav_count <= 5:
        score += 8
        issues.append(f"{nav_count} navigation links found — consider removing or hiding nav on landing pages")
    else:
        issues.append(f"{nav_count} navigation links — each is an exit point; remove the nav bar on dedicated landing pages")

    # External links
    domain = ""
    if page.final_url:
        from urllib.parse import urlparse as _up
        domain = _up(page.final_url).netloc
    all_links = soup.find_all("a", href=True)
    external_links = [
        a for a in all_links
        if a["href"].startswith("http") and domain and domain not in a["href"]
    ]
    ext_deduction = min(len(external_links) * 3, 20)
    score -= ext_deduction
    if external_links:
        issues.append(
            f"{len(external_links)} external link(s) to other domains — each one leaks traffic away from your page"
        )
    else:
        positives.append("No external links pulling visitors away from the page")

    # Footer density
    footer = soup.find("footer")
    if footer:
        footer_links = footer.find_all("a")
        if len(footer_links) > 10:
            score -= 10
            issues.append(f"Footer has {len(footer_links)} links — trim the footer on landing pages to reduce exit points")
        else:
            positives.append(f"Footer link count is reasonable ({len(footer_links)} links)")

    # Modal/popup indicators
    modal_indicators = soup.find_all(
        class_=re.compile(r"modal|popup|overlay|lightbox", re.IGNORECASE)
    )
    if modal_indicators:
        issues.append("Pop-up or modal detected — exit-intent pop-ups can hurt UX if shown too early")

    # Social sharing distractions
    social_links = soup.find_all("a", href=re.compile(r"facebook\.com|twitter\.com|instagram\.com|tiktok\.com", re.IGNORECASE))
    if len(social_links) > 3:
        issues.append(f"{len(social_links)} social media links — these send visitors away; move to footer or remove")

    # Layout focus: no sidebar
    if not soup.find("aside"):
        score += 10
        positives.append("No sidebar content — single-column focused layout")

    return CategoryResult(
        key="navigation_distraction",
        label=CATEGORY_LABELS["navigation_distraction"],
        rule_score=_clamp(score),
        issues=issues,
        positives=positives,
        raw_signals={
            "nav_link_count": nav_count,
            "external_link_count": len(external_links),
            "has_footer": bool(footer),
            "has_modal": bool(modal_indicators),
        },
    )


# ---------------------------------------------------------------------------
# Runner
# ---------------------------------------------------------------------------

def run_all_checks(page: PageData) -> list:
    return [
        check_page_speed(page),
        check_hero_section(page),
        check_trust_proof(page),
        check_product_presentation(page),
        check_cta_optimization(page),
        check_mobile_experience(page),
        check_copywriting(page),
        check_checkout_friction(page),
        check_seo_metadata(page),
        check_navigation_distraction(page),
    ]
