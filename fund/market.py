"""Price data (keyless).

Primary: Yahoo Finance chart API (daily OHLC + dividend-adjusted close).
Cross-check: Tencent quote endpoint, an independent keyless source, used by
`fund doctor` to detect a bad print. Nothing is estimated or filled in: missing
data raises or returns empty.
"""
import datetime as dt
import json
import time
import urllib.parse
import urllib.request

UA = {"User-Agent": "Mozilla/5.0"}
CALLS = {"yahoo": 0, "tencent": 0, "sec": 0}


def http_get(url: str, headers=None, retries=4, encoding="utf-8") -> str:
    last = None
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, headers=headers or UA)
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.read().decode(encoding, errors="replace")
        except Exception as e:  # transient network / rate limit: back off and retry
            last = e
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"fetch failed after {retries} tries: {url}: {last}")


def norm(symbol: str) -> str:
    return symbol.strip().upper().replace(".", "-")  # BRK.B -> BRK-B (Yahoo style)


def bars(symbol: str, start: str, end: str) -> dict:
    """Daily bars {date: {open, close, adj_open, adj_close}} for start..end inclusive.

    open/close are split-adjusted prices; adj_* additionally reinvest dividends.
    """
    symbol = norm(symbol)
    p1 = int(dt.datetime.fromisoformat(start + "T00:00:00+00:00").timestamp())
    p2 = int(dt.datetime.fromisoformat(end + "T00:00:00+00:00").timestamp()) + 2 * 86400
    url = (f"https://query1.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(symbol)}"
           f"?period1={p1}&period2={p2}&interval=1d&events=div%2Csplits")
    CALLS["yahoo"] += 1
    res = json.loads(http_get(url))["chart"]
    if res.get("error") or not res.get("result"):
        raise RuntimeError(f"{symbol}: no price data ({res.get('error')})")
    r = res["result"][0]
    off = r["meta"].get("gmtoffset", 0)
    q = r["indicators"]["quote"][0]
    adj = r["indicators"].get("adjclose", [{}])[0].get("adjclose") or q["close"]
    out = {}
    for i, ts in enumerate(r.get("timestamp") or []):
        o, c, a = q["open"][i], q["close"][i], adj[i]
        if None in (o, c, a) or c <= 0:
            continue
        day = dt.datetime.fromtimestamp(ts + off, dt.timezone.utc).date().isoformat()
        if start <= day <= end:
            out[day] = {"open": o, "close": c, "adj_open": o * a / c, "adj_close": a}
    return dict(sorted(out.items()))


def last_close(symbol: str) -> tuple[str, float]:
    today = dt.date.today()
    b = bars(symbol, (today - dt.timedelta(days=10)).isoformat(), today.isoformat())
    if not b:
        raise RuntimeError(f"{symbol}: no recent bars")
    day = max(b)
    return day, b[day]["close"]


def crosscheck_quote(symbol: str) -> dict | None:
    """Independent last price from Tencent (None if the symbol is not covered)."""
    CALLS["tencent"] += 1
    text = http_get("https://qt.gtimg.cn/q=us" + norm(symbol).replace("-", "."), encoding="gbk")
    f = text.split('="', 1)[-1].split("~")
    try:
        return {"price": float(f[3]), "time": f[30]}
    except (ValueError, IndexError):
        return None
