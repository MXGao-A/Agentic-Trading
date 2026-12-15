# Adobe (ADBE) - deep dive, 2026-12-14

Triage G-0004 selected signal S-0014. Price $204.93 (2026-12-14, E-0054). Model: `research/models/ADBE.json`.

## Conclusion

**No gap. Watch, no position.** My probability-weighted value is about **$213** a share against a price of
**$205** (+4%). The range is wide - $316 / $246 / $111 - so this is a fairly priced bet on which path the
creative business takes, not a mispriced one. I would need either a price near $150 or evidence that the creative
line is stable before it is worth owning.

## What the company just told us (facts, E-0045)

| | FY25 | FY26 | FY27 target |
|---|---|---|---|
| Revenue | $23.77B | $26.64B (+12%) | $27.90-28.10B, includes ~$0.52B from a 53rd week |
| GAAP EPS | $16.70 | $18.27 | $21.25-21.45 on ~365M shares |
| Ending ARR growth | 11.5% | 9.5% (target was 10.2%) | ~3% |
| Creativity subscription revenue | | $11.89B (+9%; FQ4 +6%) | about flat |
| Productivity | | $7.49B (+15%) | high single digits |
| CXO | | $6.39B (+18%, includes Semrush from April) | low double digits |

Three things in these targets matter more than the headline (inference from E-0045, E-0051):

1. **Zero sequential growth.** Targets less the extra week are $27.4-27.6B. The fourth quarter was $6.87B, and
   $6.87B x 4 = $27.5B. The first-quarter target less the week ($6.78-6.83B) is *below* the fourth quarter.
   The last three quarters grew +3.4%, +2.1%, +1.5% sequentially.
2. **Creativity is already shrinking like-for-like.** Flat in a 53-week year is roughly -2% in a 52-week year,
   and about -3% against the fourth-quarter run-rate of $12.0B.
3. **EPS growth is not operating growth.** +17% EPS = extra week + 6% fewer shares + flat costs.

Reporting-quality flags: second change of segment presentation in two years (E-0046, E-0045); quarterly ARR
disclosure is ending as ARR weakens (E-0053, search summary); FQ3 ARR growth of 11.2% included acquired Semrush
ARR with no organic figure (E-0047).

## What the price assumes

Equity value ~$78B = 10.7x FY26 GAAP net income ($7.29B), 9.6x the FY27 EPS target. At a 10% required return,
that is the value of earnings that never grow and erode slowly. The share price fell only 2% (close $208.10 to
$204.02, E-0054) on targets about $1B below what analysts were reported to expect (E-0053): holders had already
assumed stagnation. Sell-side targets after the report cluster at $180-215 (E-0053, search summary only).

## My model

13-week quarters, three subscription lines plus other revenue; GAAP earnings (stock compensation of ~$2.1B a year
is a cost); buybacks and acquisitions not modelled; 10% discount rate; terminal value 10x cash flow (6x in the
bear case, lesson L-0003). Base case reproduces the company's FY27 targets; everything after is my assumption.

| Scenario | Prob. | Creativity | Productivity | CXO | Costs | FY31 revenue | FY31 net income | Value |
|---|---|---|---|---|---|---|---|---|
| Bull | 20% | flat, then +2%/yr | +6%/yr | +10%/yr | +3%/yr | $33.9B | $11.8B | $316 |
| Base | 45% | -6%/yr two years, then -4% | +2%, then flat | +6%, then +4% | flat, then -1%/yr | $27.2B | $8.8B | $246 |
| Bear | 35% | -19%/yr three years | -6%/yr | stalls | -2 to -3%/yr | $19.9B | $4.1B | $111 |

Weighted: **$213**. Sensitivities: 12% discount and 7x terminal -> ~$170; 13x terminal -> ~$265; bear probability
50% -> ~$190. Under no reasonable setting is the weighted value more than ~30% above the price, and the downside
case loses almost half.

Probabilities: bull + base = 65% rests on a counted base rate - revenue ended above the top of the initial annual
target in 4 of 4 years FY23-FY26, and above the top of the first-quarter target 4 of 4 times (E-0046, E-0048,
E-0049, E-0050, E-0051) - shrunk for the small sample, the missed ARR target and the new CEO/CFO. The 35% for
substitution is judgment; there is no reference class I can count.

## What I do not know

- **The split of the ARR slowdown** between Adobe's own pricing changes (free tiers, usage pricing) and customers
  leaving. This decides between base and bear. The call transcript could not be opened from this environment
  (three sites, all blocked); search summaries say management cited "individual customer acquisition and size of
  enterprise expansions" (E-0053).
- Organic growth without Semrush; individual vs enterprise mix inside Creativity; FY27 buyback size;
  post-report consensus.

## What would change the view

- **Toward buying:** two quarters of Creativity at or above $3.0B (13-week basis) with costs flat, or a price
  near $150 where the base case offers ~60%.
- **Toward closing the file:** Creativity down more than 2% sequentially for two quarters, or revenue below the
  bottom of a quarterly target - the first miss in at least four years.

Next review 2027-01-22 (FY26 Form 10-K); first real test FQ1-27 results in mid-March 2027.

---

# Version 2 - 2026-12-15, after skeptic review R-0003 (verdict: revise)

Everything above is version 1 and is left as written. **Its valuation was wrong.** The conclusion (no position)
stands; the numbers behind it change.

## What was wrong

1. **My model engine counted cash twice.** It valued each quarter's cash flow as paid out *and* left it on the
   balance sheet earning interest, which raised later earnings and the terminal value. A company earning a flat
   $7.75B is worth $204 a share at 10%; version 1 said $246. Fixed in `fund/model.py`, with a regression test.
   The same bug inflated the Micron model (see journal 2026-12-14).
2. **Terminal value was taken on cash flow above net income**, although my own note said otherwise.
3. **Cost of revenue was wrong and its trend ignored.** FQ4-26 cost of revenue was $813M (gross margin 88.2%,
   a year earlier 89.5%); cost of subscription revenue rose 30% against ~12% revenue growth (E-0045).
4. **Organic growth is weaker than I wrote.** FY26 targets excluded Semrush (E-0046); Semrush had $443.6M of
   2025 revenue (E-0056). Without it ARR grew roughly 7.7% against a 10.2% target (inference).
5. **"The price barely moved" was a window chosen after the move.** ADBE fell from $234.79 on 11-27 to $208.10
   before the report and opened at $197.71 after it: -12.7% to 12-14 against -1.6% for the software ETF (E-0054).
6. Smaller: share count falls 8.5%, not 6%; all three lines are guided to a near-stall, not only Creativity;
   the 4-of-4 guidance record applies to FY27 only, not to five-year scenario probabilities.

## Corrected valuation (`research/models/ADBE_v2.json`)

| Scenario | Prob. | FY31 revenue | FY31 net income | Terminal multiple | Value | vs $205 |
|---|---|---|---|---|---|---|
| Bull - transition works | 15% | $33.9B | $10.3B | 10x | $271 | +32% |
| Base - slow erosion, costs flat | 40% | $27.2B | $7.0B | 10x | $195 | -5% |
| Erosion - Creativity -10%/yr | 20% | $23.3B | $4.8B | 8x | $130 | -36% |
| Substitution - Creativity -19%/yr | 25% | $19.9B | $2.9B | 6x | $86 | -58% |

Weighted: **$166**, 19% below the price. Range of the weighted value under other discount rates and multiples:
$131-193. (The registry takes three scenarios, so the thesis record combines the last two rows: 45%, ~$105.)

## Conclusion, version 2

The price is my base case with nothing taken off for a 45% chance of something worse. Sell-side targets
($180-215) sit around the price. **I have no view that differs from the market's in a useful direction**; the
fund is long only, and "somewhat expensive" by a margin inside my own error is not actionable. Thesis stays on
watch purely for its six dated predictions (P-0016 to P-0021), which test whether my read of the targets is right.

A purchase would need evidence, not just a lower price: Creativity at or above $3.22B in the 14-week first
quarter with cost of subscription revenue no longer rising as a share of revenue. On price alone, the weighted
value would have to be ~30% above the price: roughly $125.

New management fact: the CEO's $20M special award pays only at share prices of $385-730 in FY29-FY31 (E-0057).
