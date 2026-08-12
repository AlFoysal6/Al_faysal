# Customer Research: Avatars + the Billion-Dollar Data Funnel

Feeds report section 3. Two halves: build avatars from whatever evidence exists,
then hand over the research plan that replaces guesses with facts.

The governing idea:

> **Ask customers what they want, give them what they want, and they will give you
> what you want — which is money.**

Most CRO fails because someone skipped the asking and went straight to opinions
about button colours.

---

# Part 1 — Customer Avatars

Build **2–3 avatars**. One is lazy; five is a document nobody reads. Two or three
force the real decision: who gets the hero, and who gets the secondary UVP.

Segment by **buying motivation**, not demographics. "Women 25–40" is not an avatar;
it is a media-buying target. "The person who has already tried three things that
didn't work and is now sceptical" is an avatar, because it tells you what the page
must say.

Useful segmentation axes:

- First-time vs. returning (maps directly onto the Four Quadrants)
- Buying for self vs. buying as a gift — different objections entirely
- Problem-aware vs. solution-aware vs. brand-aware
- Price-led vs. outcome-led

## Avatar output format

Produce this for each avatar. Every field should be answerable from evidence; mark
any field you had to guess.

**Avatar name** — a memorable handle the whole team will actually use.
"Sceptical Sarah, who has already been burned twice" beats "Segment B".

**Demographics** — only what changes a decision. Age band, income band, location
if it affects shipping expectation or seasonality. Skip the rest; it's filler.

**Psychographics** — identity, values, what they'd be embarrassed to admit,
what they want to be seen as. This is where the emotional hook comes from.

**Primary desire (the Gator)** — the emotional want underneath the practical need.
Not "wants a good mattress"; "wants to stop waking up feeling like they wasted the
night."

**Primary pain** — the thing that made them start searching today. Every product
purchase has a trigger event; name it.

**Dream outcome** — the after-state, described the way they would describe it.
This becomes the headline. Pull the exact phrasing from reviews wherever possible.

**Purchase trigger** — the specific thing that flips them from browsing to buying.
Often surprisingly small: a size chart, a real photo of a person their size, a
guarantee that removes the last excuse, a friend's recommendation.

**Main objection (the Judge)** — the reason they close the tab. Usually one of:
"will it work for *me*", "is this worth the price", "what if it's wrong and I'm
stuck with it", "can I trust this company". Name the specific version.

**Common language** — 5–10 verbatim phrases they actually use. Quote from reviews,
support tickets, Reddit, TikTok comments. These go into headlines and FAQs
unchanged. This field is the most valuable one on the page and the most often
filled with invented copywriter-speak — resist that.

**Where they are before they land** — the ad, the search, the recommendation. It
determines what the page has to match.

**What this avatar needs the page to do** — one sentence, actionable.

---

# Part 2 — The Billion-Dollar Data Funnel (BDF)

When data is missing, don't guess quietly — hand over the plan that gets it. These
six instruments are ordered by speed-to-insight. All six are deliverables the
client can execute this week.

## 1. Surveys

Keep them short. A 3-question survey that gets answered beats a 12-question survey
that gets abandoned. Ask open questions where you want language, closed questions
where you want counts.

### Post-purchase survey (fires on the thank-you page)

Highest-value survey in ecommerce. The customer just decided yes, and can still
remember why.

1. What made you decide to buy today — and what nearly stopped you? *(open; this
   single question yields both the purchase trigger and the top objection)*
2. What were you using or doing before you found us?
3. What problem are you hoping this solves? *(open — dream outcome, in their words)*
4. How did you first hear about us? *(open, not a dropdown — dropdowns overstate
   whatever you listed)*
5. If we'd been out of stock, where would you have gone instead? *(reveals the true
   competitive set, which is rarely who the client thinks)*

### Exit-intent survey (fires on exit intent, non-purchasers)

1. What were you looking for today that you didn't find?
2. What's stopping you from ordering right now? *(open — do not offer options;
   volunteered objections are the real ones)*
3. Is there anything you'd need to know before you'd feel comfortable buying?

### Cart-abandonment survey (email or on-site, 1–4h after abandonment)

1. You left something behind — what changed your mind? *(single open question;
   this alone will surface the shipping-cost problem if there is one)*
2. If we could fix one thing about the checkout, what would it be?
3. Were you comparing us to something else? Which?

### Review-request follow-up

1. What almost stopped you buying, and how did it turn out?
   *(This produces the exact copy for objection-handling on the PDP: an existing
   customer voicing the objection and then dismissing it is the most persuasive
   asset on any page.)*

## 2. Raw data extraction checklist

Full click paths are in `data-intake.md`. The minimum viable set:

- [ ] Sessions, revenue, transactions — last 90 days
- [ ] The same, split by device × new/returning (the Four Quadrants)
- [ ] Top 20 landing pages by sessions, with revenue → compute RPS per page
- [ ] Funnel: session → view_item → add_to_cart → begin_checkout → purchase, by device
- [ ] AOV, and AOV distribution (not just the mean — the mean hides the threshold
      opportunity; you need to see where orders actually cluster)
- [ ] Contribution margin %
- [ ] Top SKUs by revenue and by return rate
- [ ] Co-purchase pairs from 90 days of order exports
- [ ] Discount code usage as a share of orders
- [ ] Site search terms with zero results

## 3. Competitor teardown matrix

Fill for the client plus 3–5 competitors. Build it as a table so the gap is visible
at a glance — the empty column is the strategy.

| | You | Comp A | Comp B | Comp C |
|---|---|---|---|---|
| Hero headline (verbatim) | | | | |
| Stated UVP | | | | |
| Entry price / hero price | | | | |
| Free shipping threshold | | | | |
| Guarantee (length + terms) | | | | |
| Bundle offer | | | | |
| Subscription offer | | | | |
| BNPL offered | | | | |
| Star rating + review count | | | | |
| Social proof type used | | | | |
| Popup: trigger + offer | | | | |
| Longest-running ad angle *(Meta Ad Library)* | | | | |
| Scroll depth to ATC (mobile) | | | | |

Then answer two questions in prose: **what is everyone saying?** (that's the
category baseline, and saying it louder wins nothing) and **what is nobody saying?**
(that's the opening).

## 4. User testing — 10-step task list

Recruit 5 people who match the primary avatar and have never seen the site.
Five is genuinely enough; the same three problems will surface by participant four.
Run on **mobile**, screen-recorded, thinking aloud.

1. Here's the homepage. Without clicking anything, tell me what this company sells
   and who it's for. *(tests UVP clarity — the 5-second test)*
2. Who do you think this is made for? Does that include you?
3. Find the product you'd be most likely to buy. Talk me through as you go.
4. On this product page: what exactly do you get for the price?
5. What questions do you still have that the page hasn't answered?
   *(every answer is a PDP content gap)*
6. Is there anything here that makes you hesitate or doubt them?
   *(direct Judge detection)*
7. What would you expect shipping to cost, and how long to arrive?
   *(mismatch here predicts cart abandonment)*
8. Add it to your cart and go as far as you can toward buying without paying.
9. On a scale of 1–10, how confident are you that this will work for you? What
   would have made it a 10? *(the gap is your risk-reversal brief)*
10. If you decided not to buy, where would you go instead, and why?

Record: where they paused, what they scrolled past, what they re-read, what they
tapped that wasn't tappable, and every question they asked out loud.

## 5. Heatmap tracking plan — Revenue Per Click

Set up Clarity (free) or Hotjar. Instrument these elements, because the goal is not
"what gets clicked" but **what gets clicked by people who then spend money**:

| Element | What the data tells you |
|---|---|
| Primary hero CTA | Whether the hero earns the click at all |
| Add-to-cart (each position, if repeated) | Which position carries the revenue; whether sticky ATC is needed |
| Variant / size selectors | Hesitation and re-selection = a sizing confidence problem |
| Review section entry | How many need proof before deciding |
| Size guide / spec link | High engagement = missing information in the buy box |
| Shipping & returns link | High clicks = the offer isn't clear where it should be |
| Image gallery / zoom | Heavy zooming = the images aren't answering a question |
| BNPL widget | Real demand for payment flexibility |
| Bundle / upsell module | Whether the AOV lever is even seen |
| FAQ accordions | Which specific doubts are live |
| Nav items | Whether the nav is helping or is homework |

Then segment recordings four ways — first-time mobile, first-time desktop,
returning mobile, returning desktop — and watch ten of each. Rage clicks and dead
clicks go straight onto the roadmap as quick wins.

## 6. Expert review checklist

For a CRO, UX or copy specialist reviewing the site independently:

**CRO** — Is the offer clear above the fold? Is risk reversed at the decision
point? Is there a reason to buy today? Is the primary metric being tracked RPS or
CVR? Are thresholds and upsells present at cart? Is anything competing with the ATC
for attention?

**UX** — Scroll debt to ATC on mobile. Tap target sizes. Guest checkout present.
Express wallets above the fold at checkout. Form field count. Error handling.
Is shipping cost knowable before the cart?

**Copy** — Is the headline a dream outcome or a feature? Does the subhead deliver
the vessel? Is the UVP differentiated or generic? Are objections answered before
they're raised? Do FAQs reassure or plant doubt? Does the copy use customer
language or internal language?

**Creative** — Is the product identifiable in one second? Are humans present? Is
there UGC, and does it look real? Are scale and size communicated? Does the hero
survive a mobile crop?

**Analytics** — Is ecommerce tracking firing correctly on all four funnel steps? Is
revenue attributed by device and by new/returning? Is there a testing tool
installed, and is it QA'd on mobile?
