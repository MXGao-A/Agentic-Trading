# SkyWest (SKYW) - deep dive, 2026-12-23

Thesis T-0004 (watch). Sources E-0071, E-0075, E-0076. Model `research/models/SKYW.json`. Price $81.12.

## Conclusion
**Not a buy.** My probability-weighted value is $74 against $81. The screen found it at 7x earnings with income
"rising"; the filings show underlying profit is falling about 10% this year and the price is roughly what flat
profit is worth.

## What the business is (fact, E-0076)
Flies 522 regional jets for United (216 aircraft at end-2025), Delta (137), American (92) and Alaska (42).
About 82% of flying revenue is fixed-fee "capacity purchase" (customer sets the schedule and pays the fuel);
about 18% is "prorate" and charter flying where SkyWest takes fare and fuel risk. Wages are 45% of costs.
Contracts run to 2032-2034 at the latest, with individual aircraft rolling off from 2026.

## What I found (E-0075)
| Nine months | 2026 | 2025 | Change |
|---|---|---|---|
| Block hours | 1,161,356 | 1,112,671 | +4.4% |
| Revenue | $3,233M | $3,034M | +6.6% |
| Operating income | $455.5M | $483.6M | -5.8% |
| ...excluding the depreciation change | $437.0M | $483.6M | **-9.6%** (inference) |
| Wages per block hour | $1,101 | $1,042 | +5.7% |
| Fuel price per gallon (prorate) | $4.19 | $2.98 | +41% |

- From July 2026 E175 lives went from 22 to 30 years: +$18.5M a quarter of pre-tax income that is accounting.
- Q3 capacity-purchase revenue grew 2.6% on 4.5% more block hours; growth came from prorate (+30%).
- Fuel: about $48M of the nine-month cost rise is price (inference: 39.6M gallons x $1.21).
- History (fact): operating income $0.512B (2019), $0.104B (2023, captain shortage), $0.618B (2025).

## Own model (assumptions are mine)
Enterprise basis, starting from a seasonally neutral quarter (revenue $1.065B, operating income $0.161B),
10% discount rate, net debt $1.79B, 39.0M shares.

| Scenario | Prob | Assumptions | 2027 / 2031 operating income | Value |
|---|---|---|---|---|
| Bull | 20% | hours +6%/yr then +2%; rates +3%, unit cost +2.4%; 10x | $0.75B / $1.19B | $156 |
| Base | 45% | hours +4%/yr then +1%; rates +2%, unit cost +3%; 9x | $0.67B / $0.69B | $64 |
| Bear | 35% | a smaller 2022-23: hours -12%, unit cost +8%, then recovery; 7x | trough $0.35B (2029) | $41 |

Weighted $74 (-9%). One 9x multiple for all: $77. Discount 12%: $65; 9%: $79. Check: run-rate income flat
forever = $79 a share, so the price assumes no growth and no decline.

The spread is very wide ($41-$156) because $1.8B of net debt sits under $3.2B of equity: small changes in
the gap between rates and unit cost move the value a lot. That gap is exactly what is **unknown** (escalators
and pay scales are not disclosed), so I have no basis to lean to the bull case.

## What would change my mind
- Operating income excluding the depreciation change growing again for two quarters.
- Fuel back near $3 with prorate revenue holding (~+$64M a year, ~$11 a share at 9x).
- Price below ~$55 with the base case unchanged.

## Not done
No earnings call read (transcript sites unreachable); debt amortisation schedule, buybacks (~6% of shares a
year) and aircraft residual values not modelled; competitors and airline customers' own regional plans not
read.

Predictions P-0024..P-0027: FY2026 operating income below FY2025 (80%); Q4 2026 operating income $140M
[120, 160]; Q4 wages per block hour up more than 4% (70%); FY2027 operating income $670M [560, 780].

---
# Version 2 - 2026-12-24 (after skeptic review R-0004)

**Still not a buy; value $57 (was $74) against $81.75.** Version 1 above is kept as written; its errors are listed
in the journal of 2026-12-23. Model `research/models/SKYW_v2.json`, sources E-0077..E-0079.

## Nine-month profit bridge ($M; components fact, residual inference)
| | |
|---|---|
| Operating income 2025 | 483.6 |
| Longer aircraft lives | +18.5 |
| More revenue recognised without cash (74.2 vs 53.0) | +21.3 |
| Fuel price ($2.98 -> $4.19, 39.6M gallons) | -47.9 |
| Everything else (fares, volume, wages, training, mix) | -20.0 |
| Operating income 2026 | 455.5 |

"Everything else" includes higher fares charged to recover fuel. If 60% was recovered (one unverified summary for Q2),
the rest of the business was about $49M worse. So fuel was a large part, but not the whole, of the decline.

## Is cheaper fuel an unpriced upside?
Mostly no. EIA spot fell from $4.62 to $2.81 (-39%) while the stock did not move. But SkyWest pays $0.79-0.92 above
spot, so $2.81 means ~$3.66 against the $4.30 reportedly guided: $38M, or $0.76 of EPS, if fares hold and ~$0.30 if
60% is given back - 3-7% of earnings.

## What lowers the value
Non-cash revenue: $70M guided for 2027 (unverified) is ~$1.45 of EPS with no cash behind it, and the balance
($190M) runs out. Flat forever at 10%: reported income is worth $69 a share, cash income $55.

| Scenario | Prob | 2027 cash operating income | Value |
|---|---|---|---|
| Bull | 25% | $0.59B | $104 |
| Base | 45% | $0.55B | $57 |
| Bear | 30% | $0.52B, trough ~$0.2B in 2029 | $19 |

9x for all: $58; discount 8% / 12%: $66 / $49.

**Main doubt:** the value is below book equity (~$74 a share). If the aircraft would sell for book or more, my
cash-flow value is too low. Aircraft market values are unknown.

## Correction after review R-0005 (same day)
The 10-Q (E-0080) shows $2.06B of firm aircraft commitments ($561M in 2027, ~$330M a year in 2028-30), and the new
Delta and American aircraft replace old ones one-for-one. Version 2 had too little spending and a growth step that
does not exist. `research/models/SKYW_v3.json`: weighted **~$46** (range $41-51 for discount rates of 10-8%), not $57.
At 12x for every scenario it would be $77, so the level is low-confidence; the decision (no buy) is not.
