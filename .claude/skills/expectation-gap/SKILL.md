---
name: expectation-gap
description: Estimate what the market currently believes about a company - what the price, valuation, consensus estimates and narrative already assume - and whether a research view is actually different. Use inside every deep dive and whenever a held thesis is re-underwritten.
---

# Expectation-gap analysis

The question is never "is this a good company / trend?" but "what must happen for today's price to be fair, and
do I have evidence it will be materially different?"

1. **Price-implied expectations (compute, do not eyeball).** From `fund snapshot`: market cap, net debt, TTM
   revenue / margins / FCF. Reverse the valuation: for a 10% required return (state the rate used), what revenue
   growth and terminal margin over the horizon justify the current enterprise value? Equivalently: what
   earnings in year N at what exit multiple? State the 2-3 operating assumptions the price needs.
2. **Consensus.** Web-search sell-side consensus revenue/EPS for the next two fiscal years, the direction of
   revisions over 3 months, rating distribution, price targets, and company guidance. Record publisher and date
   for each; aggregator numbers are secondary sources - label them. If no reliable consensus is found, say
   `unknown` and lean on price-implied expectations. (No paid estimate feed is configured - this is a known
   data limitation.)
3. **Narrative and positioning.** What do recent call Q&A, research headlines and commentary focus on? Short
   interest, insider transactions (Form 4 on EDGAR), big holder changes if available. Is the idea already a
   crowded consensus long?
4. **History and peers.** Current multiples vs the company's own 5-10 year range and vs 3-5 peers
   (`fund snapshot` each). A low multiple can be correct.
5. **The gap.** Write: (a) the market's view, (b) my view, (c) the measurable difference in a specific line item
   and year, e.g. "FY28 EBIT margin 21% vs ~16% implied", (d) why the market may be wrong (structural reason:
   coverage, time horizon, accounting noise, anchoring, forced selling) and (e) why *I* may be wrong, (f) the
   event that would force repricing, and when.
6. **Verdict.** `material gap` / `partial gap` / `no gap - already priced` / `cannot tell`. For the last two,
   do not invest; record a watch condition instead. A flat or falling share price is not evidence of a gap.
