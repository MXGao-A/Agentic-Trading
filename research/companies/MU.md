# Micron Technology (MU) - thesis T-0002
2026-12-06 · price $727.08 (2026-12-04, E-0029) · status: watch (no position) · worldview belief W-01

## View in one paragraph
Micron is priced for roughly a 60% fall in memory prices - about where its new take-or-pay contract floors sit.
That is neither the plateau the bulls describe nor a 2023-style collapse. My probability-weighted return over 24
months is about +3%, which does not beat cash, so there is no position. The stock becomes interesting below ~$450
(priced below contract-floor economics) or if evidence shows the plateau case (obligations and floors rising).

## Facts (sources in brackets)
- FY26 revenue $133.2B, gross margin 81%, net income $85.0B, EPS $74.33; FQ4 revenue $54.2B at 86.8% margin [E-0024].
- FQ1-27 guide: revenue $61.5B ± $1.5B, GAAP EPS $37.84 ± $1.00 [E-0024].
- DRAM $100.7B / NAND $31.8B of FY26 revenue; ASPs +~180% / +~200%, bits +mid-20% [E-0025].
- Contracts: RPO ~$134B at minimum prices, ~25% due in 12 months; $13B customer deposits [E-0025].
- Cash and investments $73.5B; long-term debt small; 1,131M shares [E-0025].

## Own arithmetic
| Permanent price change vs FQ1-27 run-rate | Revenue $B | Net income $B | EPS | P/E at $727 |
|---|---|---|---|---|
| 0% | 295 | 214 | 189 | 3.8 |
| -30% | 207 | 138 | 122 | 5.9 |
| -50% | 148 | 88 | 78 | 9.3 |
| -60% | 118 | 63 | 56 | 13.0 |
| -65% | 103 | 51 | 45 | 16.3 |
| -70% | 89 | 38 | 34 | 21.6 |
Assumptions: bits +20%, cost per bit flat (COGS $34B), opex $9.5B, 15% tax, 1,131M shares. Depreciation from the
capex build is not modelled and would lower these figures.

## Scenarios (24 months)
- Bull 25%: prices hold through 2027, fall <=30% after -> EPS ~$120, 9x -> ~$1,100 (+51%).
- Base 45%: normal cycle, prices -50 to -60% by FY29, floors hold -> EPS ~$60 x 12 + ~$100/share of accumulated
  cash -> ~$820 (+13%).
- Bear 30%: demand air-pocket, prices -70% or more, volume shortfalls -> ~1.5x a book value of ~$230/share -> ~$350 (-52%).
Expected return ~ +3%.

## Limits of this work
No consensus data, no transcript read, supply-side timing unverified, floor prices undisclosed. Not reviewed by
the skeptic (not needed while there is no intent to buy).

---
## Version 2 (2026-12-06, later the same day): own forecast model
Model file `research/models/MU.json`, run with `python3 -m fund model research/models/MU.json`. Start point is
FQ4-26 as reported; every later number follows from my own quarterly assumptions on bit shipments, prices by
product, cost per bit, opex, capex and receivables.

| Scenario (prob.) | DRAM price path (FQ4-26 = 1.00) | FY27 rev / EPS / FCF | FY28 | FY29 | Model value |
|---|---|---|---|---|---|
| Bull 25% - plateau | 1.31 through FY28, 1.01 by FY30 | 280 / $183 / 154 | 343 / $230 / 213 | 374 / $252 / 250 | $2,927 |
| Base 45% - normal cycle, floors hold | peak 1.25 FQ4-27, 0.41 by FQ4-29 | 276 / $179 / 152 | 255 / $163 / 168 | 161 / $90 / 90 | $994 |
| Bear 30% - fast reversion to FY25 prices | 0.83 by FQ4-27, 0.23 by FQ4-28 | 232 / $147 / 135 | 94 / $44 / 56 | 60 / $16 / 17 | $426 |
| Probability-weighted | | 264 / $170 / 148 | 229 / $144 / 146 | 184 / $108 / 108 | $1,307 |
(revenue and FCF in $B)

What version 1 missed: cash earned before the downturn. FY27-28 free cash flow per share is $324 / $283 / $169
in bull / base / bear, against a $727 price and $49 of net cash today.

Sensitivities (bull / base / bear -> weighted): capex x1.7: 2,536 / 712 / 240 -> 1,026. 12% discount and 8x
terminal multiple: 2,079 / 762 / 349 -> 967. Both: 1,793 / 555 / 210 -> 761. Both, with probabilities 10/50/40: 541.

Conclusion changed from "fair" to "probably undervalued, if the cash is not consumed by capex". 24-month price
scenarios used in the thesis are deliberately below model values: +120% / +17% / -46%, expected ~+24%.
Weak points: capex path is my assumption (no guidance found); cost per bit crude; share of volume under contract
floors unknown; the same-looking setup in 2018 still lost ~50% first (from memory - not sourced, not a fact).
