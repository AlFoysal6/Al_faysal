# The Four Quadrants & the ICE Testing Roadmap

Feeds report section 7.

## The Four Quadrants of Traffic

Site-wide averages hide almost everything that matters. Segment every metric into:

1. **First-Time Mobile**
2. **First-Time Desktop**
3. **Returning Mobile**
4. **Returning Desktop**

These four behave like four different businesses. Typical pattern: first-time mobile
carries the most sessions and the lowest RPS; returning desktop carries the highest
RPS on a fraction of the traffic. A blended CVR of 2.1% might be 0.9% and 4.8%
averaged together — and every recommendation built on the 2.1% is aimed at a
customer who doesn't exist.

**Build this table first, before any recommendation:**

| Quadrant | Sessions | % of traffic | CVR | AOV | RPS | Revenue | % of revenue |
|---|---|---|---|---|---|---|---|
| First-Time Mobile | | | | | | | |
| First-Time Desktop | | | | | | | |
| Returning Mobile | | | | | | | |
| Returning Desktop | | | | | | | |

Then read it for the two things that matter:

- **Where is the volume with the worst RPS?** That's the opportunity. Usually
  first-time mobile, and usually the reason is scroll debt, an unclear offer, or a
  popup firing on load.
- **Where is the RPS highest?** That's the pattern to propagate — whatever the
  returning-desktop experience is doing right often transfers.

Every recommendation should name which quadrant it serves. A fix for returning
desktop on a site that is 71% first-time mobile is a rounding error, however
elegant.

If GA4 data isn't available, say so and reason from category norms and the crawl —
but mark the quadrant table **Assumed** rather than presenting estimates as data.

---

## ICE scoring

**Impact** (1–10) — expected RPS lift, weighted by how much traffic it touches.
Anchor to dollars: use `scripts/rps_model.py opportunity` to size it, then map the
monthly figure to the 1–10 scale. Guessing impact is the main reason roadmaps get
sequenced wrong.

**Confidence** (1–10) — how sure you are it will work. Anchor to evidence type:

| Evidence | Confidence |
|---|---|
| Observed in this client's own data or user testing | 9–10 |
| Strong, repeatedly replicated CRO pattern (e.g. threshold progress bar, sticky mobile ATC) | 7–8 |
| Category norm; competitors all do it | 5–6 |
| Reasoned from principle, no direct evidence | 3–4 |
| Speculative | 1–2 |

Confidence is where audits are dishonest. A recommendation with no evidence behind
it should score 3, and scoring it 3 is what makes the 9s credible.

**Effort** (1–10) — build cost including QA and stakeholder time. Copy change 1;
new module on an existing template 3–4; new template 5–6; checkout change 7–8;
anything requiring a platform migration or custom app 9–10.

**Score = (Impact × Confidence) ÷ Effort.**

Then run `scripts/rps_model.py ice --file backlog.json`, which also reports
**value per effort** where you supply `monthly_upside`. Report both: raw ICE ranks
cheap wins, value-per-effort ranks what actually moves the P&L per dev hour. Where
they disagree, that disagreement is worth a sentence in the report.

---

## Power: is this test even runnable?

Before a test goes on the 30-day plan, check it can reach significance:

```bash
python3 scripts/rps_model.py power --sessions 60000 --cvr 2.1 --mde 8
```

This is the step that separates a real roadmap from a wish list. At 60,000 monthly
sessions and 2.1% CVR, detecting an 8% relative lift needs roughly 119,000 sessions
*per arm* — about four months. Which means: **most small and mid-size stores cannot
A/B test small changes to statistical significance, ever.**

That is not a reason to skip testing. It is a reason to change what you test and
how you judge it:

- **Swing bigger.** Rebuild the whole mobile buy box rather than testing a button
  colour. Large changes produce large effects that are detectable at real traffic
  levels.
- **Pool traffic** rather than splitting by quadrant when volume is thin.
- **Sequence rather than split** for low-traffic sites — ship the change, compare
  against a matched prior period, and accept it as directional.
- **Ship the obvious ones without testing.** Adding a guarantee to the buy box, or
  showing shipping cost before the cart, does not need a test. Spending eight weeks
  of traffic proving a known pattern is a bad use of the traffic.

Say all of this to the client explicitly when their volume is low. Agencies that
promise rigorous A/B testing on 8,000 sessions a month are selling something that
cannot be delivered, and the client usually finds out.

## Testing rules

- **Minimum two full weeks**, always — covers weekday/weekend and a payday cycle,
  even when significance arrives sooner. Early calls are how phantom lifts get into
  case studies and never into the P&L.
- **Primary metric: RPS.** Or profit per session where the lever touches margin.
  Track CVR and AOV as secondary — they explain *why* RPS moved, they don't decide
  the winner.
- **Declare the primary metric before the test starts.** Choosing it afterwards
  from whatever looks good is how a losing test becomes a "win".
- **QA on real devices** before launch — iOS Safari, Android Chrome, desktop. Most
  broken tests are broken on one browser, and the broken arm loses.
- **One change per test**, unless deliberately testing a full redesign as a package.
- **Don't run overlapping tests on the same page** without a plan for interaction.
- **Log the losers.** A documented loser is worth as much as a winner and stops the
  same idea being re-proposed next quarter.

---

## Structuring the 90 days

**Days 1–30 — Quick wins.** Low effort, high confidence, mostly not tests. Copy
changes, adding the guarantee to the buy box, threshold progress bar, popup retrigger
rules, sticky mobile ATC, product tile re-sort, BNPL messaging. These ship and get
measured against prior period. Target visible RPS movement inside the month, because
month one is what earns the rest of the engagement.

**Days 31–60 — Strategic tests.** The big swings that need proper tests: mobile PDP
restructure, new hero and UVP, the recommended landing page type built and tested
against current, bundle module, cart redesign. These are two-to-four-week tests with
declared primary metrics.

**Days 61–90 — Revenue optimisation.** Price testing, post-purchase upsell flows,
threshold tuning, subscription offer, segment-specific experiences by quadrant, and
retesting the winners from days 31–60 at scale. Plus the research loop: post-purchase
surveys running continuously so month four starts with better evidence than month one.

Present each phase as a table:

| # | Test | Quadrant | Hypothesis | Primary metric | I | C | E | ICE | Est. monthly upside | Runnable? |
|---|---|---|---|---|---|---|---|---|---|---|

The hypothesis column should be a real hypothesis — "because X, we expect Y, measured
by Z" — not a description of the change. If you can't write the "because", the test
isn't ready.
