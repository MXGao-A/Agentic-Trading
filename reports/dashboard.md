# Agentic Equity Fund - dashboard

Generated 2026-12-06T01:46-05:00 ET from `data/ledger.jsonl` (52 events). **Paper portfolio - no real money.**

## Portfolio

NAV **$100,000.00** as of 2026-12-04 | return +0.0% | SPY +0.0% | excess +0.0% | max drawdown +0.0% | cash 100.0% | costs $0.00

No positions (100% cash).

## Theses

| ID | Ticker | Status | v | Exp. return | Horizon | Next review | Last check-in | Title |
|---|---|---|---|---|---|---|---|---|
| T-0001 | MOS | watch | 1 | +6% | 13m | 2027-01-15 | - | Mosaic: sulfur cost rolls over faster than DAP - phosphate margin recovery in 2027 |

## Latest triage (G-0001, 2026-12-06)

| Candidate | gap_size | edge | verifiability | time_to_evidence | downside | Total | Selected |
|---|---|---|---|---|---|---|---|
| S-0005 NAND turning down while DRAM stays tight; memory sold as one trade | 4 | 2 | 4 | 5 | 3 | 3.45 |  |
| S-0003 Boston Scientific: third guidance cut, '2027 trough' framing | 4 | 2 | 4 | 4 | 3 | 3.35 |  |
| S-0002 CY2027 OPPS rule shifts 340B dollars to non-340B (for-profit) hospitals | 2 | 3 | 5 | 4 | 3 | 3.2 |  |
| S-0004 Record Class 8 truck orders after EPA27 clarity | 3 | 2 | 3 | 4 | 3 | 2.85 |  |
| S-0007 FIS: -23% on guidance cut and CFO exit | 3 | 2 | 4 | 2 | 3 | 2.85 |  |
| S-0006 Supply-constrained optical names de-rated with AI beta | 3 | 2 | 3 | 5 | 2 | 2.8 |  |
| S-0008 Oil: physical supply normalising vs persistent risk premium | 3 | 1 | 2 | 3 | 3 | 2.3 |  |

Reason: Nothing reaches the 3.5 minimum. BSX (3.35) and MU (3.45) are closest; both are held back by edge=2 - we have a 'looks oversold' observation but no differentiated evidence. Dated evidence arrives soon (Micron fiscal Q1 print; January competitor EP prints) and should be used to re-score rather than starting a deep dive on a hunch. This supersedes the informal pick in D-0002.

## Open predictions

| ID | Thesis | Category | Forecast | Resolve by | Statement |
|---|---|---|---|---|---|
| P-0001 | T-0001 | earnings | 20 [-70, 70] USD millions | 2027-03-15 | Mosaic Q4 2026 Phosphate segment adjusted EBITDA as reported in the Q4 2026 earnings release |
| P-0002 | T-0001 | earnings | p=0.55 | 2027-05-31 | Mosaic Q1 2027 Phosphate segment adjusted EBITDA exceeds $128 million (the Q2 2026 level) |
| P-0003 | T-0001 | industry_trend | p=0.62 | 2027-03-15 | Mosaic discloses a Q1 2027 sulfur supply contract price (or Argus reports the Q1 2027 Tampa molten sulfur settlement) below $615 per long ton |
| P-0004 | T-0001 | earnings | 1870 [1250, 2700] USD millions | 2028-03-15 | Mosaic full-year 2027 consolidated adjusted EBITDA |
| P-0005 | T-0001 | stock_relative | p=0.42 | 2027-12-10 | MOS total return (dividend-adjusted close) exceeds SPY total return from the 2026-12-04 close to the 2027-12-03 close |

## Due now

- nothing

## Scorecard

### Forecasting

| Category | Registered | Resolved | Brier | Base-rate Brier | Hit rate | Numeric median abs err | 80% interval coverage |
|---|---|---|---|---|---|---|---|
| all | 5 | 0 | - | - | - | - | - |
| earnings | 3 | 0 | - | - | - | - | - |
| industry_trend | 1 | 0 | - | - | - | - | - |
| stock_relative | 1 | 0 | - | - | - | - | - |
| basis:legacy_unstated | 3 | 0 | - | - | - | - | - |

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
  "thesis_revisions": 0,
  "thesis_status_changes": 1
 },
 "theses": {
  "by_status": {
   "watch": 1
  },
  "failure_reasons": {},
  "signals": 9,
  "sources": 23,
  "lessons": 3
 },
 "triage": {
  "triages": 1,
  "candidates_scored": 7,
  "selected_avg_score": null,
  "selected_outcomes": {},
  "none_selected": 1
 },
 "runs": {
  "runs": 1,
  "by_status": {
   "ok": 1
  },
  "usage_total": {
   "api_sec": 40,
   "api_tencent": 1,
   "api_yahoo": 6,
   "deep_dives": 1,
   "minutes": 75,
   "subagents": 4,
   "web_searches": 62
  },
  "note": "Token/USD cost is not observable from inside a session; usage counts are the proxy. All data APIs in use are free (no paid subscriptions)."
 }
}
```

## Lessons

- **L-0001 Never type a number into a record from memory** (2026-12-06): Every number written into the ledger or a note must be pasted from a tool output of the same session; a wrong price parenthetical was written into source E-0008 from memory and had to be corrected by E-0017. _Applies when: registering sources, theses, notes_
- **L-0002 Search for the published sell-side version of your variant view before calling it a gap** (2026-12-06): Before claiming an expectation gap, explicitly search for broker upgrades/notes making the same argument and for how the stock traded on the relevant print. If a major broker has published the bull case and the stock has rallied off the low, treat the view as consensus. _Applies when: expectation-gap analysis, especially cyclical recovery theses_
- **L-0003 Commodity processors: model the spread with blended input cost and never give the bear case the highest multiple** (2026-12-06): For margin-recovery theses in commodity processing: (1) test whether output price is cost-supported by the input (pass-through history) before assuming decoupling; (2) use blended contract+spot input cost at current, not prior-year, volumes; (3) include AROs and off-balance-sheet financing in EV; (4) the bear scenario must not carry a richer multiple than the base. _Applies when: fertilizer, chemicals, refining, metals processing; any scenario valuation_

## Recent decisions

- 2026-12-06 D-0001 no_action T-0001 MOS: No position. Probability-weighted return +6% on author's numbers, about -6% on the skeptic's; no informational edge on Hormuz/sulfur timing. Portfolio stays 100% cash.
- 2026-12-06 D-0002 research S-0005 NAND vs DRAM (MU): Next deep-dive candidate after Micron's fiscal Q1 report; sector in a 34% drawdown with a company-specific (Nvidia) shock - possible indiscriminate selling.
