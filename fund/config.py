"""System-wide constants. Change these only with a journal note explaining why."""
import os
from pathlib import Path

ROOT = Path(os.environ.get("FUND_HOME", Path(__file__).resolve().parent.parent))
LEDGER_PATH = ROOT / "data" / "ledger.jsonl"
REPORT_PATH = ROOT / "reports" / "dashboard.md"

# --- simulated portfolio (phase 1: paper only, no live trading interface) --
INITIAL_CASH = 100_000.0         # USD, simulated
MAX_POSITIONS = 10
MAX_INITIAL_WEIGHT = 0.15        # cap on the target weight of any order
COMMISSION_PER_SHARE = 0.005     # USD, both sides
MIN_COMMISSION = 1.0             # USD per order
SELL_REG_FEE = 0.0000278         # SEC + FINRA fees on sale proceeds (approx.)
SLIPPAGE = 0.0010                # 10 bps adverse vs the opening print (spread + impact)
ORDER_TTL_DAYS = 5               # trading days an unfilled order stays alive

# --- benchmarks ------------------------------------------------------------
MARKET_BENCH = "SPY"             # dividend-adjusted, so total return
CALENDAR_SYMBOL = "SPY"          # its bars define the trading calendar

# --- research gates --------------------------------------------------------
HORIZON_MONTHS = (3, 36)
REVIEW_MAX_GAP_DAYS = 45         # next_review may not be further out than this
TRIAGE_MIN_SCORE = 3.5           # weighted 1-5 score a candidate needs to earn a deep dive

# --- per-run budget (soft limits the agent must respect and report) --------
BUDGET = {
    "daily":   {"web_searches": 40, "deep_dives": 1, "subagents": 4, "minutes": 60},
    "weekly":  {"web_searches": 25, "deep_dives": 0, "subagents": 2, "minutes": 40},
    "monthly": {"web_searches": 25, "deep_dives": 0, "subagents": 2, "minutes": 60},
}

# SEC fair-access policy asks for a descriptive User-Agent with a contact.
# Set SEC_USER_AGENT in the environment, e.g. "Jane Doe jane@example.com".
SEC_USER_AGENT = os.environ.get("SEC_USER_AGENT", "equity-research-bot/0.1 research@example.com")
