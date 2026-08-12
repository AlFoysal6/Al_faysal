#!/usr/bin/env python3
"""
toolkit.py — clickable, affiliate-aware tool recommendations.

Every tool the audit recommends should be a link the client can click. Where you
have an affiliate or partner link for that tool, the link should be yours. This
script keeps all of that in one registry (assets/tools.json) so you set a link once
and every future report picks it up, instead of hand-editing markdown each time.

Resolution order per tool: `affiliate` if set, otherwise `url`. Nothing else.

Commands
--------
  list [--category X]            Show the registry
  check                          Which tools still have no affiliate link
  link <slug> [<slug> ...]       Print markdown links
  set <slug> --affiliate URL     Save your affiliate link (writes tools.json)
  set <slug> --clear             Remove an affiliate link
  stack <slug> ...  [--title T]  Render a "Recommended Stack" markdown table
  linkify <file.md> [--write]    Turn bare tool names in a report into links
  disclosure [--set "text"]      Show or change the disclosure line

Examples
--------
  python3 toolkit.py set klaviyo --affiliate "https://klaviyo.com/?ref=abc123"
  python3 toolkit.py stack clarity klaviyo rebuy intelligems --title "Phase 1 stack"
  python3 toolkit.py linkify CRO-Autopilot-acme-2026-08-12.md --write
"""

import argparse
import json
import os
import re
import signal
import sys

# Piping into `head` closes the stream early; without this Python prints an ugly
# BrokenPipeError traceback over what was otherwise a successful run.
try:
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)
except (AttributeError, ValueError):
    pass  # not available on Windows

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_REGISTRY = os.path.join(HERE, "..", "assets", "tools.json")


def load(path=None):
    p = os.path.abspath(path or DEFAULT_REGISTRY)
    if not os.path.exists(p):
        sys.exit(f"Registry not found: {p}")
    with open(p) as f:
        return json.load(f), p


def save(data, path):
    with open(path, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def resolve(tool):
    """Affiliate link if present, else the plain homepage."""
    aff = (tool.get("affiliate") or "").strip()
    return (aff, True) if aff else ((tool.get("url") or "").strip(), False)


def md_link(tool):
    url, _ = resolve(tool)
    name = tool.get("name", "")
    return f"[{name}]({url})" if url else name


def cmd_list(data, args):
    tools = data["tools"]
    cats = {}
    for slug, t in tools.items():
        if args.category and t.get("category", "").lower() != args.category.lower():
            continue
        cats.setdefault(t.get("category", "Other"), []).append((slug, t))
    if not cats:
        print("No tools matched.")
        return
    for cat in sorted(cats):
        print(f"\n{cat}")
        print("-" * len(cat))
        for slug, t in sorted(cats[cat], key=lambda x: x[1]["name"].lower()):
            url, is_aff = resolve(t)
            mark = "$" if is_aff else " "
            print(f" {mark} {slug:16} {t['name']:22} {t.get('price',''):12} {url}")
    print("\n  $ = your affiliate link is set")


def cmd_check(data, args):
    tools = data["tools"]
    missing = [(s, t) for s, t in tools.items() if not (t.get("affiliate") or "").strip()]
    have = len(tools) - len(missing)
    print(f"Affiliate links set: {have}/{len(tools)}\n")
    if not missing:
        print("All tools have an affiliate link.")
        return
    print("No affiliate link yet (these will fall back to the official homepage):\n")
    cats = {}
    for s, t in missing:
        cats.setdefault(t.get("category", "Other"), []).append((s, t))
    for cat in sorted(cats):
        print(f"  {cat}")
        for s, t in sorted(cats[cat], key=lambda x: x[1]["name"].lower()):
            print(f"    {s:16} {t['name']}")
    print("\nSet one with:")
    print("  python3 toolkit.py set <slug> --affiliate 'https://...'")


def cmd_link(data, args):
    for slug in args.slugs:
        t = data["tools"].get(slug)
        if not t:
            print(f"[unknown tool: {slug}]", file=sys.stderr)
            continue
        print(md_link(t))


def cmd_set(data, path, args):
    t = data["tools"].get(args.slug)
    if not t:
        near = [s for s in data["tools"] if args.slug.lower() in s.lower()]
        sys.exit(f"Unknown tool '{args.slug}'." + (f" Did you mean: {', '.join(near)}?" if near else ""))
    if args.clear:
        t["affiliate"] = ""
        save(data, path)
        print(f"Cleared affiliate link for {t['name']}. Falls back to {t['url']}")
        return
    if not args.affiliate:
        sys.exit("Provide --affiliate URL or --clear")
    url = args.affiliate.strip()
    if not url.startswith(("http://", "https://")):
        sys.exit("Affiliate URL must start with http:// or https://")
    t["affiliate"] = url
    save(data, path)
    print(f"Set {t['name']} → {url}")


def cmd_stack(data, args):
    tools = data["tools"]
    rows, unknown, any_aff = [], [], False
    for slug in args.slugs:
        t = tools.get(slug)
        if not t:
            unknown.append(slug)
            continue
        _, is_aff = resolve(t)
        any_aff = any_aff or is_aff
        rows.append((t, is_aff))
    if unknown:
        print(f"<!-- unknown tool slugs skipped: {', '.join(unknown)} -->", file=sys.stderr)
    if not rows:
        sys.exit("No valid tools given.")

    print(f"### {args.title}\n")
    print("| Tool | What it's for | Pricing | Category |")
    print("|---|---|---|---|")
    for t, _ in rows:
        print(f"| {md_link(t)} | {t.get('does','')} | {t.get('price','')} | {t.get('category','')} |")

    # Disclosure is printed whenever at least one row resolves to an affiliate link.
    # Beyond being required by the FTC's endorsement rules in the US and equivalent
    # rules elsewhere, an undisclosed commission inside a paid audit is the kind of
    # thing that costs an agency a client when it surfaces later. Disclosed, it
    # costs nothing — clients expect it and it does not reduce sign-ups.
    if any_aff:
        print(f"\n*{data.get('disclosure','')}*")


def cmd_disclosure(data, path, args):
    if args.set:
        data["disclosure"] = args.set
        save(data, path)
        print("Disclosure updated:\n")
    print(data.get("disclosure", ""))


def cmd_linkify(data, args):
    """Replace the first bare mention of each tool name with a markdown link.

    Deliberately conservative — it will under-link rather than mangle a document:
      * only the first mention of each tool is linked, so prose doesn't turn blue
      * text already inside a markdown link or an image is left alone
      * code spans, fenced blocks, tables of raw URLs and headings are skipped
      * matching is whole-word and case-sensitive on the registry's display name
    Always run it once without --write and read the diff summary first.
    """
    with open(args.file) as f:
        text = f.read()

    # Mask regions we must not touch, so a replacement can't land inside them.
    masked = text
    spans = []

    def mask(pattern, flags=0):
        nonlocal masked
        for m in re.finditer(pattern, masked, flags):
            spans.append((m.start(), m.end()))

    mask(r"```.*?```", re.S)          # fenced code
    mask(r"`[^`\n]+`")                # inline code
    mask(r"!?\[[^\]]*\]\([^)]*\)")    # existing links and images
    mask(r"^#{1,6} .*$", re.M)        # headings
    mask(r"https?://\S+")             # bare URLs

    def blocked(a, b):
        return any(a < e and b > s for s, e in spans)

    tools = data["tools"]
    # Longest names first so "Google Analytics 4" wins over any shorter substring.
    ordered = sorted(tools.values(), key=lambda t: len(t.get("name", "")), reverse=True)

    linked, skipped = [], []
    for t in ordered:
        name = t.get("name", "").strip()
        url, is_aff = resolve(t)
        if not name or not url:
            continue
        rx = re.compile(r"(?<![\w/\-])" + re.escape(name) + r"(?![\w\-])")
        done = False
        for m in rx.finditer(text):
            if blocked(m.start(), m.end()):
                continue
            repl = f"[{name}]({url})"
            text = text[: m.start()] + repl + text[m.end():]
            # Everything after this point shifted; recompute masks next tool.
            shift = len(repl) - (m.end() - m.start())
            spans = [(s + shift if s > m.start() else s,
                      e + shift if e > m.start() else e) for s, e in spans]
            spans.append((m.start(), m.start() + len(repl)))
            linked.append((name, is_aff))
            done = True
            break
        if not done:
            skipped.append(name)

    if args.write:
        with open(args.file, "w") as f:
            f.write(text)
        print(f"Wrote {args.file}")
    else:
        print("DRY RUN — nothing written. Re-run with --write to apply.\n")

    aff_count = sum(1 for _, a in linked if a)
    print(f"Linked {len(linked)} tool mentions ({aff_count} via your affiliate links).")
    for n, a in linked:
        print(f"  {'$' if a else ' '} {n}")
    if any(a for _, a in linked):
        print(f"\nAdd this disclosure near the tool recommendations:\n\n*{data.get('disclosure','')}*")
    if not args.write and not linked:
        print("\nNo tool names from the registry appeared in this document.")


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--registry", default=None, help="path to tools.json")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("list"); p.add_argument("--category", default=None)
    sub.add_parser("check")
    p = sub.add_parser("link"); p.add_argument("slugs", nargs="+")
    p = sub.add_parser("set")
    p.add_argument("slug"); p.add_argument("--affiliate", default=None)
    p.add_argument("--clear", action="store_true")
    p = sub.add_parser("stack")
    p.add_argument("slugs", nargs="+"); p.add_argument("--title", default="Recommended Stack")
    p = sub.add_parser("linkify")
    p.add_argument("file"); p.add_argument("--write", action="store_true")
    p = sub.add_parser("disclosure"); p.add_argument("--set", default=None)

    a = ap.parse_args()
    data, path = load(a.registry)

    if a.cmd == "list":
        cmd_list(data, a)
    elif a.cmd == "check":
        cmd_check(data, a)
    elif a.cmd == "link":
        cmd_link(data, a)
    elif a.cmd == "set":
        cmd_set(data, path, a)
    elif a.cmd == "stack":
        cmd_stack(data, a)
    elif a.cmd == "linkify":
        cmd_linkify(data, a)
    elif a.cmd == "disclosure":
        cmd_disclosure(data, path, a)


if __name__ == "__main__":
    main()
