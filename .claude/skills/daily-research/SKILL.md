---
name: daily-research
description: The scheduled daily research cycle of the Agentic Equity Fund - recover state, settle the paper portfolio, resolve due predictions, monitor theses, scan for new opportunities, optionally run one deep dive with skeptic review, decide, journal, commit. Use when a scheduled run fires or the owner says "run the daily cycle".
---

# Daily research cycle

Work through the steps in order. Budget: see `fund run start` output. Skipping a step is fine when nothing is
due; inventing work is not. All commands are `python -m fund ...` from the repo root.

## 0. Recover state
1. `git pull --no-edit` (if the branch has a remote), then `fund verify` and `fund doctor`. If either fails:
   stop research, journal the failure, notify the owner, end the run as `failed`.
2. `fund run start daily` (it auto-closes a run that died), then `fund brief` and `fund due`.
3. Read the last two files in `research/journal/` for open threads.

## 1. Settle
`fund settle` - fills orders decided earlier at the following open and records NAV for each completed session.
Idempotent; also catches up after missed days.

## 2. Resolve what is due
For every `RESOLVE P-xxxx` in `fund due`: find the outcome in the source named in the prediction's
`resolution_source`, register that document (`fund add source`), then `fund resolve`. Use the criteria exactly as
written at registration; if they turned out to be ambiguous or unobservable, resolve as `--void` with a note and
record a lesson about prediction design. Never skip an unfavourable resolution.

## 3. Monitor holdings and live theses
For each thesis with `REVIEW` due, and every held position on any day with material news (earnings, 8-K,
guidance, competitor/customer/supplier event, policy change, estimate revisions):
- `fund show T-xxxx`; `fund filings <TICKER> --limit 8`; targeted web search since the last check-in. Lenses:
  `lens-thesis-check`, `lens-event-radar`, `lens-earnings-scorecard`.
- Ask: are the leading indicators confirming or refuting? Did the market's expectation move (price, estimates,
  narrative)? Is the remaining expected return still attractive against alternatives and cash? Has any
  invalidation condition triggered?
- Record `fund add checkin` (logic: intact|strengthened|weakened|broken; next_review <= 45 days). Update the
  existing thesis (`fund revise`, reason required) rather than writing a new story. If logic is `broken`:
  `fund status T-xxxx invalidated --failure-reason ...`, place an `exit` order, and write a lesson.
- A big price move alone is not a reason to trade; a changed thesis, exhausted upside, or a clearly better use
  of capital is.

## 4. Discover (max ~25 searches)
Look for *changes* with a 3-36 month consequence, across: supply/demand inflections and inventories, capex
plans, pricing, technology cost curves and commercialisation, policy/regulation, profit-pool shifts along a
value chain, expectation resets after earnings, overlooked second-order beneficiaries, excessive pessimism,
dated catalysts. Sources: company filings and calls, trade press, government/industry statistics, papers,
commodity data, estimate revisions. Rotate sectors across days (note which you covered in the journal) so the
scan does not collapse onto whatever is in the headlines. Lenses: `lens-themes`, `lens-supply-chain`,
`lens-alt-plays`, `lens-idea-generation`, `lens-sector-overview`.
- Start with `fund scan --days 1` (3 on Mondays): results and other 8-Ks from the largest companies; measure the
  price reaction with `fund bars` and look first at large moves against the market. Web search is for context on
  a specific company or industry, not for "what happened today" (lesson L-0007).
- First `fund recall <keywords>` - do not rediscover something already logged or already rejected, and apply
  stored lessons.
- Register each observation worth keeping: sources first (`fund add source`), then `fund add signal` with
  `next_step` research|monitor|drop and why. 0-5 signals a day is normal. Log rejected ideas too (`drop`) -
  they are needed later to judge whether rejecting was right.

## 4b. Worldview: form views before the data
Read `research/worldview.md`. (a) For each belief, ask what today's evidence does to it; append to its log if it
moved. (b) Look at the next 3 weeks of dated events (earnings, data releases) touching a belief, a watch thesis or
a `research` signal: for each, do the arithmetic now and register predictions (`"view": "W-xx"`) before the event.
(c) Once a week at most, take the top "Open question" and do enough primary work to either write a belief or
record why no view is possible yet. Re-register the file with `fund note worldview worldview research/worldview.md`.

## 5. Triage, then deep dive (at most one per day, often none)
Choosing what to research is itself a recorded, scored decision. Whenever a deep dive is being considered, record
`fund add triage` (template `docs/templates/triage.json`) covering every open `research` signal and reopened
`watch` thesis: score each 1-5 on gap_size, edge, verifiability, time_to_evidence and downside, with a one-line
reason per score (weights and the minimum total are in `fund/registry.py` / `fund/config.py`). Score from evidence
in hand; if a score would be a guess, do the cheap check first (`fund snapshot`, one filing, one search).
When an own model exists, state the **expected yearly return** at today's price in the `gap_size` reason
(`fund model FILE --price P`, or solve for it in the model script) next to the 3-month Treasury yield (`fund bars ^IRX`),
with the same number under a more pessimistic weighting. "Below my value at a 10% hurdle" is not "worse than cash".
Before scoring `gap_size` above 2, run the flat-earnings check in Python and put the result in the reason: the
value of the latest (or guided) earnings held flat forever at a 10% required return, per share, against the
price - and the earnings or margin the price needs. A low multiple or a fallen price alone never scores above 2
(lesson from G-0004 / T-0003). Every number written into a ledger record is computed in Python in the same step
that writes the record.
`edge` scores what our own work can establish before the data is published - never score it low, or defer a
candidate, because "the print will tell us".
The registry only accepts the top-scoring candidate, and only if it reaches the minimum; otherwise select `null`
("nothing clears the bar") and do no deep dive. Then run the `deep-dive` skill on the selected candidate; the
thesis record must cite the triage id. Re-triage when new evidence changes a score - do not edit old triages.
Also before scoring `gap_size` above 2: (a) `fund bars` around the last earnings date - state the one-day price
move after the release; (b) read that release (and any guidance in it or in call summaries) and state the
company's own outlook in the reason. A candidate whose bad news was repriced at the last report is not a gap.

## 6. Decide
For each thesis touched today, record the decision: trades via `fund order buy|add|reduce|exit`, everything else
via `fund add decision` (watch|research|hold|no_action) with the rationale. Buy only `active` theses, sized by
conviction and downside (start small: 5-10%; 15% is the cap), and only if expected return clearly beats holding
cash and the weakest current holding. "No action" is a legitimate, recordable outcome.

## 7. Close the run
1. Write `research/journal/<YYYY-MM-DD>.md` (ET date): what was checked, what changed, signals, decisions with
   reasons, data gaps/failures, open threads for tomorrow, sectors scanned. Register it:
   `fund note daily <date> research/journal/<date>.md --summary "..."`.
2. `fund run end --status ok|partial|failed --usage '{"web_searches":N,"subagents":N,"deep_dives":N,"minutes":N}' --summary "..."`.
3. `fund render`, `fund verify`, then `git add -A && git commit -m "run: daily <date> - <summary>" && git push`.
4. Notify the owner only for: a failed/partial run, a ledger or data integrity problem, a new buy/exit order, or
   a thesis invalidation.
