"""Forward-looking evaluation. Everything is computed from the ledger alone."""
import datetime as dt
import statistics
from collections import Counter, defaultdict

from . import config

BUCKETS = [(0.0, 0.2), (0.2, 0.4), (0.4, 0.6), (0.6, 0.8), (0.8, 1.0001)]


def prediction_stats(preds: list[dict]) -> dict:
    done = [p for p in preds if p["resolution"] and not p["resolution"].get("void")]
    binary = [p for p in done if p["kind"] == "binary"]
    numeric = [p for p in done if p["kind"] == "numeric"]
    out = {"registered": len(preds), "resolved": len(done),
           "void": sum(1 for p in preds if p["resolution"] and p["resolution"].get("void")),
           "open": sum(1 for p in preds if not p["resolution"])}
    if binary:
        pairs = [(p["prob"], 1.0 if p["resolution"]["outcome"] else 0.0) for p in binary]
        out["binary_n"] = len(pairs)
        out["brier"] = round(sum((p - o) ** 2 for p, o in pairs) / len(pairs), 4)
        out["hit_rate"] = round(sum(1 for p, o in pairs if (p >= 0.5) == (o == 1.0)) / len(pairs), 3)
        base = sum(o for _, o in pairs) / len(pairs)
        out["brier_of_base_rate"] = round(base * (1 - base), 4)  # what "always say the base rate" scores
        cal = []
        for lo, hi in BUCKETS:
            b = [(p, o) for p, o in pairs if lo <= p < hi]
            if b:
                cal.append({"bucket": f"{lo:.1f}-{min(hi, 1):.1f}", "n": len(b),
                            "mean_forecast": round(sum(p for p, _ in b) / len(b), 3),
                            "realised_freq": round(sum(o for _, o in b) / len(b), 3)})
        out["calibration"] = cal
    if numeric:
        errs = [(p["resolution"]["actual"] - p["estimate"]) / abs(p["resolution"]["actual"])
                for p in numeric if p["resolution"]["actual"]]
        out["numeric_n"] = len(numeric)
        if errs:
            out["median_abs_pct_error"] = round(statistics.median(abs(e) for e in errs), 4)
            out["mean_signed_pct_error"] = round(sum(errs) / len(errs), 4)  # >0: we under-forecast
        out["interval80_coverage"] = round(
            sum(1 for p in numeric if p["low"] <= p["resolution"]["actual"] <= p["high"]) / len(numeric), 3)
    return out


def predictions_by_category(st) -> dict:
    groups = defaultdict(list)
    for p in st.predictions.values():
        groups[p["category"]].append(p)
    out = {"all": prediction_stats(list(st.predictions.values()))}
    out.update({c: prediction_stats(ps) for c, ps in sorted(groups.items())})
    # does anchoring on a base rate forecast better than plain judgment?
    basis = defaultdict(list)
    for p in st.predictions.values():
        if p["kind"] == "binary":
            basis["basis:" + (p.get("prob_basis") or {}).get("type", "legacy_unstated")].append(p)
    out.update({k: prediction_stats(ps) for k, ps in sorted(basis.items())})
    # how well does each worldview belief (research/worldview.md) forecast?
    views = defaultdict(list)
    for p in st.predictions.values():
        if p.get("view"):
            views["view:" + p["view"]].append(p)
    out.update({k: prediction_stats(ps) for k, ps in sorted(views.items())})
    return out


def triage_stats(st) -> dict:
    """Were the ideas we scored highest the ones that held up? (Filled in as theses resolve.)"""
    rows = []
    for g in st.triages.values():
        for c in g["candidates"]:
            ths = [t for t in st.theses.values() if t.get("triage") == g["id"]] if c["ref"] == g["selected"] else []
            rows.append({"triage": g["id"], "date": g["date"], "ref": c["ref"], "total": c["total"],
                         "selected": c["ref"] == g["selected"],
                         "thesis_status": ths[0]["status"] if ths else None})
    sel = [r for r in rows if r["selected"]]
    return {"triages": len(st.triages), "candidates_scored": len(rows),
            "selected_avg_score": round(sum(r["total"] for r in sel) / len(sel), 2) if sel else None,
            "selected_outcomes": dict(Counter(r["thesis_status"] or "no thesis yet" for r in sel)),
            "none_selected": sum(1 for g in st.triages.values() if g["selected"] is None)}


def passed_ideas(st, bars, today) -> dict:
    """What happened to every idea we scored but did not buy, against SPY (total return, close to close).

    One row per ticker (the signal's first), from the first triage date. The fund earns nothing by saying
    no, so this is the only evidence on whether the bar is too high. A failed price lookup is listed, not guessed."""
    first = {}
    active = {t["ticker"] for t in st.theses.values() if t["status"] in ("active", "realized", "invalidated")}
    for g in st.triages.values():
        for c in g["candidates"]:
            src = st.signals.get(c["ref"]) or st.theses.get(c["ref"]) or {}
            tick = (src.get("tickers") or [src.get("ticker")])[0]
            if tick and tick not in active:
                first.setdefault(tick, {"ticker": tick, "ref": c["ref"], "date": g["date"], "total": c["total"]})
    rows, failed = [], []
    for r in first.values():
        try:
            start = (dt.date.fromisoformat(r["date"]) - dt.timedelta(days=7)).isoformat()
            a, b = bars(r["ticker"], start, today), bars(config.MARKET_BENCH, start, today)
            d0 = max(d for d in a if d <= r["date"] and d in b)
            d1 = max(d for d in a if d in b)
            ret, spy = (x[d1]["adj_close"] / x[d0]["adj_close"] - 1 for x in (a, b))
            rows.append(dict(r, from_close=d0, to_close=d1, ret=round(ret, 4), spy=round(spy, 4), excess=round(ret - spy, 4)))
        except (RuntimeError, OSError, ValueError):  # price source failed for this symbol; code errors must surface
            failed.append(r["ticker"])
    ex = [r["excess"] for r in rows]
    return {"n": len(rows), "mean_excess": round(statistics.mean(ex), 4) if ex else None,
            "median_excess": round(statistics.median(ex), 4) if ex else None,
            "beat_spy": sum(e > 0 for e in ex), "no_price": failed, "rows": sorted(rows, key=lambda r: -r["excess"])}


def _max_drawdown(values):
    peak, mdd = values[0], 0.0
    for v in values:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1)
    return mdd


def portfolio_stats(book) -> dict:
    navs = book.navs
    if not navs:
        return {}
    v = [n["nav"] for n in navs]
    b = [n["px"].get(config.MARKET_BENCH) for n in navs]
    out = {"start": navs[0]["date"], "end": navs[-1]["date"], "days": len(navs), "nav": v[-1],
           "return": round(v[-1] / v[0] - 1, 4), "max_drawdown": round(_max_drawdown(v), 4),
           "cash_weight_now": round(navs[-1]["cash"] / v[-1], 4),
           "avg_cash_weight": round(sum(n["cash"] / n["nav"] for n in navs) / len(navs), 4),
           "positions": len(navs[-1]["positions"])}
    if all(b):
        out["benchmark_return"] = round(b[-1] / b[0] - 1, 4)
        out["excess_return"] = round(out["return"] - out["benchmark_return"], 4)
        rel = [x / y for x, y in zip(v, b)]
        out["max_relative_drawdown"] = round(_max_drawdown(rel), 4)
    fills = book.fills
    out["trades"] = len(fills)
    out["fees"] = round(sum(f["fees"] for f in fills), 2)
    out["slippage_cost"] = round(sum(f.get("slippage_cost", 0) for f in fills), 2)
    out["cost_pct_of_initial"] = round((out["fees"] + out["slippage_cost"]) / v[0], 5)
    out["turnover"] = round(sum(f["gross"] for f in fills if f["side"] == "sell") / (sum(v) / len(v)), 4)
    return out


def position_stats(book) -> list[dict]:
    """Per ticker: money-weighted return vs market and sector benchmark since first buy (approximation)."""
    last = book.last_nav
    by = defaultdict(list)
    for f in book.fills:
        by[f["ticker"]].append(f)
    rows = []
    for t, fs in by.items():
        cost = -sum(f["cash_delta"] for f in fs if f["side"] == "buy")
        proceeds = sum(f["cash_delta"] for f in fs if f["side"] == "sell")
        is_open = t in book.positions
        value = last["positions"][t]["value"] if is_open and last and t in last["positions"] else 0.0
        first, lastf = fs[0], fs[-1]
        row = {"ticker": t, "thesis": first["thesis"], "opened": first["date"], "open": is_open,
               "closed": None if is_open else lastf["date"], "return": round((value + proceeds) / cost - 1, 4)}
        end_date = last["date"] if is_open and last else lastf["date"]
        row["holding_days"] = (dt.date.fromisoformat(end_date) - dt.date.fromisoformat(first["date"])).days
        for key, sym in (("market", config.MARKET_BENCH), ("industry", first["bench"].get("industry_symbol"))):
            b0 = first["bench"].get(key)
            b1 = (last["px"].get(sym) if last else None) if is_open else lastf["bench"].get(key)
            if b0 and b1:
                row[f"{key}_return"] = round(b1 / b0 - 1, 4)
                row[f"excess_vs_{key}"] = round(row["return"] - row[f"{key}_return"], 4)
        rows.append(row)
    return rows


def selection_stats(rows: list[dict]) -> dict:
    ex = [r["excess_vs_market"] for r in rows if "excess_vs_market" in r]
    exi = [r["excess_vs_industry"] for r in rows if "excess_vs_industry" in r]
    out = {"names_traded": len(rows)}
    if ex:
        out.update(beat_market_rate=round(sum(1 for x in ex if x > 0) / len(ex), 3),
                   avg_excess_vs_market=round(sum(ex) / len(ex), 4))
    if exi:
        out.update(beat_industry_rate=round(sum(1 for x in exi if x > 0) / len(exi), 3),
                   avg_excess_vs_industry=round(sum(exi) / len(exi), 4))
    return out


def stability_stats(st, book) -> dict:
    rows = position_stats(book)
    closed = [r for r in rows if not r["open"]]
    return {
        "round_trips_closed": len(closed),
        "short_round_trips_under_60d": sum(1 for r in closed if r["holding_days"] < 60),
        "avg_holding_days_closed": round(sum(r["holding_days"] for r in closed) / len(closed), 1) if closed else None,
        "orders_cancelled_or_expired": sum(1 for o in book.orders.values() if o["state"] in ("cancelled", "expired")),
        "thesis_revisions": sum(t["version"] - 1 for t in st.theses.values()),
        "thesis_status_changes": sum(len(t["status_log"]) for t in st.theses.values()),
    }


def thesis_stats(st) -> dict:
    status = Counter(t["status"] for t in st.theses.values())
    failures = Counter(s.get("failure_reason") for t in st.theses.values() for s in t["status_log"]
                       if s["status"] == "invalidated")
    return {"by_status": dict(status), "failure_reasons": dict(failures),
            "signals": len(st.signals), "sources": len(st.sources), "lessons": len(st.lessons)}


def run_stats(st) -> dict:
    ends = [r for r in st.runs if r["event"] == "run_end"]
    usage = Counter()
    for r in ends:
        for k, v in (r.get("usage") or {}).items():
            if isinstance(v, (int, float)):
                usage[k] += v
    return {"runs": len(ends), "by_status": dict(Counter(r["status"] for r in ends)), "usage_total": dict(usage),
            "note": "Token/USD cost is not observable from inside a session; usage counts are the proxy. "
                    "All data APIs in use are free (no paid subscriptions)."}


def scorecard(st, book) -> dict:
    rows = position_stats(book)
    return {"predictions": predictions_by_category(st), "portfolio": portfolio_stats(book),
            "positions": rows, "selection": selection_stats(rows), "stability": stability_stats(st, book),
            "theses": thesis_stats(st), "triage": triage_stats(st), "runs": run_stats(st)}
