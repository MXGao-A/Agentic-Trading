---
name: deep-dive
description: Full fundamental research on one candidate opportunity, ending in a registered, versioned thesis with scenarios, falsifiable predictions and an independent skeptic review. Use from the daily cycle or when the owner asks to research a specific company or theme.
---

# Deep dive

Output: a research note in `research/companies/<TICKER>.md` (and `research/industries/<slug>.md` when the
industry work is reusable), registered sources, one thesis record, >= 2 predictions, one skeptic review, and a
decision. Prefer primary documents. Budget ~15 searches plus filings.

1. **Recall**: `fund recall <ticker> <industry keywords>` - prior theses, rejections, lessons.
2. **Industry**: size and growth, supply/demand balance and capacity pipeline, pricing, value-chain structure and
   where profit sits, competitive set and share shifts, regulation. Lenses: `lens-sector-overview`,
   `lens-supply-chain`.
3. **Company**: `fund snapshot <TICKER>` (reported XBRL numbers, derived TTM and multiples - read its warnings),
   `fund filings`, latest 10-K/10-Q (`fund text <url> --grep "<topic>"`), last earnings release (8-K item 2.02,
   exhibit 99.1) and call commentary via web search. Business model and unit economics, moat and whether it is
   changing, earnings elasticity (operating leverage, pricing, mix), financial quality (cash conversion, SBC,
   leverage, dilution - `lens-financial-forensics`, `lens-reporting-quality`), management and capital allocation
   (`lens-management`, `lens-business-model`). Indirect beneficiaries may be better vehicles (`lens-alt-plays`).
4. **Causal chain**: what is changing -> why it matters -> how it develops -> who benefits -> effect on revenue,
   margin, cash flow. Tag every step fact / inference / assumption / unknown; facts cite `E-xxxx`.
5. **Expectation gap**: run the `expectation-gap` skill. If the market already prices the view, stop here:
   register the thesis as `rejected` (reason: already priced in) or `watch` with the price/evidence that would
   reopen it.
6. **Scenarios**: bull / base / bear with probabilities summing to 1, each with operating assumptions, a value
   per share and the method, and total return % over the horizon from the current price (`fund price`). Compute
   with Python. The bear case must be a real bad case, not "slightly less good", and must not carry a richer
   multiple than the base case.
   **Every probability needs a `prob_basis`** (scenarios and binary predictions alike). Try for a base rate first:
   define a reference class of comparable past situations (e.g. "commodity input-cost spikes that reversed
   within 12 months", "third guidance cut in a year: next-12-month relative return", "FDA approvals after a
   positive adcom"), count how often the outcome occurred - from data you can compute (`fund facts`, `fund bars`,
   EDGAR full-text search) or a cited study/source - and state the adjustment you make for this case and why.
   Record `{"type": "base_rate", "reference_class", "frequency", "adjustment", "evidence" or "computed_from"}`.
   Only if no usable reference class exists, record `{"type": "judgment", "why_no_base_rate": ...}` - and say so
   plainly in the note. Do not invent a frequency; a made-up base rate is fabrication.
7. **Tracking plan**: leading indicators (where published, how often, what confirms / refutes), dated catalysts
   (`lens-catalyst-calendar`, `lens-earnings-preview`), explicit invalidation conditions, next_review date.
8. **Register**: sources -> `fund add thesis --file` (template `docs/templates/thesis.json`; must cite the `triage` id that selected it) -> predictions
   (`docs/templates/prediction.json`): at least one industry-trend or company-earnings prediction with a hard
   deadline and a named resolution source, with honest probabilities / 80% intervals. Then
   `fund note company <TICKER> research/companies/<TICKER>.md --summary ...`.
9. **Skeptic**: launch the `skeptic` agent with only: "Review thesis T-xxxx in /path/to/repo." Do not pass your
   conclusions. (If the `skeptic` agent type is not registered in this session - agent definitions load at
   session start - launch a `general-purpose` agent and tell it to read `.claude/agents/skeptic.md` and act as it.) Register the new sources it found, then record its JSON with `fund add review`. If `revise`:
   fix what is fixable (`fund revise`), then request a *new* review of the new version. If `reject`:
   `fund status T-xxxx rejected --reason ...`. Do not argue the verdict away; one re-review per day at most.
10. **Decide** per the daily cycle step 6. Activation: `fund status T-xxxx active --reason ...`.


## Own forecast model (required for every thesis)
Do not value a company on someone else's estimates or on a multiple of a guessed number. Build a driver model:
`research/models/TICK.json` (format in `fund/model.py`; example `research/models/MU.json`), run with
`python3 -m fund model <file>`. Start from the latest reported quarter (facts, sourced); state your own quarterly
assumptions per revenue line (volume, price), cost, opex, capex and working capital for a bull, base and bear path
that stabilise before the end; label every assumption as yours. Use the output for the thesis scenario values, run
at least capex / discount-rate / probability sensitivities, and register numeric predictions for the next quarter
and the next fiscal year (revenue, EPS, free cash flow) so the model itself is scored. When results arrive, compare
line by line, record what the model got wrong, and change the assumptions in a new dated version of the file.
