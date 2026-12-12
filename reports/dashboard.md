# Agentic Equity Fund - dashboard

Generated 2026-12-12T10:24-05:00 ET from `data/ledger.jsonl` (145 events). **Paper portfolio - no real money.**

## Portfolio

NAV **$100,000.00** as of 2026-12-11 | return +0.0% | SPY -3.1% | excess +3.1% | max drawdown +0.0% | cash 100.0% | costs $0.00

No positions (100% cash).

## Theses

| ID | Ticker | Status | v | Exp. return | Horizon | Next review | Last check-in | Title |
|---|---|---|---|---|---|---|---|---|
| T-0001 | MOS | watch | 1 | +6% | 13m | 2027-01-15 | - | Mosaic: sulfur cost rolls over faster than DAP - phosphate margin recovery in 2027 |
| T-0002 | MU | watch | 3 | -29% | 24m | 2026-12-17 | 2026-12-12 intact | Micron: after correcting my own model, the price is about fair on cash flows and has no margin of safety against a normal cycle |

## Latest triage (G-0004, 2026-12-12)

| Candidate | gap_size | edge | verifiability | time_to_evidence | downside | Total | Selected |
|---|---|---|---|---|---|---|---|
| S-0014 Adobe at 11x earnings: what revenue decline does the price assume? | 4 | 3 | 4 | 4 | 3 | 3.6 | yes |
| S-0010 Memory buyers as the long-only way to own 'memory is a cycle' (HPQ first) | 3 | 3 | 5 | 2 | 4 | 3.45 |  |
| S-0003 Boston Scientific: third guidance cut, '2027 trough' framing | 4 | 2 | 4 | 4 | 3 | 3.35 |  |
| S-0002 CY2027 OPPS rule shifts 340B dollars to non-340B (for-profit) hospitals | 2 | 3 | 5 | 4 | 3 | 3.2 |  |
| S-0015 lululemon at 7.6x earnings after revenue stalls | 3 | 2 | 4 | 4 | 3 | 3.05 |  |
| S-0004 Record Class 8 truck orders after EPA27 clarity | 3 | 2 | 3 | 4 | 3 | 2.85 |  |
| S-0007 FIS: -23% on guidance cut and CFO exit | 3 | 2 | 4 | 2 | 3 | 2.85 |  |
| S-0006 Supply-constrained optical names de-rated with AI beta | 3 | 2 | 3 | 5 | 2 | 2.8 |  |
| S-0008 Oil: physical supply normalising vs persistent risk premium | 3 | 1 | 2 | 3 | 3 | 2.3 |  |

Reason: Weekly triage. ADBE leads at 3.6: the gap between a 9.7x multiple on guided GAAP earnings and a business still guiding growth is large and testable every quarter. Deep dive (with own driver model and skeptic review) is the first task of Monday's daily run; the weekly run has no deep-dive budget.

## Open predictions

| ID | Thesis | Category | Forecast | Resolve by | Statement |
|---|---|---|---|---|---|
| P-0001 | T-0001 | earnings | 20 [-70, 70] USD millions | 2027-03-15 | Mosaic Q4 2026 Phosphate segment adjusted EBITDA as reported in the Q4 2026 earnings release |
| P-0002 | T-0001 | earnings | p=0.55 | 2027-05-31 | Mosaic Q1 2027 Phosphate segment adjusted EBITDA exceeds $128 million (the Q2 2026 level) |
| P-0003 | T-0001 | industry_trend | p=0.62 | 2027-03-15 | Mosaic discloses a Q1 2027 sulfur supply contract price (or Argus reports the Q1 2027 Tampa molten sulfur settlement) below $615 per long ton |
| P-0004 | T-0001 | earnings | 1870 [1250, 2700] USD millions | 2028-03-15 | Mosaic full-year 2027 consolidated adjusted EBITDA |
| P-0005 | T-0001 | stock_relative | p=0.42 | 2027-12-10 | MOS total return (dividend-adjusted close) exceeds SPY total return from the 2026-12-04 close to the 2027-12-03 close |
| P-0006 | T-0002 | earnings | p=0.65 | 2027-01-15 | Micron's reported fiscal Q1 2027 revenue is above $63.0B (the high end of its $61.5B +/- $1.5B guidance) |
| P-0007 | T-0002 | earnings | 64.5 [62, 68] USD billion | 2027-01-15 | Micron fiscal Q1 2027 reported revenue |
| P-0008 | T-0002 | earnings | p=0.62 | 2027-01-15 | Micron's fiscal Q2 2027 revenue guidance midpoint, given with FQ1-27 results, is less than 8% above reported FQ1-27 revenue (including any guided decline) |
| P-0009 | T-0002 | industry_trend | p=0.55 | 2027-01-31 | Micron's 10-Q for fiscal Q1 2027 discloses remaining performance obligations of $150B or more (vs ~$134B at 2026-09-03) |
| P-0010 | T-0002 | industry_trend | p=0.35 | 2027-10-31 | In at least one of fiscal quarters FQ2-27, FQ3-27 or FQ4-27, Micron reports revenue lower than the preceding quarter |
| P-0011 | T-0002 | industry_trend | p=0.50 | 2028-11-15 | Micron's fiscal 2028 gross profit (10-K) is lower than its fiscal 2027 gross profit, i.e. FY2027 is the peak year |
| P-0012 | T-0002 | earnings | 66.5 [61, 70] USD billion | 2027-04-15 | Micron fiscal Q2 2027 reported revenue (own model: research/models/MU.json, probability-weighted) |
| P-0013 | T-0002 | earnings | 264 [225, 285] USD billion | 2027-10-31 | Micron fiscal year 2027 reported revenue (own model, probability-weighted 264; bear 232, bull 280) |
| P-0014 | T-0002 | earnings | 148 [115, 165] USD billion | 2027-10-31 | Micron fiscal year 2027 adjusted free cash flow as reported in its earnings release (own model, probability-weighted 148; bear 135, bull 154) |
| P-0015 | T-0002 | earnings | 170 [138, 188] USD per share | 2027-10-31 | Micron fiscal year 2027 GAAP diluted EPS (own model, probability-weighted 170; bear 147, bull 183) |

## Due now

- nothing

## Scorecard

### Forecasting

| Category | Registered | Resolved | Brier | Base-rate Brier | Hit rate | Numeric median abs err | 80% interval coverage |
|---|---|---|---|---|---|---|---|
| all | 15 | 0 | - | - | - | - | - |
| earnings | 10 | 0 | - | - | - | - | - |
| industry_trend | 4 | 0 | - | - | - | - | - |
| stock_relative | 1 | 0 | - | - | - | - | - |
| basis:base_rate | 3 | 0 | - | - | - | - | - |
| basis:judgment | 2 | 0 | - | - | - | - | - |
| basis:legacy_unstated | 3 | 0 | - | - | - | - | - |
| view:W-01 | 10 | 0 | - | - | - | - | - |

### Selection, stability, theses, runs

```json
{
 "selection": {
  "names_traded": 0
 },
 "stability": {
  "round_trips_closed": 0,
  "short_round_trips_under_60d": 0,
  "avg_holding_days_closed": null,
  "orders_cancelled_or_expired": 0,
  "thesis_revisions": 2,
  "thesis_status_changes": 2
 },
 "theses": {
  "by_status": {
   "watch": 2
  },
  "failure_reasons": {},
  "signals": 15,
  "sources": 45,
  "lessons": 7
 },
 "triage": {
  "triages": 4,
  "candidates_scored": 30,
  "selected_avg_score": 3.62,
  "selected_outcomes": {
   "watch": 1,
   "no thesis yet": 1
  },
  "none_selected": 2
 },
 "runs": {
  "runs": 9,
  "by_status": {
   "ok": 9
  },
  "usage_total": {
   "api_sec": 92,
   "api_tencent": 1,
   "api_yahoo": 42,
   "deep_dives": 3,
   "minutes": 215,
   "subagents": 5,
   "web_searches": 76
  },
  "note": "Token/USD cost is not observable from inside a session; usage counts are the proxy. All data APIs in use are free (no paid subscriptions)."
 }
}
```

## Lessons

- **L-0001 Never type a number into a record from memory** (2026-12-06): Every number written into the ledger or a note must be pasted from a tool output of the same session; a wrong price parenthetical was written into source E-0008 from memory and had to be corrected by E-0017. _Applies when: registering sources, theses, notes_
- **L-0002 Search for the published sell-side version of your variant view before calling it a gap** (2026-12-06): Before claiming an expectation gap, explicitly search for broker upgrades/notes making the same argument and for how the stock traded on the relevant print. If a major broker has published the bull case and the stock has rallied off the low, treat the view as consensus. _Applies when: expectation-gap analysis, especially cyclical recovery theses_
- **L-0003 Commodity processors: model the spread with blended input cost and never give the bear case the highest multiple** (2026-12-06): For margin-recovery theses in commodity processing: (1) test whether output price is cost-supported by the input (pass-through history) before assuming decoupling; (2) use blended contract+spot input cost at current, not prior-year, volumes; (3) include AROs and off-balance-sheet financing in EV; (4) the bear scenario must not carry a richer multiple than the base. _Applies when: fertilizer, chemicals, refining, metals processing; any scenario valuation_
- **L-0004 Form the view before the data, not after** (2026-12-06): Deferring a candidate until its earnings report gives up the only edge a public-information investor has: doing the arithmetic early. Do the scoping work, write the view, and register predictions ahead of the event. _Applies when: A candidate or held thesis has a dated report or data release ahead and the temptation is to wait for it_
- **L-0005 A new model is a hypothesis, not a conclusion** (2026-12-06): When a freshly built model overturns the previous view, check it against the base rate it is supposed to respect (do scenarios reproduce the historical fall?), show value without the terminal value, tie depreciation and capex together, and haircut cash the company has never returned - before changing the conclusion. _Applies when: A valuation model gives a large upside, especially when most of the value is terminal value or one scenario_
- **L-0006 Search the filing for guidance before calling it unknown** (2026-12-06): Before writing 'no guidance found' or 'consensus unknown', search the 10-K liquidity section and run one consensus search; an avoidable unknown weakens the whole thesis. _Applies when: Recording an input as unknown or as an own assumption_
- **L-0007 Web search cannot explain same-day price moves; classify them with data instead** (2026-12-09): For a same-day move, do not spend searches on "why did X move today" (three attempts returned only older articles). Check EDGAR for a new filing and compare the move with peers and the sector ETF to classify it as company-specific or sector-wide; record the cause as unknown if no filing explains it. _Applies when: A watched or held stock moves sharply on the day of a run_

## Recent decisions

- 2026-12-06 D-0001 no_action T-0001 MOS: No position. Probability-weighted return +6% on author's numbers, about -6% on the skeptic's; no informational edge on Hormuz/sulfur timing. Portfolio stays 100% cash.
- 2026-12-06 D-0002 research S-0005 NAND vs DRAM (MU): Next deep-dive candidate after Micron's fiscal Q1 report; sector in a 34% drawdown with a company-specific (Nvidia) shock - possible indiscriminate selling.
- 2026-12-06 D-0003 watch T-0002: MU at $727 already discounts roughly a 60% memory price fall, about where contract floors sit (own arithmetic from E-0024/E-0025). Expected 24-month return ~+3%: no margin of safety, so no order. Six predictions (P-0006..P-0011) registered before the fiscal Q1 report to test worldview belief W-01. Supersedes the wait-for-the-print stance in D-0002.
- 2026-12-06 D-0004 watch T-0002: Skeptic verdict on v2: revise (R-0002). Accepted. The model showed something real (cash before the downturn) but my +24% rested on a 25% bull case, a too-mild base, an overstated trough cash flow and no haircut for cash that may never be returned; with the reviewer's corrections the expected return is about zero. No order. Next: fix the model and scenarios, then re-test after the fiscal Q1 report and 10-Q.
- 2026-12-07 D-0005 watch T-0002: Model corrected per R-0002: weighted value $659 ($580 with a haircut on retained cash) against a $678 price; the price roughly equals the normal-cycle path. No margin of safety, no order. Sell-side targets near $1,562 need the plateau case that my base rate scores 0 of 4. Re-test after the 2026-12-17 report.
- 2026-12-08 D-0006 research S-0010: HPQ scoped from primary filings; triage G-0003 total 3.45, below the bar, so no deep dive. Kept as a prepared idea with pre-set triggers (first quarterly fall in DRAM contract prices, or price below ~$26). No order; portfolio stays 100% cash.
