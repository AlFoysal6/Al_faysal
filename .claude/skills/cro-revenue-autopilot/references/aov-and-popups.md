# AOV, Upsells & the Perfect Popup

Feeds report section 4. AOV levers are usually the fastest money in an audit
because they don't require winning more customers — they require earning more from
the ones already converting. A 12% AOV lift and a 12% CVR lift produce the same
revenue, but the AOV lift needs no new traffic and typically ships in days.

**Before recommending any of these, get contribution margin.** Most AOV levers buy
their lift with margin. `scripts/rps_model.py opportunity --discount-cost-pct` will
tell you whether a lever is profit-positive; without margin you are guessing, and
an agency recommendation that raises revenue while lowering profit is worse than no
recommendation.

---

## The 9 levers

### 1. Bundles (frequently bought together)

Build from actual co-purchase data, not from what looks tidy. Export 90 days of
orders and count SKU pairs; the real pairs are frequently surprising.

- Show the bundle **on the PDP, above the fold if possible** — bundles discovered at
  cart convert far worse than bundles considered during the decision
- State the saving in both dollars and percent; the Gator wants the dollar figure
- 3 items is the sweet spot. Beyond that it becomes a configuration task, and
  configuration wakes the Judge
- Name the bundle after the outcome, not the contents — "The Full Night's Sleep
  Kit", not "Bundle #3"

### 2. BNPL messaging (Klarna / Afterpay / Affirm / Shop Pay)

Most stores install BNPL and then hide it. The lift comes from the *messaging*, not
the integration.

- Place "or 4 payments of $X" **directly beneath the price**, in the buy box
- Repeat it at cart and checkout
- Biggest effect on higher-ticket items and on younger demographics
- This reframes the price without discounting it — one of the very few AOV levers
  that costs no margin, which is why it should usually be recommended first

### 3. Threshold offers

The single most reliable AOV lever in ecommerce.

**Set the threshold 20–30% above current AOV.** Below that it's free money given to
people already spending it; far above it and nobody reaches.

- AOV $75 → threshold $95
- AOV $120 → threshold $150

Then decide what sits behind it. In descending order of margin efficiency:

1. **Free shipping** — highest perceived value per margin point, because customers
   overvalue it dramatically
2. **A free gift** — costs you COGS, not retail; perceived value can far exceed cost
3. **A dollar discount** ("$10 off orders over $95") — most expensive; use last

**The progress bar is the mechanic that makes it work.** "You're $18 away from free
shipping" in the cart drawer converts a completed decision into a second one. Show
it in the cart drawer, the cart page, and as a sticky bar once an item is added.
Without the bar you have a policy; with it you have a lever.

### 4. Price testing

Rarely tested, disproportionately valuable. Test +10% and +15% on a control SKU.

Judge on **profit per session, not conversion rate** — CVR will usually fall
slightly and profit will often rise. This is precisely the case where CVR as a
primary metric leads teams to the wrong decision, and it is worth saying so
explicitly in the report.

Note that price tests need clean traffic splitting and can be operationally awkward
on some platforms; flag effort honestly.

### 5. Free gift tiers

"Spend $X, get Y free." Choose a gift with high perceived value and low COGS —
often a sample of a product you want to seed for repeat purchase, which makes the
lever pay twice.

Tiering ("spend $75 get the balm, spend $120 get the balm and the mask") extends the
lever, but stop at two tiers. Three becomes a puzzle.

### 6. Product tile ordering by RPS

Collection pages are usually sorted by "best selling" (unit count) or by manual
merchandising instinct. **Sort by revenue per session instead.** A product that
sells fewer units at triple the price and converts well outperforms a cheap
best-seller on every dimension the business cares about.

Near-zero effort, no design work, no margin cost. Frequently the highest ICE score
in the entire roadmap, and almost nobody does it.

### 7. The power of free

Free is not a discount; it's a category change. "Free shipping" outperforms a
discount of equal value consistently, because the Gator processes free as removing
an obstacle rather than reducing a cost.

Deploy: free shipping (with threshold), free returns, free gift, free guide or
consultation, free personalisation, free extended warranty. Say the word "free"
explicitly — "complimentary" and "included" do not carry the same weight.

### 8. Pre-purchase upsells

Offered between add-to-cart and checkout. Rules that make them work:

- **Cheaper than the main item** — ideally 20–40% of it. An upsell that costs more
  than the anchor purchase restarts the decision
- **One click, no re-entry of anything**
- **Highly relevant** — the thing that makes the main purchase work better
- **One offer, not a carousel.** Two offers halve the take rate on both

Watch the risk: a pre-purchase upsell inserts a step into a completed decision. If
add-to-cart → checkout drop-off worsens, the upsell is costing more than it earns.
Measure this specifically.

### 9. Post-purchase upsells

The best real estate in ecommerce. The customer has already paid, trust is at its
peak, and payment details are captured — so there is no risk to the original order.
This is the one place aggression is appropriate.

- Trigger on the thank-you page, one click, no re-entry of payment
- Go harder here: bulk discounts ("add 2 more at 40% off"), complementary products,
  subscription conversion
- Because the original conversion is banked, a declined upsell costs nothing
- Sequence two offers if the first is declined; unlike pre-purchase, this is safe

---

## The Perfect Popup

Popups are usually implemented in the way most likely to fail: on page load, before
the visitor knows what the site sells, asking for an email in exchange for a
discount that trains customers to never pay full price again.

### The flow

**Step 1 — a yes/no question.** Not a form. "Want 10% off your first order?" with
[Yes please] / [No thanks].

This works for a reason worth understanding: a yes/no question asks for a decision
instead of data. Saying yes is a micro-commitment, and someone who has just said yes
is dramatically more likely to complete the form that follows than someone shown
that form cold. It also filters — people who click yes are self-identified buyers,
which raises the quality of the list, not just the size.

Write the "no" option without shaming ("No thanks" — never "No, I hate saving
money"). Confirmshaming produces a measurable brand cost and increasingly a
regulatory one, and it converts worse than a clean no anyway.

**Step 2 — email capture.** One field. The reward is already agreed; this is
delivery, not persuasion.

**Step 3 — SMS capture, framed as a club.** "Want first access to drops? Join the
VIP Text Club." SMS drives materially higher revenue per subscriber than email, and
asking after the email is captured costs nothing — the email is already banked if
they decline.

### Triggering

**Exit intent, or 50% scroll depth — whichever fires first. Never on page load.**

A load-triggered popup interrupts before the visitor knows whether they want
anything, which is why it converts poorly and why Google penalises intrusive mobile
interstitials. Fifty percent scroll depth means demonstrated interest. Exit intent
means the session was ending anyway, so the popup costs nothing.

On mobile, exit intent doesn't exist in the same way — use scroll depth plus a
time-on-page floor (say 25 seconds) instead, or trigger on back-button intent.

### Further rules

- Suppress for anyone with an item in cart. Interrupting a live purchase to offer a
  discount converts a buying customer into a discounted buying customer
- Suppress for returning customers already on the list — show them something else
  or nothing
- Frequency cap: once per visitor per 30 days
- Dismissal must be a real, obvious, thumb-reachable X

### On the discount itself

A 10% popup discount is often reflexive rather than reasoned. Test non-discount
incentives against it: free shipping on the first order, a free gift, early access,
or genuinely useful content (a fit guide, a routine builder). These capture emails
without training the customer that the list price is fictional.

Where the client has heavy discount-code usage in their Shopify data alongside a
discount popup, say so plainly — they are likely paying a margin point on customers
who would have converted regardless, and the test is worth running.
