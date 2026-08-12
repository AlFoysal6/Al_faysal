---
name: cro-revenue-autopilot
description: >-
  Run a full conversion-rate-optimisation audit and revenue plan for any ecommerce
  or lead-gen website from just a URL, producing a Five Pillars scorecard, customer
  avatars, offer and AOV plan, landing page copy, creative shot list and a 90-day ICE
  testing roadmap focused on Revenue Per Session and profit. Use this whenever someone
  gives a website URL and asks about conversion, CRO, RPS, AOV, revenue per session,
  why a site isn't converting, how to increase average order value, landing page or
  product page improvements, offer or pricing strategy, upsells, bundles, popups,
  checkout friction, or an audit, teardown or review of a store — and also when they
  describe the symptom rather than the fix ("our traffic is fine but sales are flat",
  "we're paying for ads that don't convert", "how do I get customers to spend more").
  Applies the Billion Dollar Websites frameworks — please the subconscious Gator,
  avoid waking the analytical Judge.
---

# CRO Revenue Autopilot

An automated CRO research and optimisation engine. Give it a URL, it produces a
complete revenue audit and 90-day plan.

## The governing principle

> **Please the subconscious "Gator" — desire, ease, emotion.
> Avoid waking the "Judge" — friction, doubt, logic.**
>
> **Ask customers what they want, give them what they want, and they will give you
> what you want, which is money.**

Every recommendation must serve one of those two brains. If it serves neither, it
does not belong in the report.

## The metric

**Revenue Per Session, and profit.** Not conversion rate.

CVR is a vanity metric because it can be improved by methods that lose money —
discounting, or driving away high-intent low-volume traffic — and it can look flat
while revenue climbs. RPS × sessions is the revenue line. RPS × margin is the only
version that pays anyone. When a lever touches margin (thresholds, bundles, free
gifts, discounts), judge it on **profit per session** and say so explicitly.

Report CVR and AOV as diagnostics that explain *why* RPS moved. Never as the verdict.

---

# Inputs

**Required:** the website URL. That is the only thing the user must supply.

**Optional, and worth asking for once:** industry, monthly traffic, primary traffic
source, AOV, conversion rate, contribution margin, product category, target
customer, and known goal (increase AOV / increase conversion / improve landing
pages / full CRO audit).

If only the URL arrives, run the whole thing anyway. Ask for optional inputs *once*,
briefly, and make clear you're proceeding regardless:

> Running the full audit on <url> now. If you have these four numbers handy they'll
> let me size everything in dollars rather than percentages — monthly sessions,
> conversion rate, AOV, and contribution margin. If not, I'll model it and flag the
> assumptions.

Do not block on the answer. An audit that arrives with clearly-marked assumptions
beats one that never arrives. **Contribution margin is the number to push hardest
for** — without it you cannot tell a revenue win from a profit loss.

If the user names a goal, weight the report toward it — but still deliver all seven
sections, because the causes usually sit outside where the client thinks they are.

---

# Workflow

Track this with a task list; the audit has enough steps that visible progress
matters to the person waiting.

## Step 1 — Collect evidence

Read `references/crawl-protocol.md` first. Summary:

- **WebFetch is the primary tool.** It works in hosted environments. Use the
  verbatim extraction prompt in that file — demanding exact quotes and explicit
  "ABSENT" is what makes the output usable as evidence.
- `scripts/crawl_site.py` gives richer structured signal extraction where direct
  network access is available. Try it once; if it fails on a proxy or 403, fall
  back to WebFetch and don't retry.

Collect, in priority order: homepage, **best-selling product page**, collection
page, cart, and any named paid landing page. A homepage-only audit produces generic
advice — the product page and cart are where the money is decided and lost.

Then collect **customer language**: product reviews on-site, and reviews of the top
2–3 competitors. This is the highest-value raw material in the audit and the most
commonly skipped. Reviews contain dream outcomes, resolved objections, and the exact
words that should appear in the headline.

Identify 3–5 real competitors and run the same extraction on their homepage and one
product page.

If pages can't be read — Cloudflare, JS-only rendering, geo-gating — say so plainly,
ask for screenshots, and run the audit on what you can see. Never invent a checkout.

## Step 2 — Mine the communities

Read `references/community-research.md`. **Do this before writing avatars**, because
avatars built from community evidence are research and avatars built from imagination
are astrology with a stock photo.

On-site reviews are post-purchase and addressed to the brand — they tell you what
satisfied customers valued. Reddit, Quora, YouTube comments and competitor Amazon
reviews are pre-purchase and addressed to peers, where nobody is being polite. That
is the Judge speaking out loud, with the objection stated plainly instead of
expressed silently as a bounce.

Use WebSearch with patterns like `site:reddit.com "<competitor>" worth it` or
`site:reddit.com "anyone know a" "<category>" that`, then WebFetch the threads.
Search the **problem**, not the product — people who haven't found the category yet
describe the symptom, and that phrasing is what the headline needs.

Cover the client's brand plus 2–3 competitors, across at least three sources,
until new threads stop producing new objections (usually 60–120 items).

Two deliverables come out of this, and both go in section 3:

- **Objection Frequency Table** — objections ranked by how often they appear, each
  mapped to whether the site currently answers it and where it must be answered.
  Every high-frequency **No** in that column is money leaking, and you can price it.
- **Customer Language Bank** — verbatim phrasings grouped by theme with counts.
  Feed these into copy *unchanged*; polishing them is what turns them back into
  marketing and wakes the Judge.

Where community evidence contradicts the brand's stated UVP — and it often does —
say so directly and lead with it. That gap is usually the largest finding in the
audit and the one the client cannot generate internally.

Stay on public pages, aggregate rather than identify individuals, and remember these
samples are self-selected and vocal: excellent for discovering *which* objections
exist, unreliable for estimating *what share* of buyers hold them. Tag the quote
**[Observed]** and any prevalence claim **[Inferred]**.

## Step 3 — Ask for data, narrowly

Read `references/data-intake.md`. Don't send a wall of requests. Run the crawl,
form a hypothesis, then ask only for the pulls that would confirm or kill it, each
with a click path and a reason. Two well-aimed asks get answered; twelve get
archived.

Proceed without them if nothing arrives.

## Step 4 — Score the Five Pillars

Read `references/five-pillars.md` and score Offer, UVP, Copy, Creative, UI/UX out of
10 each.

Score honestly. The failure mode is diplomatic generosity — sites cluster at 6–7
because 6–7 feels polite. A site with no guarantee, no reviews above the fold and a
generic headline is a 3, and saying so is what makes the roadmap credible. Most real
sites land 22–33 out of 50.

Anchor every score to quoted evidence. A score without evidence is an opinion, and
clients who have bought an audit before can tell the difference.

## Step 5 — Build the quadrants and size the money

Read `references/testing-roadmap.md`.

Segment everything into the **Four Quadrants**: first-time mobile, first-time
desktop, returning mobile, returning desktop. These behave like four different
businesses, and a blended average conceals the entire problem. Find the quadrant
with high volume and low RPS — that's the opportunity.

Then size every material opportunity in dollars:

```bash
python3 scripts/rps_model.py baseline --sessions 60000 --cvr 2.1 --aov 78 --margin 0.62
python3 scripts/rps_model.py opportunity --sessions 60000 --cvr 2.1 --aov 78 \
    --lever "Threshold at \$95" --aov-lift 12 --margin 0.62 --scope 0.7 --discount-cost-pct 9
```

The `--scope` flag (share of traffic the fix touches) and `--discount-cost-pct`
(margin handed back to buy the lift) are what stop projections being fiction. The
script will tell you when a lever raises revenue and lowers profit — that finding is
often the most valuable thing in the report.

## Step 6 — Build the modules

Work through these, reading each reference as you reach it rather than all at once:

| Module | Reference |
|---|---|
| Avatars + BDF research plan | `references/customer-research.md` |
| Community/social VOC findings | `references/community-research.md` |
| Offer stack, 9 AOV levers, popup flow | `references/aov-and-popups.md` |
| LP type selection + copy package | `references/landing-pages.md` |
| ICE roadmap + power checks | `references/testing-roadmap.md` |

## Step 7 — Check every test is actually runnable

Before anything goes on the 30-day plan:

```bash
python3 scripts/rps_model.py power --sessions 60000 --cvr 2.1 --mde 8
```

This is the step that separates a real roadmap from a wish list. Most small and
mid-size stores **cannot** A/B test small changes to significance — at 60k sessions
and 2.1% CVR, detecting an 8% lift takes about four months. When that's the case,
say so and change the approach: swing bigger, pool traffic, sequence instead of
split, or ship known-good patterns without testing them. Promising rigorous A/B
testing at 8,000 sessions a month is selling something undeliverable.

Score the backlog:

```bash
python3 scripts/rps_model.py ice --file backlog.json
```

## Step 8 — Write the report

Read `references/report-template.md` and follow the seven-section structure exactly.

Write to a markdown file — audits run long and nobody wants one in a chat window —
then deliver with SendUserFile. Name it `CRO-Autopilot-<brand>-<YYYY-MM-DD>.md`.

Offer the client-facing HTML version (`assets/report_template.html`) rather than
assuming it.

### Make every tool recommendation clickable

A recommendation the client has to go and Google is a recommendation with friction
in it — the same friction the audit is telling them to remove. Every tool named in
the report should be a link.

`assets/tools.json` holds the registry (55 tools) with an `affiliate` slot per tool.
Links resolve to `affiliate` when it is filled and fall back to the official homepage
when it is not, so the operator sets a link once and every future audit picks it up.

After writing the report, run:

```bash
python3 scripts/toolkit.py linkify CRO-Autopilot-acme-2026-08-12.md          # preview
python3 scripts/toolkit.py linkify CRO-Autopilot-acme-2026-08-12.md --write  # apply
```

It links only the first mention of each tool, and leaves code spans, code blocks and
existing links alone. Always preview before writing.

To render a standalone stack table — good as an appendix:

```bash
python3 scripts/toolkit.py stack clarity klaviyo rebuy intelligems --title "Phase 1 stack"
```

**Include the disclosure line whenever any resolved link is an affiliate link.**
`stack` prints it automatically and `linkify` reminds you to paste it. This is not
optional politeness: the FTC's endorsement rules and their equivalents elsewhere
require disclosing a material connection, and in a paid audit an undisclosed
commission is the kind of thing that costs an agency the client when it surfaces
later. Disclosed, it costs nothing — clients expect it and it doesn't suppress
sign-ups. Edit the wording with `toolkit.py disclosure --set "..."`.

The recommendation itself must still be made on merit. If the best tool for a
client's situation has no affiliate link, recommend it anyway — the audit's value
is its judgement, and steering it is the one thing that would make it worthless.

## Step 9 — Verify before delivering

Run these checks. They catch the failure modes that make audits worthless:

- [ ] Every Five Pillars score has quoted evidence beneath it
- [ ] Every finding is tagged **[Observed]**, **[Inferred]** or **[Assumed]**
- [ ] Every material recommendation has a dollar figure with stated assumptions
- [ ] Every AOV lever has been profit-checked, not just revenue-checked
- [ ] Every roadmap item names its quadrant and its primary metric
- [ ] The objection table states its sample size and marks prevalence claims [Inferred]
- [ ] Every tool mentioned is clickable, with the disclosure line present if any
      link resolved to an affiliate URL
- [ ] Every 30-day test has passed the power check, or is explicitly a ship-don't-test
- [ ] Nothing in the report could have been written without visiting this specific
      site. **This is the test that matters most.** If a section would read the same
      for any store in the category, it is filler — cut it or replace it with
      something you actually observed.
- [ ] Headline recommendations use the customer's own language, quoted from reviews

---

# How to be useful rather than impressive

**Specificity over volume.** Three findings with quoted evidence and dollar sizing
beat thirty generic best practices. The client can already Google best practices.

**Absence is the finding.** What is *missing* from a page is usually worth more than
what is present — no guarantee near the ATC, no shipping message before the cart, no
humans in the creative, no threshold in the cart. `crawl_site.py` reports absent
signals explicitly for exactly this reason.

**Name the page and the element.** "Improve trust signals" is not actionable.
"The PDP buy box has no guarantee — the 90-day return policy exists but only appears
in the footer, four taps away" is.

**Be honest about what you couldn't see.** Marking a section as inferred costs
nothing and buys the credibility of everything you did observe. Inventing a checkout
flow you couldn't reach destroys it.

**Lead with the money.** The client decides what to fund in the first page. Put the
biggest number there.

**Watch for the revenue-up-profit-down trap.** It's the most common way CRO
recommendations quietly damage a business, and catching it is the thing an expert
does that a template can't.

---

# Files

```
scripts/
  crawl_site.py      Structured CRO signal extraction (needs direct network access)
  rps_model.py       RPS/profit baselines, opportunity sizing, test power, ICE scoring
  toolkit.py         Clickable, affiliate-aware tool links; stack tables; linkify
references/
  crawl-protocol.md      How to collect evidence; the verbatim extraction prompt
  community-research.md  Reddit/Quora/social VOC: objections, language, competitors
  data-intake.md         Exact click paths for GA4/Shopify/Meta/Klaviyo/Clarity pulls
  five-pillars.md        Scoring rubrics for Offer, UVP, Copy, Creative, UI/UX
  customer-research.md   Avatar format + the six BDF instruments (surveys, testing, etc.)
  aov-and-popups.md      The 9 AOV levers and the perfect popup flow
  landing-pages.md       LP type selection, wireframes, and the copy package
  testing-roadmap.md     Four Quadrants, ICE scoring, power checks, 90-day structure
  report-template.md     The exact seven-section output format
assets/
  report_template.html   Self-contained branded shell for client-facing delivery
  tools.json             55-tool registry with your affiliate link slots
```

**First-run setup for the operator:** add your affiliate links once with
`python3 scripts/toolkit.py set <slug> --affiliate "https://..."`, and check
coverage with `python3 scripts/toolkit.py check`. Everything works unconfigured —
unset tools simply link to their official homepage.
