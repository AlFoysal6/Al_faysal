# Evidence Collection Protocol

The audit is only as good as the evidence. This file covers how to get real
evidence about a site you have never seen, in an environment where tooling varies.

## Two paths, in order of preference

**Path A — WebFetch (works almost everywhere).** WebFetch is the reliable route in
hosted environments. It renders the page and answers a prompt against it. The
constraint is that it summarises rather than dumps markup, so the prompt has to
demand verbatim quotes or you get a paraphrase you can't quote back to a client.

**Path B — `scripts/crawl_site.py` (richer, needs direct network access).** This
gives structured signal extraction: which trust patterns appear and which are
absent, detected stack, prices, form field counts, script weight, and on Shopify
the public product catalogue. It requires unrestricted outbound HTTP, which some
sandboxes block. Try it; if it fails on a proxy or 403 error, fall back to Path A
without further attempts.

```bash
pip install requests beautifulsoup4 --break-system-packages
python3 scripts/crawl_site.py https://example.com --out crawl.json --max-pages 6
```

If it succeeds, `signal_rollup.absent` is the most immediately useful field in the
whole output — it lists the trust, proof, urgency and offer patterns that appear
nowhere on the site. Absence is where the recommendations come from.

## Pages to collect, in priority order

Do not audit the homepage alone. Most ecommerce revenue is decided on the product
page and lost in the cart, and a homepage-only audit produces generic advice that
any consultant could have written without looking.

1. **Homepage** — positioning, primary UVP, nav structure, popup behaviour
2. **Best-selling / hero product page** — the buy box, the offer, the proof.
   This is the highest-value page in the audit
3. **Collection or category page** — tile order, filtering, price presentation
4. **Cart** — thresholds, upsells, shipping reveal, trust marks at the decision point
5. **Any paid landing page** — if the client names one, or if ad-library research
   surfaces one. Message match against the ad is often the biggest single leak
6. **Checkout** — usually unreachable without a real session; ask the client for
   screenshots rather than guessing

## The extraction prompt (use with WebFetch)

Ask for verbatim text and explicit absence. "Say ABSENT" is the load-bearing
instruction — without it the model omits missing elements silently and you can't
tell absence from an extraction failure.

> Extract the following from this page, quoting exactly and never paraphrasing.
> Where an item does not exist on the page, write ABSENT.
>
> 1. The hero headline, word for word.
> 2. The hero subheadline, word for word.
> 3. Every button and call-to-action label, in the order they appear.
> 4. Price, any compare-at/strikethrough price, and any per-unit or per-use price.
> 5. Star rating and review count, exactly as displayed.
> 6. Any guarantee, warranty, or returns promise — quote the full wording and say
>    where on the page it appears.
> 7. Any shipping offer or free-shipping threshold — quote it and say where it appears.
> 8. Any bundle, multi-buy, subscribe-and-save, or free-gift offer.
> 9. Any BNPL messaging (Klarna, Afterpay, Affirm, Shop Pay instalments).
> 10. Any scarcity or urgency wording.
> 11. The first three customer review quotes, verbatim.
> 12. All FAQ questions and answers.
> 13. What appears above the fold on mobile, in order, before any scrolling.
> 14. Roughly how far down the page the add-to-cart button first appears.
> 15. Any popup or overlay, what triggers it, and what it asks for.

Run this per page. Keep the raw returns — you will quote from them in the report,
and quoted evidence is what separates this from a template.

## Reading customer language

Review text is the highest-value raw material in the entire audit and the most
commonly skipped. It is the only free source of the customer's own words, and the
words customers use unprompted are the words that should appear in the headline.

When collecting reviews, harvest specifically:

- **Dream outcomes** — what they say changed. "I stopped dreading my commute."
- **Pre-purchase objections that got resolved** — "I was worried it'd be too heavy,
  it isn't." Every one of these is a Judge objection that should be answered on the
  page *before* purchase, not discovered in review 47.
- **Repeated phrasings** — if eleven reviews say "finally", that word belongs in
  the copy.
- **Unexpected use cases** — often a whole untapped segment.
- **Negative reviews** — the 2- and 3-star reviews name the friction and the
  mismatch between promise and reality. They are more useful than the 5-stars.

Also mine competitor reviews the same way. Competitor 1-star reviews are a list of
UVPs you can claim.

## Competitor collection

Identify 3–5 real competitors: who ranks for the category term, who the client
names, and who appears in the same ad space. For each, collect the homepage hero,
one product page, and their offer structure using the same extraction prompt.

The deliverable is the comparison, not the description. What you are looking for is
the axis on which the client can be uniquely best — which usually means finding the
thing every competitor is silent about.

## When the crawl fails

Sites that block automation, sit behind Cloudflare, render entirely in JS, or are
geo-gated will defeat both paths. Do not fake it and do not quietly produce a
generic audit. Say plainly which pages could not be read, then either:

- Ask the client for screenshots of the homepage, PDP (full scroll), cart and
  checkout — mobile and desktop, and
- Run the audit on everything you *can* see, and mark inferred sections clearly.

An audit that says "I could not read your checkout, here is what I need from you"
is more trustworthy than one that invents a checkout.

## Recording confidence

Tag every finding as one of:

- **Observed** — quoted directly from the page or from client data
- **Inferred** — reasoned from category norms and partial evidence
- **Assumed** — a placeholder that needs client input

Clients act on Observed findings immediately and get to decide how much weight to
put on the rest. Blurring the three is how audits lose credibility in week three,
when someone checks.
