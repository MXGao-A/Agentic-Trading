"""SEC EDGAR official APIs (keyless, primary source).

- company_tickers.json : ticker -> CIK
- submissions          : filing index per company
- XBRL companyfacts    : every reported XBRL fact, with accession and filing date
- full-text search     : phrase search across filings since 2001

Fair access: <= 10 requests/second and a descriptive User-Agent.
Derived figures (TTM, multiples) are computed here and labelled as derived;
always confirm a number that drives a decision against the filing itself.
"""
import datetime as dt
import html
import json
import re
import time
import urllib.parse

from . import config, market

_last_call = [0.0]
_cache = {}

REVENUE_TAGS = ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet",
                "RevenueFromContractWithCustomerIncludingAssessedTax"]
FLOW_TAGS = {
    "revenue": REVENUE_TAGS,
    "gross_profit": ["GrossProfit"],
    "operating_income": ["OperatingIncomeLoss"],
    "net_income": ["NetIncomeLoss", "ProfitLoss"],
    "operating_cash_flow": ["NetCashProvidedByUsedInOperatingActivities"],
    "capex": ["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"],
    "sbc": ["ShareBasedCompensation"],
    "eps_diluted": ["EarningsPerShareDiluted"],
}
STOCK_TAGS = {
    "cash": ["CashAndCashEquivalentsAtCarryingValue"],
    "short_term_investments": ["ShortTermInvestments", "MarketableSecuritiesCurrent"],
    "long_term_debt": ["LongTermDebt", "LongTermDebtNoncurrent"],
    "equity": ["StockholdersEquity"],
}


def _get(url: str) -> str:
    wait = 0.15 - (time.time() - _last_call[0])
    if wait > 0:
        time.sleep(wait)
    _last_call[0] = time.time()
    market.CALLS["sec"] += 1
    return market.http_get(url, headers={"User-Agent": config.SEC_USER_AGENT})


def cik(ticker: str) -> int:
    if "tickers" not in _cache:
        raw = json.loads(_get("https://www.sec.gov/files/company_tickers.json"))
        _cache["tickers"] = {v["ticker"].upper(): v["cik_str"] for v in raw.values()}
    t = ticker.strip().upper().replace(".", "-")
    if t not in _cache["tickers"]:
        raise RuntimeError(f"{ticker}: not found in SEC company_tickers.json")
    return _cache["tickers"][t]


def filings(ticker: str, forms=None, limit=20) -> list[dict]:
    c = cik(ticker)
    sub = json.loads(_get(f"https://data.sec.gov/submissions/CIK{c:010d}.json"))
    r, out = sub["filings"]["recent"], []
    for i, form in enumerate(r["form"]):
        if forms and form not in forms:
            continue
        acc = r["accessionNumber"][i]
        out.append({"form": form, "filed": r["filingDate"][i], "period": r["reportDate"][i],
                    "items": r.get("items", [""] * len(r["form"]))[i], "accession": acc,
                    "url": f"https://www.sec.gov/Archives/edgar/data/{c}/{acc.replace('-', '')}/{r['primaryDocument'][i]}"})
        if len(out) >= limit:
            break
    return out


def company_facts(ticker: str) -> dict:
    key = ("facts", ticker.upper())
    if key not in _cache:
        _cache[key] = json.loads(_get(f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik(ticker):010d}.json"))
    return _cache[key]


def _entries(facts: dict, tags: list[str]):
    """Entries of the first listed tag that has the most recent data."""
    best, best_tag = [], None
    for tag in tags:
        node = facts["facts"].get("us-gaap", {}).get(tag) or facts["facts"].get("dei", {}).get(tag)
        if not node:
            continue
        rows = next(iter(node["units"].values()))
        dedup = {}
        for e in rows:  # keep the latest filing of each period
            k = (e.get("start"), e["end"])
            if k not in dedup or e["filed"] > dedup[k]["filed"]:
                dedup[k] = e
        rows = list(dedup.values())
        if rows and (not best or max(e["end"] for e in rows) > max(e["end"] for e in best)):
            best, best_tag = rows, tag
    return best, best_tag


def _days(e):
    return (dt.date.fromisoformat(e["end"]) - dt.date.fromisoformat(e["start"])).days


def ttm(facts: dict, tags: list[str]) -> dict | None:
    """Trailing-twelve-month value = last FY + current YTD - prior-year YTD (derived)."""
    rows, tag = _entries(facts, tags)
    rows = [e for e in rows if e.get("start")]
    annual = [e for e in rows if 350 <= _days(e) <= 380]
    if not annual:
        return None
    fy = max(annual, key=lambda e: e["end"])
    latest_end = max(e["end"] for e in rows)
    base = {"tag": tag, "fy_end": fy["end"], "fy_value": fy["val"], "accession": fy["accn"], "filed": fy["filed"]}
    if latest_end == fy["end"]:
        return dict(base, value=fy["val"], as_of=fy["end"], basis="fiscal year")
    cur = [e for e in rows if e["end"] == latest_end and e["start"] > fy["end"] and _days(e) < 350]
    if not cur:
        return dict(base, value=fy["val"], as_of=fy["end"], basis="fiscal year (no YTD data)")
    cur = max(cur, key=_days)
    target = dt.date.fromisoformat(cur["end"]) - dt.timedelta(days=365)
    prev = [e for e in rows if abs((dt.date.fromisoformat(e["end"]) - target).days) <= 10
            and abs(_days(e) - _days(cur)) <= 10]
    if not prev:
        return dict(base, value=fy["val"], as_of=fy["end"], basis="fiscal year (no prior-year YTD)")
    return dict(base, value=fy["val"] + cur["val"] - prev[0]["val"], as_of=cur["end"],
                basis="FY + YTD - prior YTD", accession=cur["accn"], filed=cur["filed"])


def annual_series(facts: dict, tags: list[str], years=6) -> list[dict]:
    rows, tag = _entries(facts, tags)
    annual = sorted((e for e in rows if e.get("start") and 350 <= _days(e) <= 380), key=lambda e: e["end"])
    return [{"fy_end": e["end"], "value": e["val"], "filed": e["filed"], "tag": tag} for e in annual[-years:]]


def latest_instant(facts: dict, tags: list[str]) -> dict | None:
    rows, tag = _entries(facts, tags)
    if not rows:
        return None
    e = max(rows, key=lambda e: (e["end"], e["filed"]))
    return {"tag": tag, "value": e["val"], "as_of": e["end"], "filed": e["filed"], "accession": e["accn"]}


def snapshot(ticker: str) -> dict:
    """Reported fundamentals (XBRL) + price -> derived valuation. All USD."""
    facts = company_facts(ticker)
    day, price = market.last_close(ticker)
    out = {"ticker": ticker.upper(), "entity": facts.get("entityName"), "price": price, "price_date": day,
           "source": "SEC XBRL companyfacts + Yahoo price; ttm and ratios are derived", "ttm": {}, "balance": {},
           "annual": {}, "derived": {}, "warnings": []}
    for name, tags in FLOW_TAGS.items():
        out["ttm"][name] = ttm(facts, tags)
        if name in ("revenue", "net_income", "operating_cash_flow", "eps_diluted"):
            out["annual"][name] = annual_series(facts, tags)
    for name, tags in STOCK_TAGS.items():
        out["balance"][name] = latest_instant(facts, tags)
    shares = latest_instant(facts, ["EntityCommonStockSharesOutstanding"])
    out["balance"]["shares_outstanding"] = shares
    # A balance-sheet tag the company stopped using years ago must not be mixed with current figures.
    cutoff = (dt.date.today() - dt.timedelta(days=400)).isoformat()
    old = [k for k, x in out["balance"].items() if x and x["as_of"] < cutoff]
    for k in old:
        out["balance"][k] = dict(out["balance"][k], stale=True, value=None, stale_value=out["balance"][k]["value"])
    if old:
        out["warnings"].append(f"balance items older than 400 days dropped from derived figures: {', '.join(old)}")
    if "shares_outstanding" in old:
        shares = None
    v = lambda group, k: (out[group].get(k) or {}).get("value")
    d = out["derived"]
    if shares and shares["value"]:
        d["market_cap"] = price * shares["value"]
        out["warnings"].append("shares_outstanding is the cover-page figure; companies with several share "
                               "classes may report only one class here - verify against the filing")
        if v("ttm", "net_income"):
            d["pe_ttm"] = d["market_cap"] / v("ttm", "net_income")
        if v("ttm", "revenue"):
            d["ps_ttm"] = d["market_cap"] / v("ttm", "revenue")
        if v("ttm", "operating_cash_flow") is not None and v("ttm", "capex") is not None:
            d["fcf_ttm"] = v("ttm", "operating_cash_flow") - v("ttm", "capex")
            d["fcf_yield"] = d["fcf_ttm"] / d["market_cap"]
        cash = (v("balance", "cash") or 0) + (v("balance", "short_term_investments") or 0)
        if v("balance", "long_term_debt") is not None:
            d["net_debt_approx"] = v("balance", "long_term_debt") - cash
    else:
        out["warnings"].append("shares outstanding not found in XBRL; market cap not computed")
    if v("ttm", "revenue"):
        for k in ("gross_profit", "operating_income", "net_income"):
            if v("ttm", k) is not None:
                d[k + "_margin"] = v("ttm", k) / v("ttm", "revenue")
    stale = [k for k, x in out["ttm"].items() if x and x["as_of"] < (dt.date.today() - dt.timedelta(days=200)).isoformat()]
    if stale:
        out["warnings"].append(f"stale XBRL data (tag may have changed): {', '.join(stale)}")
    return out


def search(query: str, forms: str = "", start: str = "", end: str = "", limit=20) -> list[dict]:
    """EDGAR full-text search (filings since 2001). Use quotes for exact phrases."""
    params = {"q": query}
    if forms:
        params["forms"] = forms
    if start or end:
        params.update({"dateRange": "custom", "startdt": start or "2001-01-01",
                       "enddt": end or dt.date.today().isoformat()})
    res = json.loads(_get("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params)))
    out = []
    for h in res.get("hits", {}).get("hits", [])[:limit]:
        s = h["_source"]
        acc, doc = h["_id"].split(":", 1)
        c = int(s["ciks"][0])
        out.append({"company": (s.get("display_names") or ["?"])[0], "form": s.get("form") or s.get("file_type"),
                    "filed": s.get("file_date"), "period": s.get("period_ending"),
                    "url": f"https://www.sec.gov/Archives/edgar/data/{c}/{acc.replace('-', '')}/{doc}"})
    return out


def scan(start: str, end: str, items=("2.02",), top=1000, max_pages=12) -> list[dict]:
    """Discovery screen: 8-Ks filed in [start, end] by the `top` largest SEC registrants (company_tickers.json is
    ordered by market value) that carry any of the given items (2.02 = results, 1.01 = material agreement,
    2.05/2.06 = restructuring/impairment, 5.02 = officer change, 7.01/8.01 = other disclosure)."""
    raw = json.loads(_get("https://www.sec.gov/files/company_tickers.json"))
    rank = {}
    for k, v in raw.items():
        rank.setdefault(int(v["cik_str"]), (int(k), v["ticker"], v["title"]))
    seen, out = set(), []
    for page in range(max_pages):
        params = {"q": "report", "forms": "8-K", "dateRange": "custom", "startdt": start, "enddt": end, "from": page * 100}
        hits = json.loads(_get("https://efts.sec.gov/LATEST/search-index?" + urllib.parse.urlencode(params)))["hits"]["hits"]
        if not hits:
            break
        for h in hits:
            s = h["_source"]
            c = int(s["ciks"][0])
            if s["adsh"] in seen or c not in rank or rank[c][0] >= top:
                continue
            if not set(s.get("items") or []) & set(items):
                continue
            seen.add(s["adsh"])
            out.append({"rank": rank[c][0] + 1, "ticker": rank[c][1], "company": rank[c][2], "filed": s["file_date"],
                        "items": ",".join(s.get("items") or []),
                        "index": f"https://www.sec.gov/Archives/edgar/data/{c}/{s['adsh'].replace('-', '')}/"})
    return sorted(out, key=lambda r: r["rank"])


def fetch_text(url: str) -> str:
    """Download a filing document from sec.gov and reduce it to plain text."""
    if not re.match(r"https://(www|data)\.sec\.gov/", url):
        raise RuntimeError("fetch_text only downloads from sec.gov")
    raw = _get(url)
    raw = re.sub(r"(?is)<(script|style|ix:header).*?</\1>", " ", raw)
    raw = re.sub(r"(?i)</(p|div|tr|li|h\d|table)>|<br\s*/?>", "\n", raw)
    raw = re.sub(r"(?i)</t[dh]>", " | ", raw)
    text = html.unescape(re.sub(r"<[^>]+>", "", raw)).replace("\xa0", " ")
    text = re.sub(r"[ \t]+", " ", text)
    return re.sub(r"\n\s*\n+", "\n\n", text).strip()


def _frame(tax: str, tag: str, unit: str, period: str) -> dict:
    """One XBRL concept for every filer in one call (SEC frames API). Returns {cik: value}."""
    try:
        j = json.loads(_get(f"https://data.sec.gov/api/xbrl/frames/{tax}/{tag}/{unit}/{period}.json"))
    except Exception:
        return {}
    return {d["cik"]: d["val"] for d in j.get("data", [])}


def _screen_check(ticker: str, cap: float, discount: float) -> dict:
    """Second pass on a screen hit: trailing-twelve-month income (the fiscal-year figure can be a year old) and the
    share price move across the last earnings release (8-K item 2.02), which shows whether bad news is already priced.
    Unknown values stay None."""
    out = {"ttm_net_income": None, "ttm_ratio": None, "report_date": None, "report_move": None, "since_report": None}
    try:
        t = ttm(company_facts(ticker), ["NetIncomeLoss"])
        if t:
            out["ttm_net_income"], out["ttm_ratio"] = t["value"], t["value"] / discount / cap
    except Exception:
        pass
    try:
        f = next((x for x in filings(ticker, forms=("8-K",), limit=40) if "2.02" in (x["items"] or "")), None)
        if f:
            d = dt.date.fromisoformat(f["filed"])
            b = market.bars(ticker, (d - dt.timedelta(days=10)).isoformat(), dt.date.today().isoformat())
            out["report_date"], out["report_move"] = f["filed"], report_move(b, f["filed"])
            after = [x for x in sorted(b) if x > f["filed"]]
            if after:   # drift after the report: bad news can arrive between reports
                out["since_report"] = b[after[-1]]["adj_close"] / b[after[0]]["adj_close"] - 1
    except Exception:
        pass
    return out


def report_move(bars: dict, filed: str) -> float | None:
    """Close before the filing date to the close of the session after it: covers releases before the open and after
    the close. None if either side is missing."""
    before, after = [d for d in sorted(bars) if d < filed], [d for d in sorted(bars) if d > filed]
    return bars[after[0]]["adj_close"] / bars[before[-1]]["adj_close"] - 1 if before and after else None


def screen(year: int, rank_lo: int = 300, rank_hi: int = 3000, discount: float = 0.10, min_ratio: float = 1.25,
           min_income: float = 50e6, max_price_calls: int = 1000) -> dict:
    """First-pass idea screen, not a signal: companies whose latest full-year net income, held flat forever at
    `discount`, is worth at least `min_ratio` x the market value - and whose income is positive, not collapsing
    and backed by cash flow. Every hit still needs the reading a deep dive gives; financial companies pass the
    cash filter for reasons that mean little."""
    def first(tags, period):
        out = {}
        for t in tags:
            for c, v in _frame("us-gaap", t, "USD", period).items():
                out.setdefault(c, v)
        return out
    ni, ni0 = first(["NetIncomeLoss"], f"CY{year}"), first(["NetIncomeLoss"], f"CY{year - 1}")
    rev, rev0 = first(REVENUE_TAGS, f"CY{year}"), first(REVENUE_TAGS, f"CY{year - 1}")
    ocf = first(["NetCashProvidedByUsedInOperatingActivities"], f"CY{year}")
    capex = first(["PaymentsToAcquirePropertyPlantAndEquipment", "PaymentsToAcquireProductiveAssets"], f"CY{year}")
    shares = {}
    for q in ("Q4I", "Q3I", "Q2I", "Q1I"):
        for c, v in _frame("dei", "EntityCommonStockSharesOutstanding", "shares", f"CY{year + 1}{q}").items():
            shares.setdefault(c, v)
    raw = json.loads(_get("https://www.sec.gov/files/company_tickers.json"))
    seen, universe = set(), []
    for k in sorted(raw, key=int):
        v = raw[k]
        if v["cik_str"] in seen:
            continue
        seen.add(v["cik_str"])
        universe.append((len(seen), v["cik_str"], v["ticker"], v["title"]))
    stats = {"universe": 0, "has_data": 0, "passed_fundamentals": 0, "priced": 0}
    cand = []
    for rank, c, tick, title in universe:
        if not rank_lo <= rank <= rank_hi:
            continue
        stats["universe"] += 1
        if not all(c in d for d in (ni, ni0, rev, rev0, ocf, shares)):
            continue
        stats["has_data"] += 1
        fcf = ocf[c] - capex.get(c, 0)
        if ni[c] >= min_income and ni0[c] > 0 and ni[c] >= 0.8 * ni0[c] and rev[c] >= 0.95 * rev0[c] \
                and fcf >= 0.6 * ni[c] and shares[c] > 0:
            cand.append((rank, c, tick, title, fcf))
    stats["passed_fundamentals"] = len(cand)
    rows = []
    for rank, c, tick, title, fcf in cand[:max_price_calls]:
        try:
            day, px = market.last_close(tick)
        except Exception:
            continue
        stats["priced"] += 1
        cap = px * shares[c]
        ratio = ni[c] / discount / cap
        if ratio >= min_ratio:
            rows.append({"rank": rank, "ticker": tick, "name": title, "price": px, "price_date": day,
                         "market_cap": cap, "net_income": ni[c], "net_income_prior": ni0[c], "revenue": rev[c],
                         "revenue_prior": rev0[c], "fcf": fcf, "pe": cap / ni[c], "flat_value_ratio": ratio})
    for r in rows:
        r.update(_screen_check(r["ticker"], r["market_cap"], discount))
    rows.sort(key=lambda r: -r["flat_value_ratio"])
    return {"year": year, "stats": stats, "rows": rows,
            "warnings": ["market value uses the cover-page share count: wrong for multi-class companies and after "
                         "splits or large buybacks - verify before any use",
                         "fiscal years ending inside the calendar-year frame; some filers are missing from frames",
                         "a screen hit is a place to start reading, never a thesis"]}
