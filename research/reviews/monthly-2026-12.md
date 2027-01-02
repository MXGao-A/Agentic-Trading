# Monthly review - December 2026 (written 2027-01-02)

First monthly review. **The sample is too small to conclude anything about skill.**

## Scorecard (`fund eval`)
| Measure | Result | Sample |
|---|---|---|
| Fund return since 12-04 | 0.0% | 19 trading days, 0 trades |
| SPY | -0.3% with dividend (the tool shows -0.6% until the next settlement) | |
| Binary forecasts | 3 of 3 happened; Brier 0.157 (a coin flip scores 0.25) | 3 resolved |
| Numeric forecasts | 1 of 1 inside the 80% range, 1.4% off | 1 resolved |
| Open forecasts | 36 | |

All four resolved forecasts are about one company (Micron), one report. They are not four independent tests. The tool's
"base-rate Brier 0.0" only reflects that every outcome was "true"; ignore it until there are misses.

## Were the "no" decisions right?
The fund never bought, so this is the only evidence on the bar (`passed_ideas` in `fund eval`, new). Sixteen names, measured
from their first triage to 12-31, against SPY with dividends:

| | Names | Average vs SPY | Beat SPY |
|---|---|---|---|
| All | 16 | -1.4% | 6 |
| Triaged by 12-12 | 10 | -2.0% | 4 |
| Scored 3.3 or more | 8 | -0.9% | |
| Scored below 3.3 | 8 | -2.0% | |

Best: HCA +8.6%. Worst: Ciena -8.2%. The four full studies: Adobe -5.6%, Micron -6.1%, SkyWest -0.8%. Mosaic never went through
a triage with a signal reference, so the table misses it: $21.41 to $21.59, about +1% against SPY on price.
Passing did no harm so far. Under four weeks of prices says nothing about theses with 12-36 month horizons, and the scores
show almost no link with results yet (correlation 0.11).

## The bar: one real problem found
I have been asking "is my value above the price at a 10% hurdle?" and treating "no" as "worse than cash". Those are different
questions. Solved for the yearly return each price offers on my own weighted scenarios (12-31 prices; 3-month bills 4.3%,
10-year Treasury 5.2%):

| Name | Expected yearly return | Against bills |
|---|---|---|
| NVIDIA | **14%** (12% with bull 15 / base 55 / bear 30; 10% with bear at 40; 7% with bear at 50) | above |
| Boston Scientific | 9% | above |
| Adobe | 6% | slightly above |
| Micron (model file; excludes contract floors) | 4% | equal |
| SkyWest | 3% | below |
| Bath & Body Works | 2% | below |

- Five of the six decisions stand: the extra return does not pay for a wide range of outcomes.
- **NVIDIA was turned down too easily.** It offers about 10 points over bills on my central weights and stays above bills even
  with the bear case at 50%. I scored its gap 2 to 3 because $152 against $135 looked small. Against it: every first draft of mine
  has been lowered by review, the bear value is $60, and the 12-31 count suggests the base case may be too high. It is
  re-triaged in the next run under the new rule. This is not a decision to buy; a skeptic review comes before that.
- Discount rates have differed by name (9% to 11%), which made the values hard to compare. The yearly return fixes that.

## Error analysis
| Pattern | Cases | Status |
|---|---|---|
| First drafts too optimistic | Mosaic, Adobe, SkyWest, Boston Scientific; Micron's second version | Persisting. Self-testing caught Boston Scientific before a skeptic was needed |
| Skipped company guidance | 3 | None since L-0010 and L-0011 |
| Wrong dates or numbers typed from memory | 3 | None since L-0012 |
| Waiting for a print instead of working | HPQ, Boston Scientific (parked 4 weeks), hospitals (still parked) | **Not fixed** |
| Silent tool errors | Screen stopped at 300 of 532; lost dividend; field name | All found by comparing two routes to the same number |

## Worldview
- **W-01 memory is a cycle (0.70):** four resolved predictions went as forecast, but they test the near-term report, not the
  downturn. Unchanged.
- **W-02 AI spending outruns cash flow (timing 0.30):** nothing resolved. Cut twice in December on evidence.
- January questions: hospitals, and the limit on AI data centers after memory.

## Framework
One resolved case is far below the ~10 needed to change triage weights, so they stay. Changes made: expected yearly
return is now required in the gap score; passed ideas are tracked automatically.

## System
- The vendored `lens-*` checklists are almost never cited in notes. Candidates for removal at the next review if that continues.
- Cash earns nothing in the paper account. At 4.3% that is about $350 a month on $100,000, which understates the fund while it
  waits. Changing it alters the portfolio rules, so it is the owner's decision.
- Still missing: consensus estimates and transcripts. FRED and Finnhub have free keys that the owner would need to create;
  Finnhub's free tier may not include estimates (not verified).

## Usage in December and to date
26 runs before today, all ok; 100 web searches, 9 subagents, 6 deep dives counted by the runs. No paid data.

## Corrections (added the same day, after first registration)
- NVIDIA's 7% uses bull 10 / base 40 / bear 50. Exit multiples are held fixed in all yearly-return figures; lower multiples
  would lower them.
- The `lens-*` checklists are not "almost never" cited: no note or ledger record names one at all.
- Framework: no thesis has resolved yet. "One resolved case" was wrong.
