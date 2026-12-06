---
name: monthly-review
description: Monthly investment post-mortem for the Agentic Equity Fund - scorecard, calibration, attribution, failure analysis, re-underwriting of holdings with the skeptic, and extraction of reusable lessons. Use on the first weekend of each month or when the owner asks for the monthly review.
---

# Monthly review

1. `git pull --no-edit`; `fund verify`; `fund doctor`; `fund run start monthly`; `fund settle`; `fund eval`; `fund due`.
2. **Scorecard** (from `fund eval`, no hand-computed numbers): forecasting accuracy by category
   (industry_trend, earnings, stock_relative, event) - Brier vs base-rate Brier, calibration buckets, numeric
   error and 80%-interval coverage; portfolio return vs SPY, max drawdown and relative drawdown; per-position
   excess vs SPY and vs its sector ETF; costs; turnover and decision stability; run usage. State sample sizes -
   with few resolved predictions, say that nothing can be concluded yet.
3. **Attribution**: for each position and each closed/invalidated/rejected thesis this month - was the outcome
   driven by the thesis (right for the right reason), by luck/beta, or by an error? Classify failures with the
   registry's failure reasons. Also revisit 3-5 ideas *rejected* 1-3 months ago: was the rejection right?
4. **Re-underwrite holdings**: for each held position run `expectation-gap` again at today's price and launch
   the `skeptic` on the current thesis version; record review and check-in. Reduce/exit where the gap has
   closed or the thesis weakened.
4b. **Is the framework itself working?** From `fund eval`: (a) `triage` - did higher-scored candidates produce
   theses that held up (active/realized) more often than lower-scored ones were later vindicated? Which criterion
   was most often mis-scored? Propose weight changes only with evidence from at least ~10 resolved cases.
   (b) `basis:base_rate` vs `basis:judgment` - compare Brier scores and calibration. If judgment-only forecasts
   are worse, tighten the habit of finding reference classes; if base rates are no better, say so.
5. **Lessons**: extract 1-3 reusable lessons with `fund add lesson` (what happened, the general rule, when it
   applies, tags for retrieval). Prefer lessons about process and judgement over one-off facts. Check earlier
   lessons: are they being applied? Did any prove wrong?
6. **System**: is any module not earning its complexity? Any recurring data gap worth fixing (name the cheapest
   fix, and what it would cost the owner)? Propose changes in the review; do not add paid services.
7. Write `research/reviews/monthly-<YYYY-MM>.md`; `fund note monthly <YYYY-MM> ... --summary ...`;
   `fund run end ...`; `fund render`; `fund verify`; commit `run: monthly <YYYY-MM> - ...`; push; notify the
   owner with the headline numbers.


## Worldview check
For each belief in `research/worldview.md`: read its `view:W-xx` line in `fund eval`, state whether resolved
predictions support it, revise its confidence in the log, and retire beliefs that forecast worse than chance
(record a lesson). Pick next month's two "Open questions" to turn into beliefs.
