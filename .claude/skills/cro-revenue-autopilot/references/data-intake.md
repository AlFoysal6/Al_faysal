# Data Intake — Guided Manual Pull

No API credentials are needed. Instead, tell the client exactly which report to
open, which filters to set, and which fields to paste back. Requests phrased as
"send me your GA4 data" get ignored; requests phrased as a click path get answered.

## The rule about asking

Never open with a wall of requests. Run the crawl first, form a hypothesis, then
ask only for the data that would confirm or kill it. Two well-aimed asks get
answered; twelve get archived.

Always state **why** you need each pull and **what decision it changes**. Clients
supply data far more readily when they can see the consequence.

## Tier 1 — the four numbers that unlock everything

If you get nothing else, get these. They convert a qualitative opinion into a
dollar-sized roadmap.

| Number | Where | Why it matters |
|---|---|---|
| Monthly sessions | GA4 → Reports → Acquisition → Traffic acquisition | Denominator for RPS; determines what is testable |
| Conversion rate | GA4 → Monetisation, or Shopify Analytics | Baseline for power calculations |
| AOV | Shopify → Analytics → Average order value | Baseline for AOV levers |
| Contribution margin % | Client's finance, not their analytics | The only way to tell revenue lifts from profit lifts |

Margin is the one people forget and the one that changes recommendations most. A
threshold offer that lifts AOV 12% while giving back 9 margin points is a loss —
`scripts/rps_model.py opportunity` will show that explicitly, but only if you have
the margin.

## GA4

**Device × new/returning performance** (feeds the Four Quadrants — this is the
single most valuable pull):

> GA4 → Explore → Free form. Rows: Device category, New/returning. Columns:
> Sessions, Total revenue, Ecommerce purchases, Session conversion rate.
> Date range: last 90 days. Export as CSV.

From this you compute RPS per quadrant, which almost always reveals that one
quadrant is carrying the business and another is bleeding.

**Landing page performance:**

> Reports → Engagement → Landing page. Add Total revenue and Sessions. Sort by
> Sessions descending, top 20.

Divide revenue by sessions per landing page. High-traffic low-RPS pages are the
fastest money in the audit.

**Funnel drop-off:**

> Explore → Funnel exploration. Steps: session_start → view_item → add_to_cart →
> begin_checkout → purchase. Breakdown by Device category.

The largest percentage drop between two adjacent steps is your primary friction
point. Add-to-cart → begin_checkout collapse means cart friction or shipping shock.
view_item → add_to_cart collapse means the buy box or the offer is failing.

**Site search terms** (underrated):

> Reports → Engagement → Events → view_search_results, or Explore with the
> search_term dimension.

What people search for that you don't sell, or can't find, is a merchandising and
navigation brief written by customers.

## Shopify

- **Products by sell-through:** Analytics → Reports → Sales by product. Get units,
  revenue, and returns per SKU. Sorting product tiles by revenue-per-session rather
  than by "best selling" is a real, cheap AOV lever.
- **Frequently bought together:** Admin → Analytics → Reports → *Sales by product*
  cross-referenced with order-level exports, or an app that reports affinity. If
  unavailable, export 90 days of orders and count co-occurring SKU pairs — worth
  doing manually, because it is the entire basis of the bundle recommendation.
- **Discount usage:** Analytics → Reports → Sales by discount. Heavy code usage
  paired with a "10% off" popup usually means the brand is paying a discount on
  customers who would have bought anyway.
- **Returns by SKU:** high returns concentrated on one product almost always means
  a sizing, scale or expectation problem on the PDP — a creative fix, not a
  logistics one.
- **Repeat purchase rate & LTV by cohort:** Analytics → Customers.

## Meta / Google Ads

- **Top spending ad creative + its landing page.** Ask for a screenshot of the ad
  and the URL it points to. **Message match between ad and landing page is the most
  commonly broken, cheapest-to-fix, highest-value thing in paid ecommerce.** An ad
  promising "50% off winter boots" landing on a generic homepage is a leak you can
  quantify immediately.
- ROAS by campaign, and by device if available.
- **Meta Ad Library** (free, no access needed): search competitors, sort by
  longest-running ads. Ads that have run for months are ads that work — that is a
  free read on competitor offers and angles.

## Klaviyo / email & SMS

- Popup capture rate (submits ÷ displays) and revenue per recipient by flow
- Welcome, abandoned cart, browse abandon flow performance
- Share of total revenue attributed to email/SMS
- **List growth rate vs. discount cost** — a popup capturing at 4% with a 15%
  discount is often net-negative

## Heatmaps & recordings (Hotjar / Clarity / FullStory)

Clarity is free, and a client can grant access in minutes. Ask specifically for:

- **Rage clicks** and **dead clicks** — dead clicks on non-interactive elements
  tell you what customers *expect* to be clickable, which is a free redesign brief
- **Scroll depth on the PDP** — the percentage reaching the ATC is the hard number
  behind the scroll-debt finding
- **Recordings filtered to: mobile, added to cart, did not purchase.** Ten of these
  will teach you more than a week of analytics
- Click maps on the PDP so you can estimate revenue per click by element

## Reviews & support (Yotpo / Judge.me / Gorgias / Zendesk)

- Export all reviews as CSV — this is the customer-language goldmine
- Ask support for the **top 10 pre-purchase questions**. Every question a human has
  to answer before someone will buy is a gap in the page. Answering them on the PDP
  converts support cost into revenue.

## What to do when nothing arrives

Proceed. Run the full audit on crawl evidence, mark every number as **Assumed**,
state the assumptions in one visible block, and use ranges rather than points
("this is worth roughly $8k–14k/month at your stated traffic"). Then hand over the
BDF plan in `bdf-module.md` as the instrument for replacing assumptions with facts.

An audit that is transparent about its assumptions is more useful than one that
hides them, and it sets up the next engagement.
