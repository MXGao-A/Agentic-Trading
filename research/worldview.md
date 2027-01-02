# Worldview - how I think the world is changing

This is the layer above individual theses: explicit beliefs about how industries and the economy will change,
each with a probability, the causal logic, what the market already assumes, who gains and loses, what would
change my mind, and the predictions that test it. Opportunities are derived from here, not picked out of news.

Rules
- A belief is only written after real work (primary documents, own arithmetic, base rates). Topics I have not
  researched stay under "Open questions" - an honest blank is better than a borrowed opinion.
- Every belief carries at least one registered prediction tagged `"view": "W-xx"`; `fund eval` scores each belief.
- Beliefs are revised by appending to the belief's log (date, what changed, why). Old text is never deleted; each
  revision of this file is registered with `fund note worldview ...` so its hash is in the ledger.
- A belief with resolved predictions clearly worse than chance is retired, and the reason goes to `fund add lesson`.

---

## W-01 Memory is still a cycle; long-term contracts protect volume, not price
Created 2026-12-06 · confidence that the core claim holds: **0.70**

**Claim.** The 2025-26 memory boom ends the way every earlier one did - with a supply response and a large price
fall - but later and from a higher floor than before. Micron's gross profit will fall by more than half from its
peak fiscal year within two fiscal years of that peak. The peak fiscal year is more likely FY2027 or FY2028 than
later.

**Why (causal chain).**
1. *Fact* - Prices, not volumes, made the boom: FY26 DRAM ASP +~180%, NAND ASP +~200%, bits only +mid-20% each
   (E-0025). Gross margin 86.8% means cost is ~13% of price (E-0024). Profit is therefore almost entirely price.
2. *Fact* - At those margins every producer earns far above its cost of capital; Micron's FY26 operating cash flow
   was $89.7B (E-0024). *Inference* - that cash is the funding for new fabs at all three majors plus CXMT; supply
   lags by the 2-3 years a fab takes, so the response to 2026 pricing lands in 2027-2029.
3. *Fact* - In all four earlier peaks visible in Micron's XBRL history (FY10, FY14, FY18, FY22), gross profit fell
   more than 50% within two fiscal years (E-0025: 2.71->0.97, 5.44->2.50, 17.89->6.55, 13.90->-1.42).
4. *Fact* - Strategic customer agreements are take-or-pay with price bands; remaining performance obligations are
   ~$134B at minimum prices, about one quarter due in the next 12 months (E-0025). *Own arithmetic* - that is
   ~$33.5B, or ~14% of the guided revenue run-rate ($61.5B x 4, E-0024). The company says floor pricing still gives
   margins above any past cycle peak; *inference* - FY18, the best earlier year, had a 59% gross margin (E-0025); assuming the best quarter was ~61%, with cost at ~13% of
   today's price a 61% margin is reached at ~34% of today's price. So prices could fall by roughly two thirds
   before the floors bind. The contracts make a 2023-style loss unlikely; they do not hold today's price.
5. *Fact (secondary)* - TrendForce already expects contract-price gains to narrow through 2027 and declines from
   1Q28, earlier if server demand slows; some Chinese cloud buyers cut 2027 orders (E-0027).

**What the market already assumes.** Not naive: at $727 (E-0029) the stock is 40% below its June high and trades
at 4.8x annualised guided earnings. *Own arithmetic* (run-rate revenue, bits +20%, cost per bit flat, opex $9.5B,
15% tax): a permanent price fall of ~50% gives EPS ~$78 (9x), ~60% gives ~$56 (13x), ~65% gives ~$45 (16x). The
price therefore already discounts roughly a 60% fall in memory prices. That is about where the contract floors
sit - so the stock is priced near "floor" economics, not for a 2023-style collapse and not for a plateau.

**Where I differ from the prevailing narrative.** The bull narrative says contracts changed the business model;
the bear narrative says the peak is in, sell. My view: both are half right and the price sits between them, so
there is no margin of safety in either direction today. The asymmetry appears if (a) the price falls toward
levels that only make sense below the contract floors (roughly under $450), or (b) evidence shows supply additions
slipping while agreements are extended at higher floors.

**Who gains / loses (to research, not yet views).** Memory buyers with fixed-price products (PC, phone and server
OEMs) gain when prices fall; equipment suppliers gain while the capex response is under way; NAND-heavy names
turn first.

**What would change my mind.**
- Remaining performance obligations rising faster than they are consumed, with disclosed floors moving up
  (would mean customers keep paying for certainty: the plateau case).
- Supply slipping: fab start-ups delayed, or bit supply growth for 2027-28 revised below demand growth again.
- Conversely, a quarter with falling contract prices before 4Q27 would mean the cycle is turning faster.

**Predictions testing this belief.** P-0006 to P-0011 (registered 2026-12-06, before Micron's fiscal Q1 report).

**Log.**
- 2026-12-06 created. Evidence E-0024..E-0029. Not yet challenged by the skeptic.
- 2026-12-07 Skeptic review R-0002 of the Micron thesis tested this belief's valuation consequences. The belief
  itself stands (confidence stays 0.70) but two of my uses of it were wrong: I gave a 25% chance to a plateau that
  the belief's own base rate scores 0 of 4, and my first model let cash flow at the trough run above what the
  capex plans allow. Corrected model (research/models/MU_v2.json): price ($678, E-0032) ~ value of a normal cycle.
  Sell-side targets (~$1,562, E-0031) price the plateau; the stock does not. So the gap W-01 points to is with
  the sell side, not with the price. New derived candidate: memory buyers (S-0010). Micron reports 2026-12-17
  (E-0030); predictions P-0006..P-0015 are in place.

---
- 2026-12-17: Micron FQ1-27 (E-0066): revenue $63.6B (+17% q/q), guide $68.0B (+6.9%), gross margin flat at
  ~87% for three quarters. P-0006 and P-0008 true, P-0007 inside its interval. Reading: volume and price are
  still rising but the rate has halved and margin has stopped expanding - consistent with a plateau forming in
  FY27, not yet with a fall. No change in confidence (0.70). The stock ($860) prices no fall at all.
- 2026-12-18: Micron 10-Q (E-0067): contracted backlog $172B (P-0009 true), but only about a quarter of it
  (~$43B) falls in the next twelve months, against a revenue run-rate above $250B a year, and it is counted at
  minimum prices. So the contracts cover roughly a sixth of next year's revenue at floor prices: they protect
  volume and a floor, not today's price level - the belief's title. Customer deposits of $26.7B are repayable
  2028-2033. Confidence unchanged (0.70). MU fell 6% to $806 the day after the report.
- 2026-12-29: TrendForce (E-0095, search summary, page not read) forecasts 1Q27 contract prices of DRAM +3-8% and
  NAND -3-8%, a deeper NAND fall than its November note (0-5%). NAND was 26% of Micron's last-quarter revenue. This is the order
  the belief expects (NAND turns first), but it is a forecast, and DRAM is still rising. Confidence unchanged (0.70).

## W-02 AI data-centre spending has outrun the cash flow of the companies paying for it; growth slows sharply in 2027
Created 2026-12-15 · confidence that the core claim holds: **0.60**

**Claim.** Combined capital spending of the five largest buyers (Microsoft, Alphabet, Amazon, Meta, Oracle) more
than doubled in a year and now exceeds their combined operating cash flow. Spending keeps rising in dollars, but
year-on-year growth falls from ~113% (quarter to September 2026) to **under 30% by the quarter to September
2027**. The brake is funding, not demand: each further dollar now has to come from debt, new shares, leases or
customers' prepayments, and those providers ask for a return.

**What I counted (fact; E-0058 to E-0062, SEC XBRL, USD billion, five companies combined; Oracle's quarters end
two months later).**

| Quarter to | Sep-25 | Dec-25 | Mar-26 | Jun-26 | Sep-26 |
|---|---|---|---|---|---|
| Capex | 109.3 | 137.3 | 146.3 | 193.5 | 232.8 |
| Operating cash flow | 161.1 | 186.1 | 165.3 | 194.9 | 181.9 |
| Capex / operating cash flow | 0.68 | 0.74 | 0.89 | 0.99 | **1.28** |

Capex +113% in a year; operating cash flow +13%. In the latest quarter Amazon (77.3 vs 42.4), Alphabet (51.4 vs
42.3), Meta (33.9 vs 32.8) and Oracle (30.8 vs 6.4) each spent more than they generated; only Microsoft did not
(39.4 vs 58.0). Oracle sold 227M new shares in two quarters and reports ~$110B of spending covered by customer
prepayments, customer-supplied hardware and vendor financing (E-0055). Finance leases are not in these capex
figures, so true commitments are larger.

**Causal chain.**
1. (fact) The group has moved from spending 68% of operating cash flow to 128% in four quarters.
2. (inference) Buybacks and dividends compete for the same cash; the gap is being filled by debt, equity and
   vendor or customer financing. That is sustainable for a while - these are the strongest balance sheets in the
   world - but each quarter at +20% sequential growth adds ~$45B to the gap.
3. (assumption) Boards and lenders tolerate capex above cash flow for a year or two, not indefinitely, unless
   AI revenue is visibly catching up. Oracle's backlog ($638B) shows demand is contracted; it does not show that
   the end customers can pay.
4. (inference) Growth therefore slows by flattening, not by cuts: a level of ~$250-300B a quarter held through
   2027 is still more than twice 2025. For suppliers priced on continued doubling, flat is a disappointment.
5. (unknown) How much of 2027 spending is already committed in purchase obligations; what each company has
   guided for 2027 (I have not read the calls); how fast AI revenue is growing against depreciation.

**What the price assumes.** Not measured yet. SMH fell from $427 to $410 in two sessions with Oracle up 10%,
which fits no simple story. Before this belief is used for any position I need the 2027 capex guidance of each
company and the revenue growth embedded in two or three supplier share prices.

**Link to W-01.** A funding-driven flattening of demand growth during 2027 would arrive as memory supply
additions come on line (Micron's Idaho fab, mid-2027) - the combination W-01 needs for prices to fall.

**What would change my mind.** Combined operating cash flow growing faster than 30% a year for two quarters
(AI revenue arriving); or the group holding capex above 1.3x cash flow through mid-2027 with credit spreads and
share prices unaffected - then funding is not a constraint and the claim is wrong.

**Predictions.** P-0022, P-0023 (tagged W-02).

**Log**
- 2026-12-15: created. Evidence is cash-flow statements only; no call transcripts read (sites blocked).
- 2026-12-16: read the buyers' releases, which I should have done before registering predictions. (1) Amazon
  expects ~$220B of capex for 2026; with $172B (net) spent in nine months that implies ~$45-50B in the fourth
  quarter, down from $77B (E-0063). With a seasonally strong December quarter for cash flow, the combined ratio
  could fall back to about 1.0: my 75% on P-0022 was too high; today I would say about 50%. The prediction stays
  as registered. (2) Meta's 2026 outlook ($135-145B including leases, E-0064) implies a higher fourth quarter.
  (3) Jabil expects AI-related revenue +92% in the year to August 2027 (E-0065) - a supplier's order book says
  spending is still nearly doubling into mid-2027, which is evidence against P-0023. Net: the fact (capex above
  cash flow) stands; the timing of the slowdown is less supported than I wrote. **Confidence lowered 0.60 -> 0.50.**
  Micron rose 8% to $802 and SMH 5.5% today; the market is leaning the other way from this belief.
- 2026-12-17: Micron's customer contract liabilities (noncurrent) doubled to $26.6B in one quarter (E-0066):
  buyers are prepaying suppliers to secure supply, which adds to the buyers' funding gap. Supports the fact,
  says nothing on timing. Confidence unchanged at 0.50.
- 2026-12-26: read the five buyers' 10-Qs for commitments (E-0082 to E-0086), which answers part of step 5. Leases signed but
  not yet started: Microsoft $364.6B, Meta $355.7B, Amazon $164.9B, Alphabet $130.5B = **$1,016B, against $282B a year
  earlier (3.6x)**; Oracle adds $263B. Meta has $121B of non-cancelable commitments due in 2027 alone; Amazon has $64B of
  equipment already ordered for 2027. Two consequences. (1) 2027 spending is far more locked in than I assumed, so a
  sharp slowdown within 2027 is less likely. (2) The buyers are moving spending from capex to leases, so my measure
  (capex over cash flow) understates the build-out: P-0023 could come true while total spending still accelerates.
  That would not be support for the belief. Against that, the funding strain itself is larger than I had counted.
  **Confidence in the timing claim lowered 0.50 -> 0.35**; the risk moves to 2028 and later, when leases start and rent
  falls due whether or not revenue has arrived. Alphabet's $802B is stated at maximum prices and is not comparable.
- 2026-12-30: NVIDIA (E-0096, E-0097) is on the other side of this spending. (1) Its data center revenue equalled 47% of the five
  buyers' capex a year ago and 46% in the latest quarter. At that ratio its reported ~75% growth guide for fiscal 2028
  (E-0098, search summary) needs about $1.54T from the five, against $931B annualised now. (2) It backs the guide with $390B of
  supply commitments, $203B of them for fiscal 2028. A supplier contracting at that scale is evidence against a slowdown in
  2027. **Timing confidence 0.35 -> 0.30.** (3) It also finances demand: $58B of equity stakes bought in nine months and up to
  $105B of guarantees for an OpenAI site. That is the funding strain this belief describes, moved to the supplier.
  Missing: spending by buyers outside the five. Predictions P-0036, P-0037.
- 2026-12-31: counted the other buyers from filings (`research/models/ai_buyers.py`). SpaceX's AI segment, CoreWeave, Nebius and six
  smaller ones spent ~$40B in the September quarter against ~$9B a year earlier: 15% of the total, growing far faster than the
  five. The belief's five-company measure misses this. Two things pull in opposite directions. **Against the belief:** demand is
  arriving as revenue - Anthropic (E-0099) went from $1.4B to $17.0B a quarter in a year, which weakens step 3 - and Nebius plans
  $40-45B in 2027 against $27B. **For it:** Anthropic's compute commitments average ~$106B a year to 2030 against $68B of
  annualised revenue, so the build-out still depends on growth continuing; and outside estimates for the five
  in 2027 run from $1.0T to $1.3T (E-0103, unverified), an average quarter of $250-325B against $232.8B in September 2026, so my
  30% line falls inside that range. Timing confidence unchanged at 0.30.
- 2027-01-02 (monthly check): five predictions open, none resolved, so there is no score yet. Confidence unchanged at 0.30. First tests: P-0036
  in late February, P-0022 by March 31.

## Open questions (no view yet - research agenda, most valuable first)
1. How long does AI data-center capex keep growing, and what is the next binding constraint after memory
   (power, packaging, networking)? Drives W-01's demand side and a dozen other industries.
2. Who captures the savings when memory prices fall - OEMs' margins or end prices?
3. US healthcare policy direction (exchange subsidies, Medicare Advantage rates): who is structurally hurt.
4. Fertiliser: does phosphate margin recover when sulfur normalises (see T-0001; the skeptic rejected my first try).
5. Medical devices: is BSX's share loss one-off or structural (S-0003).
- 2026-12-15: question 1 now has a first answer in belief W-02 (funding side). Still open inside it: the next physical constraint after memory, and each buyer's 2027 guidance.
6. (added 2026-12-29) How long do refining margins stay above normal? The 3:2:1 crack averaged $18 in 2017-19, $26.5 in
   2023-25 and $49 in 2026; refiner shares need $31-40 for good (E-0093, E-0094). First forecast: P-0035, $31 for 2027.
   Not yet a belief: I have not studied which lost capacity comes back.
- 2027-01-01: question 5 has an answer: the share loss is structural, mainly to Medtronic (E-0104, E-0106), while the market grows.
  At $45.90 that was about priced (G-0010). Retired as a question.
- 2027-01-02: chosen for January: question 3 (hospitals first: exchange-plan losses against the outpatient payment change)
  and question 1's remaining part (what limits AI data centers after memory).
