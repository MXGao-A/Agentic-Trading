---
name: weekly-review
description: Weekly research summary for the Agentic Equity Fund - portfolio and thesis status, what was learned, pipeline hygiene, next week's research agenda. Use on the scheduled weekend run or when the owner asks for the weekly summary.
---

# Weekly review

1. `git pull --no-edit`; `fund verify`; `fund doctor`; `fund run start weekly`; `fund settle`; `fund brief`; `fund due`
   (handle anything due as in the daily cycle steps 2-3).
2. Read this week's `research/journal/*.md`.
3. Write `research/reviews/weekly-<YYYY-MM-DD>.md`:
   - Portfolio: NAV, week and since-inception return vs SPY, positions, cash, trades and why, costs.
   - Each live thesis: evidence this week for / against, logic status, change in market expectations, remaining
     expected return, next catalyst.
   - Pipeline: signals logged this week and their disposition; signals older than 3 weeks still marked
     `research` - pursue next week or drop (record the decision).
   - Sector coverage this week and the blind spots; agenda for next week (3-5 concrete research questions).
   - Process issues: data gaps, budget overruns, failed runs.
4. Check the catalyst calendar for the next two weeks for holdings and watch names (`lens-catalyst-calendar`,
   `lens-earnings-preview`) and make sure `next_review` dates precede them.
5. `fund note weekly <date> research/reviews/weekly-<date>.md --summary ...`; `fund run end ...`; `fund render`;
   `fund verify`; commit `run: weekly <date> - ...`; push. Send the owner a 3-line summary notification.
