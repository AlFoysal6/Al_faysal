# Final Report Structure

The audit always ends in these seven sections, in this order, with these headings.
The order is deliberate: money first, evidence second, plan last. A client who reads
only section 1 should still know what to do on Monday.

## Standards that apply throughout

**Quote the evidence.** Every finding names what you saw. "Hero headline reads
'Thoughtfully Designed Essentials'" is a finding; "the messaging could be stronger"
is filler. Filler is what clients have already paid for elsewhere.

**Size things in money.** Percentages are abstract. "$11,400/month" gets acted on.
Use `scripts/rps_model.py opportunity` and show the assumptions inline so the number
can be argued with rather than distrusted.

**Mark confidence.** Tag findings **[Observed]**, **[Inferred]** or **[Assumed]**.
This costs nothing and is the main thing that makes an audit survive scrutiny.

**Say which brain each fix serves.** Gator (desire, ease, emotion) or Judge
(friction, doubt). If a recommendation serves neither, cut it.

**Write for the client, not for yourself.** No CRO jargon without a plain-English
gloss on first use.

---

### 1. Executive Summary

Four blocks and a list. Keep it to one page — this is the section the decision-maker
reads and the only one some of them will.

- **Biggest Revenue Opportunity (RPS focus)** — the single largest RPS gain
  available, with the dollar figure, the quadrant it affects, and the evidence.
- **Biggest Conversion Weakness (Judge friction)** — the specific friction losing
  the most money. Name the page and the element.
- **Biggest AOV Opportunity** — the lever with the best profit-per-effort, with the
  threshold or bundle spelled out concretely.
- **Top 5 Recommended Actions** — ranked by value per effort, each with owner-type,
  effort estimate and expected monthly impact.

Open with one honest sentence about the state of the site. Not flattery, not
catastrophising. "This is a well-built store with a clear brand and a mobile buy box
that is costing roughly $14k/month" tells the client you actually looked.

### 2. Five Pillars Scorecard (out of 50)

The table from `five-pillars.md`: score, evidence, and the one fix that moves each
pillar most. Then a short paragraph on what the shape of the scorecard means —
a 4/9/8/8/3 site has a positioning-and-friction problem, not a creative problem, and
saying that shapes where the budget goes.

`Offer: /10 | UVP: /10 | Copy: /10 | Creative: /10 | UI/UX: /10 — Total: /50`

### 3. Customer Research & BDF Plan

Per `customer-research.md` and `community-research.md`.

Lead this section with the community findings, not the avatars. The objection table
is evidence; the avatars are the interpretation of it, and clients trust the order.

- **Objection Frequency Table** — objections ranked by mention count, each with a
  verbatim quote, whether the site currently answers it, and where it must be
  answered. State how many threads/comments the sample came from
- **Customer Language Bank** — verbatim phrasings by theme, with counts, mapped to
  where each belongs in the copy
- **The UVP gap** — where community evidence contradicts what the brand claims to
  sell. Usually the largest single finding in the audit; give it its own paragraph
- 2–3 avatars in full
- Dream outcomes, in customer language, with sources
- Survey questions — post-purchase, exit-intent, cart-abandonment, ready to paste
  into Typeform or Klaviyo
- The 10-step user testing script
- The competitor teardown matrix, filled in as far as evidence allows
- The raw-data extraction checklist
- The heatmap tracking plan

Where evidence was thin, say what's missing and what it would change.

### 4. Offer Stack & AOV Plan

Per `aov-and-popups.md`.

- **Core offer**, written out as the customer would see it
- **Bundle** — named, contents, price, stated saving, placement
- **Free gift** — item, threshold, COGS estimate
- **Threshold** — the specific number, with the AOV maths shown
- **Pre-purchase upsell** — offer, price, placement, and the drop-off risk to watch
- **Post-purchase upsell** — offer sequence
- **Cross-sells** — from co-purchase data where available
- **BNPL placement**
- **The popup flow** — all three steps, with trigger rules and copy
- **Profit check** — for each lever, the projected profit delta at the client's
  margin, flagging any that are revenue-positive and profit-negative

### 5. Landing Page & Copy Package

Per `landing-pages.md`.

- Recommended LP type, with the reasoning
- Section-by-section wireframe in mobile order
- 5 headlines (dream outcome), each on a different angle
- 5 subheadlines (vessel)
- 5 CTAs, each with its objection-handling micro-line
- 6–10 positive FAQs, biggest objection first

Write the copy ready to paste. A client should not have to rewrite it to use it.

### 6. Creative Shot List

A production brief the client can hand to a photographer or shoot on a phone. For
each shot: **what's in frame, why it exists, where it goes on the page, and which
objection or desire it serves.**

Cover at minimum:

| Shot | Purpose |
|---|---|
| **Hero** | Product unmistakable in under a second, in the context of the outcome, human present or implied. Must survive a 9:16 mobile crop |
| **Lifestyle** | The after-state — the customer's life with the problem solved. Sells the dream outcome, not the object |
| **UGC** | Real customers, visibly unpolished, varied body types / homes / settings. Polished fake UGC reads as an ad and wakes the Judge |
| **Founder** | A face and the reason the brand exists. Disproportionately effective for brands under ~$5M |
| **Bundle** | All bundle contents in one frame so the value stack is visible at a glance |
| **Guarantee visual** | The risk reversal rendered as a graphic near the ATC — a badge with the actual terms, not a generic seal |
| **Demonstration** | The mechanism working. Proves the vessel claim |
| **Scale / size** | Product against a known reference. Directly reduces returns |
| **Before / after** | Where the category permits and claims are substantiable |
| **Detail / texture** | Justifies premium pricing where materials are the argument |

Note aspect ratios (1:1 PDP gallery, 9:16 for paid social, 16:9 for above-fold
desktop) and flag which shots are missing entirely today.

### 7. 90-Day ICE Testing Roadmap

Per `testing-roadmap.md`. Three phases, each as a table with ICE scores, estimated
monthly upside, quadrant, primary metric and a runnable-at-this-traffic verdict.

- **Days 1–30 — Quick Wins**
- **Days 31–60 — Strategic Tests**
- **Days 61–90 — Revenue Optimisation**

Close with:

- **Expected cumulative RPS impact** if the roadmap lands, as a range, with the
  assumptions stated
- **What to instrument now** so the results are measurable in 90 days
- **What we still don't know** — the honest list of open questions and the BDF
  instruments that will close them

That last block matters more than it looks. It converts a one-off audit into an
ongoing engagement, and more importantly it is true.

### Appendix A — Recommended Stack

Every tool named anywhere in the report, as a clickable table. Generate it with:

```bash
python3 scripts/toolkit.py stack clarity klaviyo rebuy intelligems gummysearch \
    --title "Recommended Stack"
```

Group by what it unblocks — "to measure the scroll-depth finding", "to run the
threshold test", "to keep listening to communities" — rather than by vendor
category. A client reading an appendix wants to know what to buy to execute *this*
roadmap, not a directory.

Then run `toolkit.py linkify <report>.md --write` so the in-body mentions are
clickable too, and paste the disclosure line beneath this table if any link resolves
to an affiliate URL.

Recommend on merit. If the right tool for this client has no affiliate link,
recommend it anyway — the report's only real asset is that its judgement can be
trusted.

---

## Delivery

Default output is a markdown file, written to disk and delivered with SendUserFile —
audits run long and nobody wants one in a chat window.

Name it `CRO-Autopilot-<brand>-<YYYY-MM-DD>.md`.

For a client-facing version, `assets/report_template.html` is a self-contained
branded shell; drop the rendered sections in, and deliver both the markdown (for
working) and the HTML (for sending). Offer this rather than assuming it.
