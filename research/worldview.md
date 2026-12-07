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

## Open questions (no view yet - research agenda, most valuable first)
1. How long does AI data-center capex keep growing, and what is the next binding constraint after memory
   (power, packaging, networking)? Drives W-01's demand side and a dozen other industries.
2. Who captures the savings when memory prices fall - OEMs' margins or end prices?
3. US healthcare policy direction (exchange subsidies, Medicare Advantage rates): who is structurally hurt.
4. Fertiliser: does phosphate margin recover when sulfur normalises (see T-0001; the skeptic rejected my first try).
5. Medical devices: is BSX's share loss one-off or structural (S-0003).
