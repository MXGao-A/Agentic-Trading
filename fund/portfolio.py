"""Simulated (paper) portfolio: orders, next-open fills, daily NAV.

PAPER ONLY. There is no broker interface in this package and none may be added
without the owner's separate acceptance and explicit authorisation.

Rules that keep the simulation honest:
- An order fills at the first regular-session OPEN after the decision was
  recorded - never at a price that was already known when deciding.
- Long only, no leverage: buys are capped by available cash.
- Commission, regulatory fees and adverse slippage are charged on every fill.
- Positions are carried in dividend-adjusted units, so dividends and splits
  are reinvested automatically (total return). Benchmarks are measured the
  same way (adjusted SPY / sector ETF).
"""
import datetime as dt
import math

from . import config, market
from .ledger import now_et
from .registry import Invalid, TRADE_ACTIONS, State

OPEN = dt.time(9, 30)
BAR_FINAL = dt.time(16, 30)


class Book:
    """Cash, positions and orders, rebuilt by replaying the ledger."""

    def __init__(self, ledger):
        self.cash, self.positions, self.orders = 0.0, {}, {}
        self.navs, self.fills, self.init_date = [], [], None
        for e in ledger.events:
            self.apply(e)

    def apply(self, e):
        t, b = e["type"], e["body"]
        if t == "init":
            self.cash, self.init_date = b["cash"], e["date"]
        elif t == "order":
            self.orders[e["id"]] = dict(b, id=e["id"], date=e["date"], state="pending")
        elif t == "order_close":
            self.orders[b["order"]]["state"] = b["outcome"]
        elif t == "fill":
            self.orders[b["order"]]["state"] = "filled"
            self.cash += b["cash_delta"]
            p = self.positions.setdefault(b["ticker"], {"units": 0.0, "opened": e["date"], "thesis": b["thesis"]})
            p["units"] += b["units_delta"]
            if p["units"] < 1e-9:
                del self.positions[b["ticker"]]
            self.fills.append(dict(b, date=e["date"]))
        elif t == "nav":
            self.navs.append(dict(b, date=e["date"]))

    def pending(self):
        return [o for o in self.orders.values() if o["state"] == "pending"]

    @property
    def last_nav(self):
        return self.navs[-1] if self.navs else None

    def weight(self, ticker):
        n = self.last_nav
        return n["positions"].get(ticker, {}).get("weight", 0.0) if n else 0.0


def init(ledger, today):
    if ledger.of("init"):
        raise Invalid("portfolio already initialised")
    return ledger.append("init", {"cash": config.INITIAL_CASH, "currency": "USD", "mode": "paper",
                                  "max_positions": config.MAX_POSITIONS,
                                  "market_bench": config.MARKET_BENCH}, date=today)


def place_order(ledger, action, ticker, target_weight, thesis, rationale, now=None):
    """Record a trade decision. It becomes a fill at the next open (see settle)."""
    now = now or now_et()
    ticker = market.norm(ticker)
    st, book = State(ledger), Book(ledger)
    if book.init_date is None:
        raise Invalid("run `fund init` first")
    if action not in TRADE_ACTIONS:
        raise Invalid(f"action must be one of {sorted(TRADE_ACTIONS)}")
    if not rationale or len(rationale) < 40:
        raise Invalid("an order needs a written rationale (evidence, valuation, downside, opportunity cost)")
    if thesis not in st.theses:
        raise Invalid(f"unknown thesis {thesis}")
    th = st.theses[thesis]
    if market.norm(th["ticker"]) != ticker:
        raise Invalid(f"{thesis} is about {th['ticker']}, not {ticker}")
    if any(o["ticker"] == ticker for o in book.pending()):
        raise Invalid(f"{ticker} already has a pending order; cancel it first")
    held, cur = ticker in book.positions, book.weight(ticker)
    if action == "exit":
        target_weight = 0.0
    if not 0 <= target_weight <= config.MAX_INITIAL_WEIGHT:
        raise Invalid(f"target_weight must be within 0-{config.MAX_INITIAL_WEIGHT}")
    if action == "buy" and held:
        raise Invalid(f"{ticker} is already held; use add")
    if action in ("add", "reduce", "exit") and not held:
        raise Invalid(f"{ticker} is not held; use buy")
    if action == "add" and target_weight <= cur:
        raise Invalid(f"add needs a target above the current weight {cur:.3f}")
    if action == "reduce" and not 0 < target_weight < cur:
        raise Invalid(f"reduce needs a target between 0 and the current weight {cur:.3f}")
    if action in ("buy", "add"):
        if th["status"] != "active":
            raise Invalid(f"{thesis} is {th['status']}; only active theses (skeptic-reviewed) can be bought")
        opening = {o["ticker"] for o in book.pending() if o["ticker"] not in book.positions}
        if not held and len(book.positions) + len(opening) >= config.MAX_POSITIONS:
            raise Invalid(f"position limit of {config.MAX_POSITIONS} reached; exit something first")
    return ledger.append("order", {
        "action": action, "ticker": ticker, "target_weight": target_weight, "thesis": thesis,
        "rationale": rationale, "decided_at": now.isoformat(timespec="seconds")}, date=now.date().isoformat())


def cancel_order(ledger, oid, reason, today):
    book = Book(ledger)
    if oid not in book.orders or book.orders[oid]["state"] != "pending":
        raise Invalid(f"{oid} is not a pending order")
    return ledger.append("order_close", {"order": oid, "outcome": "cancelled", "reason": reason}, date=today)


def cutoff_date(now=None) -> str:
    """Last date whose daily bar is final (after the 16:00 ET close)."""
    now = now or now_et()
    d = now.date()
    if now.time() < BAR_FINAL:
        d -= dt.timedelta(days=1)
    return d.isoformat()


def _eligible(order, day) -> bool:
    """True if `day`'s open comes strictly after the decision was recorded."""
    decided = dt.datetime.fromisoformat(order["decided_at"])
    return day > decided.date().isoformat() or (day == decided.date().isoformat() and decided.time() < OPEN)


def _last(series, d, field):
    """Latest bar value on or before date d (carry-forward over halts)."""
    best = None
    for day, bar in series.items():
        if day <= d:
            best = bar[field]
        else:
            break
    return best


def settle(ledger, fetch=market.bars, now=None) -> list[dict]:
    """Fill due orders and append one NAV record per completed trading day. Idempotent."""
    book, st = Book(ledger), State(ledger)
    if book.init_date is None:
        raise Invalid("run `fund init` first")
    end = cutoff_date(now)
    last = book.last_nav["date"] if book.last_nav else None
    anchor = last or book.init_date
    lookback = (dt.date.fromisoformat(anchor) - dt.timedelta(days=15)).isoformat()
    if end < lookback:
        return []
    cal = sorted(fetch(config.CALENDAR_SYMBOL, lookback, end))
    if last:
        days = [d for d in cal if d > last]
    else:  # first run: baseline on the last completed trading day at/before inception
        days = [d for d in cal if d <= book.init_date][-1:] + [d for d in cal if d > book.init_date]
    if not days:
        return []

    def bench_of(ticker):
        ths = [t for t in st.theses.values() if market.norm(t["ticker"]) == ticker]
        return market.norm(ths[-1]["benchmark"]) if ths else None

    traded = set(book.positions) | {o["ticker"] for o in book.pending()}
    tracked = traded | {config.MARKET_BENCH} | {b for b in map(bench_of, traded) if b}
    if book.last_nav:
        tracked |= set(book.last_nav["px"])
    px = {}
    for sym in sorted(tracked):
        # Yahoo re-bases adjusted prices after each dividend, sometimes only the day after the ex-date. Rescale
        # from the FIRST level we ever recorded for the symbol: anchoring on the latest record would lose any
        # dividend the vendor had not yet applied that evening. The next record then catches up by itself.
        # (Known limit: a buy filled on the ex-date itself, before the vendor adjusts, is credited that dividend.)
        first = next((n for n in book.navs if sym in n["px"]), None)
        series = fetch(sym, min(lookback, first["date"]) if first else lookback, end)
        ref, cur = (first["px"][sym], series.get(first["date"], {}).get("adj_close")) if first else (None, None)
        if first and not cur:
            raise RuntimeError(f"{sym}: no price on {first['date']}, cannot keep the return series continuous")
        k = ref / cur if cur else 1.0
        px[sym] = {d: dict(bar, adj_open=bar["adj_open"] * k, adj_close=bar["adj_close"] * k)
                   for d, bar in series.items()}

    written = []
    for i, day in enumerate(days):
        baseline = not book.navs and i == 0 and day <= book.init_date
        prev = [d for d in cal if d < day][-1:]
        if not baseline and prev:
            nav_prev = book.cash + sum(p["units"] * _last(px[t], prev[0], "adj_close")
                                       for t, p in book.positions.items())
            due = [o for o in book.pending() if _eligible(o, day)]
            due.sort(key=lambda o: (o["action"] in ("buy", "add"), o["id"]))  # sells first
            for o in due:
                ev = _try_fill(ledger, book, o, day, cal, px, nav_prev, bench_of)
                if ev:
                    book.apply(ev)
                    written.append(ev)
        positions, total = {}, book.cash
        for t, p in book.positions.items():
            value = p["units"] * _last(px[t], day, "adj_close")
            close = _last(px[t], day, "close")
            positions[t] = {"units": p["units"], "value": round(value, 2), "close": round(close, 4),
                            "shares_equiv": round(value / close, 4)}
            total += value
        for p in positions.values():
            p["weight"] = round(p["value"] / total, 4)
        levels = {s: _last(series, day, "adj_close") for s, series in px.items()}
        ev = ledger.append("nav", {"nav": round(total, 2), "cash": round(book.cash, 2), "positions": positions,
                                   "px": {s: v for s, v in levels.items() if v is not None}}, date=day)
        book.apply(ev)
        written.append(ev)
    return written


def _try_fill(ledger, book, o, day, cal, px, nav_prev, bench_of):
    ticker, w = o["ticker"], o["target_weight"]

    def close(outcome, reason):
        return ledger.append("order_close", {"order": o["id"], "outcome": outcome, "reason": reason}, date=day)

    age = sum(1 for d in cal if o["date"] < d <= day)
    if age > config.ORDER_TTL_DAYS:
        return close("expired", f"not fillable within {config.ORDER_TTL_DAYS} trading days")
    bar = px[ticker].get(day)
    if not bar:
        return None  # halted / no print today; stays pending
    ratio = bar["open"] / bar["adj_open"]  # market price per adjusted unit price
    units = book.positions.get(ticker, {}).get("units", 0.0)
    delta = w * nav_prev - units * bar["adj_open"]  # USD to buy (+) or sell (-)
    if o["action"] in ("reduce", "exit"):
        if units <= 0:
            return close("rejected", "nothing to sell")
        price = bar["open"] * (1 - config.SLIPPAGE)
        held_shares = units / ratio
        shares = held_shares if o["action"] == "exit" else min(held_shares, math.floor(-delta / price))
        if shares <= 0:
            return close("rejected", "adjustment smaller than one share")
        gross = shares * price
        fees = max(config.MIN_COMMISSION, shares * config.COMMISSION_PER_SHARE) + gross * config.SELL_REG_FEE
        side, cash_delta, units_delta = "sell", gross - fees, -shares * ratio
    else:
        if ticker not in book.positions and len(book.positions) >= config.MAX_POSITIONS:
            return close("rejected", "position limit reached at fill time")
        price = bar["open"] * (1 + config.SLIPPAGE)
        per_share = price + config.COMMISSION_PER_SHARE
        shares = math.floor(min(delta, book.cash - config.MIN_COMMISSION) / per_share)  # no leverage
        if shares <= 0:
            return close("rejected", "insufficient cash or smaller than one share")
        gross = shares * price
        fees = max(config.MIN_COMMISSION, shares * config.COMMISSION_PER_SHARE)
        side, cash_delta, units_delta = "buy", -(gross + fees), shares * ratio
    bench = {"market": px[config.MARKET_BENCH].get(day, {}).get("adj_open")}
    ind = bench_of(ticker)
    if ind and ind in px:
        bench.update(industry=px[ind].get(day, {}).get("adj_open"), industry_symbol=ind)
    return ledger.append("fill", {
        "order": o["id"], "action": o["action"], "ticker": ticker, "side": side, "shares": round(shares, 4),
        "price": round(price, 4), "gross": round(gross, 2), "fees": round(fees, 2),
        "slippage_cost": round(shares * bar["open"] * config.SLIPPAGE, 2),
        "cash_delta": round(cash_delta, 2), "units_delta": units_delta, "adj_open": bar["adj_open"],
        "thesis": o["thesis"], "bench": bench}, date=day)
