"""`python -m fund <command>` - the deterministic tool layer the research agent works through."""
import argparse
import atexit
import datetime as dt
import hashlib
import json
import re
import sys
from pathlib import Path

from . import config, evaluate, market, portfolio, registry, sec
from .ledger import Ledger, now_et, today
from .registry import Invalid, State

CALLS_FILE = config.ROOT / "data" / ".api_calls.json"


def _persist_calls():
    if not any(market.CALLS.values()):
        return
    try:
        total = json.loads(CALLS_FILE.read_text()) if CALLS_FILE.exists() else {}
        for k, v in market.CALLS.items():
            total[k] = total.get(k, 0) + v
        CALLS_FILE.parent.mkdir(parents=True, exist_ok=True)
        CALLS_FILE.write_text(json.dumps(total))
    except OSError:
        pass


def _body(a) -> dict:
    if getattr(a, "file", None):
        return json.loads(Path(a.file).read_text(encoding="utf-8"))
    if getattr(a, "json", None):
        return json.loads(a.json)
    return json.loads(sys.stdin.read())


def _out(obj):
    print(json.dumps(obj, ensure_ascii=False, indent=1, default=str))


def _pct(x):
    return "n/a" if x is None else f"{x * 100:+.1f}%"


# -- registry commands ---------------------------------------------------------
def c_add(L, a):
    e = registry.add(L, a.type, _body(a), today())
    print(f"recorded {e['type']} {e['id'] or ''} (seq {e['seq']})")


def c_screen(L, a):
    r = sec.screen(a.year, a.lo, a.hi, min_ratio=a.min_ratio, max_price_calls=a.max_prices)
    print(f"flat-earnings screen, fiscal {r['year']}, ranks {a.lo}-{a.hi}: {r['stats']}")
    for x in r["rows"]:
        print(f"#{x['rank']:<5} {x['ticker']:<6} P/E {x['pe']:5.1f}  flat value/price {x['flat_value_ratio']:4.2f}  "
              f"cap ${x['market_cap'] / 1e9:6.2f}B  NI {x['net_income'] / 1e6:8.0f}M (prior {x['net_income_prior'] / 1e6:8.0f}M)  "
              f"rev {x['revenue'] / 1e9:6.2f}B (prior {x['revenue_prior'] / 1e9:6.2f}B)  FCF {x['fcf'] / 1e6:8.0f}M  {x['name'][:34]}")
        pct = lambda v: "unknown" if v is None else f"{v:+.1%}"
        ttm = "unknown" if x["ttm_net_income"] is None else f"{x['ttm_net_income'] / 1e6:.0f}M, flat value/price {x['ttm_ratio']:.2f}"
        print(f"        trailing NI {ttm} | last report {x['report_date'] or 'unknown'}: price {pct(x['report_move'])}, since then {pct(x['since_report'])}")
    for w in r["warnings"]:
        print("note:", w)


def c_scan(L, a):
    end = dt.date.today()
    start = end - dt.timedelta(days=a.days)
    rows = sec.scan(start.isoformat(), end.isoformat(), items=tuple(a.items.split(",")), top=a.top)
    for r in rows:
        print(f"#{r['rank']:<5} {r['ticker']:<6} {r['filed']} items {r['items']:<16} {r['company'][:38]:<38} {r['index']}")
    print(f"{len(rows)} filings from the {a.top} largest registrants, {start} to {end}, items {a.items}")


def c_model(L, a):
    from . import model
    m = model.load(a.path)
    print(model.table(m))
    if a.price:
        r = model.implied_return(m, a.price)
        print(f"\nexpected yearly return at {a.price:g}: " + ("no rate fits" if r is None else f"{r:.1%}")
              + f"  (hurdle in the file: {m['params']['discount_rate']:.0%})")


def c_note(L, a):
    p = (config.ROOT / a.path).resolve()
    if not p.is_file() or config.ROOT.resolve() not in p.parents:
        raise Invalid(f"{a.path}: not a file inside the repository")
    body = {"kind": a.kind, "subject": a.subject, "path": str(p.relative_to(config.ROOT.resolve())),
            "summary": a.summary, "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
    e = registry.add(L, "note", body, today())
    print(f"recorded note {e['id']} -> {body['path']}")


def c_revise(L, a):
    e = registry.revise_thesis(L, a.thesis, _body(a), a.reason, today())
    print(f"{a.thesis} revised (seq {e['seq']}); earlier versions remain in the ledger. "
          "A new skeptic review is required before (re)activation.")


def c_status(L, a):
    registry.set_status(L, a.thesis, a.status, a.reason, today(), a.failure_reason)
    print(f"{a.thesis} -> {a.status}")


def c_resolve(L, a):
    body = {"prediction": a.prediction, "note": a.note}
    if a.void:
        body["void"] = True
    else:
        body["source"] = a.source
        if a.outcome is not None:
            body["outcome"] = a.outcome == "true"
        if a.actual is not None:
            body["actual"] = a.actual
    registry.add(L, "resolution", body, today())
    print(f"{a.prediction} resolved")


# -- portfolio commands --------------------------------------------------------
def c_init(L, a):
    portfolio.init(L, today())
    print(f"paper portfolio initialised with ${config.INITIAL_CASH:,.0f}")


def c_order(L, a):
    e = portfolio.place_order(L, a.action, a.ticker, a.weight or 0.0, a.thesis, a.rationale)
    print(f"{e['id']}: {a.action} {e['body']['ticker']} -> target weight {e['body']['target_weight']:.3f}; "
          "fills at the next regular-session open (paper)")


def c_cancel(L, a):
    portfolio.cancel_order(L, a.order, a.reason, today())
    print(f"{a.order} cancelled")


def c_settle(L, a):
    for e in portfolio.settle(L):
        b = e["body"]
        if e["type"] == "fill":
            print(f"{e['date']} FILL {b['side']} {b['shares']:g} {b['ticker']} @ {b['price']} "
                  f"(fees ${b['fees']}, slippage ${b['slippage_cost']})")
        elif e["type"] == "order_close":
            print(f"{e['date']} ORDER {b['order']} {b['outcome']}: {b['reason']}")
        else:
            print(f"{e['date']} NAV ${b['nav']:,.2f} cash ${b['cash']:,.2f} positions {len(b['positions'])}")
    print("settled through", portfolio.cutoff_date())


# -- data commands -------------------------------------------------------------
def c_price(L, a):
    for t in a.tickers:
        day, px = market.last_close(t)
        print(f"{market.norm(t)} {day} close {px:.2f}")


def c_bars(L, a):
    _out(market.bars(a.ticker, a.start, a.end or today()))


def c_snapshot(L, a):
    _out(sec.snapshot(a.ticker))


def c_filings(L, a):
    forms = set(a.forms.split(",")) if a.forms else None
    for f in sec.filings(a.ticker, forms, a.limit):
        print(f"{f['filed']} {f['form']:<8} period {f['period'] or '-':<10} items {f['items'] or '-':<14} {f['url']}")


def c_facts(L, a):
    facts = sec.company_facts(a.ticker)
    node = facts["facts"].get("us-gaap", {}).get(a.concept) or facts["facts"].get("dei", {}).get(a.concept)
    if not node:
        hits = [k for k in facts["facts"].get("us-gaap", {}) if a.concept.lower() in k.lower()]
        raise Invalid(f"concept {a.concept} not reported. Similar: {', '.join(hits[:25]) or 'none'}")
    for unit, rows in node["units"].items():
        for e in rows[-a.limit:]:
            print(f"{e.get('start', ''):<10} {e['end']} {e['val']:>18,} {unit} {e['form']:<6} filed {e['filed']} {e['accn']}")


def c_search(L, a):
    for h in sec.search(a.query, a.forms, a.start, a.end, a.limit):
        print(f"{h['filed']} {h['form']:<8} {h['company']}\n    {h['url']}")


def c_text(L, a):
    text = sec.fetch_text(a.url)
    if a.grep:
        pat = re.compile(a.grep, re.I)
        paras = [p for p in text.split("\n\n") if pat.search(p)]
        text = "\n\n".join(paras[:a.max_paras])
    if a.out:
        Path(a.out).write_text(text, encoding="utf-8")
        print(f"{len(text):,} chars -> {a.out}")
    else:
        print(text[:a.max_chars])


# -- views ---------------------------------------------------------------------
def due_items(st, book, day) -> list[str]:
    out = []
    for p in st.predictions.values():
        if not p["resolution"] and p["resolve_by"] <= day:
            out.append(f"RESOLVE {p['id']} (due {p['resolve_by']}): {p['statement']}")
    for t in st.theses.values():
        if t["status"] in ("candidate", "watch", "active") and t["next_review"] <= day:
            out.append(f"REVIEW {t['id']} {t['ticker']} [{t['status']}] (due {t['next_review']}): {t['title']}")
    for t in st.theses.values():
        held = market.norm(t["ticker"]) in book.positions
        if held and t["status"] not in ("active", "watch"):
            out.append(f"EXIT? {t['ticker']} is held but {t['id']} is {t['status']}")
    for o in book.pending():
        out.append(f"PENDING {o['id']} {o['action']} {o['ticker']} decided {o['date']}")
    starts = [r for r in st.runs if r["event"] == "run_start"]
    ends = [r for r in st.runs if r["event"] == "run_end"]
    if len(starts) > len(ends):
        out.append(f"RUN OPEN: {starts[-1]['kind']} started {starts[-1]['ts']} has no run_end - if it is not this run, "
                   "read the journal, finish or close it with `fund run end --status failed`")
    return out


def c_due(L, a):
    items = due_items(State(L), portfolio.Book(L), today())
    print("\n".join(items) if items else "nothing due")


def c_show(L, a):
    st = State(L)
    if a.id in st.theses:  # a thesis is shown with its predictions, so a reviewer sees what is falsifiable
        preds = [p for p in st.predictions.values() if p.get("thesis") == a.id]
        return _out(dict(st.theses[a.id], predictions=preds))
    for pool in (st.predictions, st.sources, st.signals, st.lessons, st.triages):
        if a.id in pool:
            return _out(pool[a.id])
    hits = [e for e in L.events if e.get("id") == a.id]
    if not hits:
        raise Invalid(f"unknown id {a.id}")
    _out(hits[0])


def c_history(L, a):
    """Every version and status change of a thesis, oldest first (nothing is overwritten)."""
    for e in L.events:
        b = e["body"]
        if (e["type"] == "thesis" and e["id"] == a.thesis) or b.get("thesis") == a.thesis:
            print(f"--- seq {e['seq']} {e['date']} {e['type']} {e['id'] or ''}")
            _out(b)


def c_recall(L, a):
    """Keyword retrieval over lessons, theses, signals, notes and sources (lessons rank first)."""
    st = State(L)
    terms = [t.lower() for t in a.terms]
    docs = []
    for l in st.lessons.values():
        docs.append((3, l["id"], l["title"], json.dumps(l, ensure_ascii=False)))
    for t in st.theses.values():
        docs.append((2, t["id"], f"{t['ticker']} [{t['status']}] {t['title']}", json.dumps(t, ensure_ascii=False)))
    for s in st.signals.values():
        docs.append((1, s["id"], s["title"], json.dumps(s, ensure_ascii=False)))
    for n in st.notes:
        p = config.ROOT / n["path"]
        docs.append((1, n["id"], f"{n['kind']} note: {n['subject']} ({n['path']})",
                     n["summary"] + " " + (p.read_text(encoding="utf-8") if p.exists() else "")))
    for s in st.sources.values():
        docs.append((1, s["id"], f"{s['publisher']} {s['published']}: {s['title']}", json.dumps(s, ensure_ascii=False)))
    scored = []
    for boost, id_, title, text in docs:
        low = text.lower()
        hits = sum(low.count(t) for t in terms)
        if hits and all(t in low for t in terms[:1]):
            i = low.find(terms[0])
            scored.append((boost * 1000 + hits, id_, title, text[max(0, i - 120): i + 240].replace("\n", " ")))
    for _, id_, title, snip in sorted(scored, reverse=True)[:a.limit]:
        print(f"{id_}  {title}\n      ...{snip}...")
    if not scored:
        print("no matches")


def render(L) -> str:
    st, book = State(L), portfolio.Book(L)
    sc = evaluate.scorecard(st, book)
    pf, nav = sc["portfolio"], book.last_nav
    o = [f"# Agentic Equity Fund - dashboard", "",
         f"Generated {now_et().isoformat(timespec='minutes')} ET from `data/ledger.jsonl` "
         f"({len(L.events)} events). **Paper portfolio - no real money.**", ""]
    o += ["## Portfolio", ""]
    if nav:
        o += [f"NAV **${nav['nav']:,.2f}** as of {nav['date']} | return {_pct(pf.get('return'))} | "
              f"{config.MARKET_BENCH} {_pct(pf.get('benchmark_return'))} | excess {_pct(pf.get('excess_return'))} | "
              f"max drawdown {_pct(pf.get('max_drawdown'))} | cash {_pct(pf.get('cash_weight_now'))[1:]} | "
              f"costs ${pf['fees'] + pf['slippage_cost']:,.2f}", ""]
        if nav["positions"]:
            o += ["| Ticker | Thesis | Weight | Value | Return | vs SPY | vs sector | Days |", "|---|---|---|---|---|---|---|---|"]
            rows = {r["ticker"]: r for r in sc["positions"]}
            for t, p in nav["positions"].items():
                r = rows.get(t, {})
                o.append(f"| {t} | {r.get('thesis', '')} | {p['weight'] * 100:.1f}% | ${p['value']:,.0f} | "
                         f"{_pct(r.get('return'))} | {_pct(r.get('excess_vs_market'))} | "
                         f"{_pct(r.get('excess_vs_industry'))} | {r.get('holding_days', '')} |")
        else:
            o.append("No positions (100% cash).")
    else:
        o.append("Not settled yet.")
    pend = book.pending()
    if pend:
        o += ["", "Pending orders: " + "; ".join(f"{x['id']} {x['action']} {x['ticker']} -> {x['target_weight']:.0%}" for x in pend)]
    o += ["", "## Theses", "", "| ID | Ticker | Status | v | Exp. return | Horizon | Next review | Last check-in | Title |",
          "|---|---|---|---|---|---|---|---|---|"]
    for t in st.theses.values():
        ci = t["checkins"][-1] if t["checkins"] else None
        o.append(f"| {t['id']} | {t['ticker']} | {t['status']} | {t['version']} | {State.expected_return(t):+.0f}% | "
                 f"{t['horizon_months']}m | {t['next_review']} | {(ci['date'] + ' ' + ci['logic']) if ci else '-'} | {t['title']} |")
    if st.triages:
        g = list(st.triages.values())[-1]
        o += ["", f"## Latest triage ({g['id']}, {g['date']})", "", "| Candidate | " + " | ".join(registry.TRIAGE_CRITERIA) + " | Total | Selected |",
              "|---|" + "---|" * (len(registry.TRIAGE_CRITERIA) + 2)]
        for c in sorted(g["candidates"], key=lambda c: -c["total"]):
            title = (st.signals.get(c["ref"]) or st.theses.get(c["ref"]))["title"]
            o.append(f"| {c['ref']} {title} | " + " | ".join(str(c["scores"][k]["score"]) for k in registry.TRIAGE_CRITERIA)
                     + f" | {c['total']} | {'yes' if c['ref'] == g['selected'] else ''} |")
        o += ["", f"Reason: {g['reason']}"]
    o += ["", "## Open predictions", "", "| ID | Thesis | Category | Forecast | Resolve by | Statement |", "|---|---|---|---|---|---|"]
    for p in st.predictions.values():
        if not p["resolution"]:
            fc = f"p={p['prob']:.2f}" if p["kind"] == "binary" else f"{p['estimate']:g} [{p['low']:g}, {p['high']:g}] {p['unit']}"
            o.append(f"| {p['id']} | {p.get('thesis') or '-'} | {p['category']} | {fc} | {p['resolve_by']} | {p['statement']} |")
    o += ["", "## Due now", ""] + ([f"- {x}" for x in due_items(st, book, today())] or ["- nothing"])
    o += ["", "## Scorecard", "", "### Forecasting", "",
          "| Category | Registered | Resolved | Brier | Base-rate Brier | Hit rate | Numeric median abs err | 80% interval coverage |",
          "|---|---|---|---|---|---|---|---|"]
    for cat, s in sc["predictions"].items():
        o.append(f"| {cat} | {s['registered']} | {s['resolved']} | {s.get('brier', '-')} | {s.get('brier_of_base_rate', '-')} | "
                 f"{s.get('hit_rate', '-')} | {s.get('median_abs_pct_error', '-')} | {s.get('interval80_coverage', '-')} |")
    cal = sc["predictions"]["all"].get("calibration")
    if cal:
        o += ["", "Calibration: " + "; ".join(f"{c['bucket']}: forecast {c['mean_forecast']} vs realised {c['realised_freq']} (n={c['n']})" for c in cal)]
    o += ["", "### Selection, stability, theses, runs", "", "```json",
          json.dumps({k: sc[k] for k in ("selection", "stability", "theses", "triage", "runs")}, indent=1, ensure_ascii=False), "```"]
    if st.lessons:
        o += ["", "## Lessons", ""] + [f"- **{l['id']} {l['title']}** ({l['date']}): {l['lesson']} _Applies when: {l['applies_when']}_"
                                       for l in st.lessons.values()]
    o += ["", "## Recent decisions", ""]
    recent = sorted([(d["date"], f"{d['id']} {d['action']} {d['subject']}: {d['rationale']}") for d in st.decisions] +
                    [(x["date"], f"{x['id']} {x['action']} {x['ticker']} -> {x['target_weight']:.0%} [{x['state']}]: {x['rationale']}")
                     for x in book.orders.values()])[-15:]
    o += [f"- {d} {txt}" for d, txt in recent] or ["- none yet"]
    return "\n".join(o) + "\n"


def c_render(L, a):
    config.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    config.REPORT_PATH.write_text(render(L), encoding="utf-8")
    print(f"wrote {config.REPORT_PATH.relative_to(config.ROOT)}")


def c_brief(L, a):
    print(render(L))


def c_eval(L, a):
    st = State(L)
    out = evaluate.scorecard(st, portfolio.Book(L))
    out["passed_ideas"] = evaluate.passed_ideas(st, market.bars, dt.date.today().isoformat())
    _out(out)


def c_verify(L, a):
    errs = L.verify() + L.verify_against_git(config.ROOT)
    if errs:
        print("LEDGER INTEGRITY FAILURE:\n" + "\n".join(errs))
        sys.exit(1)
    print(f"ledger ok: {len(L.events)} events, hash chain intact, append-only vs git HEAD")


def c_doctor(L, a):
    """Integrity + accounting + data-source checks. Non-zero exit on any failure."""
    problems = L.verify() + L.verify_against_git(config.ROOT)
    book = portfolio.Book(L)
    nav = book.last_nav
    if nav:
        if abs(nav["cash"] - book.cash) > 0.02 and not any(e["type"] == "fill" and e["date"] > nav["date"] for e in L.events):
            problems.append(f"cash mismatch: nav record {nav['cash']} vs replay {book.cash:.2f}")
        total = nav["cash"] + sum(p["value"] for p in nav["positions"].values())
        if abs(total - nav["nav"]) > 0.05:
            problems.append(f"nav does not add up: {total:.2f} vs {nav['nav']}")
        if nav["cash"] < -0.01:
            problems.append("negative cash (leverage is not allowed)")
        if len(nav["positions"]) > config.MAX_POSITIONS:
            problems.append("more than the allowed number of positions")
    cash = book.cash if not nav else nav["cash"]
    replay = config.INITIAL_CASH + sum(f["cash_delta"] for f in book.fills)
    if book.init_date and abs(replay - book.cash) > 0.05:
        problems.append(f"cash conservation broken: {replay:.2f} vs {book.cash:.2f}")
    if not a.offline:
        for t in sorted(set(book.positions) | {config.MARKET_BENCH}):
            try:
                day, px = market.last_close(t)
                alt = market.crosscheck_quote(t)
                if alt and abs(alt["price"] / px - 1) > 0.02:
                    problems.append(f"{t}: price sources disagree (Yahoo {px:.2f} on {day} vs Tencent {alt['price']} at {alt['time']})")
                print(f"price ok {t}: {px:.2f} ({day}); cross-check {alt['price'] if alt else 'n/a'}")
            except RuntimeError as e:
                problems.append(f"price source failure for {t}: {e}")
        try:
            sec.cik("AAPL")
            print("SEC EDGAR ok")
        except RuntimeError as e:
            problems.append(f"SEC EDGAR failure: {e}")
    if problems:
        print("DOCTOR FOUND PROBLEMS:\n- " + "\n- ".join(problems))
        sys.exit(1)
    print(f"doctor ok: {len(L.events)} events, cash ${cash:,.2f}")


def c_run(L, a):
    st = State(L)
    if a.phase == "start":
        if a.kind not in registry.RUN_KINDS:
            raise Invalid(f"kind must be one of {sorted(registry.RUN_KINDS)}")
        starts = [r for r in st.runs if r["event"] == "run_start"]
        ends = [r for r in st.runs if r["event"] == "run_end"]
        if len(starts) > len(ends):
            print(f"WARNING: previous {starts[-1]['kind']} run (started {starts[-1]['ts']}) never ended. "
                  "Closing it as failed; check the journal and ledger tail for partial work.")
            L.append("run_end", {"kind": starts[-1]["kind"], "status": "failed", "usage": {},
                                 "summary": "auto-closed: no run_end recorded (session died or was interrupted)"})
        if CALLS_FILE.exists():
            CALLS_FILE.unlink()
        L.append("run_start", {"kind": a.kind})
        print(f"{a.kind} run started {now_et().isoformat(timespec='minutes')} ET. Budget: "
              f"{json.dumps(config.BUDGET.get(a.kind, config.BUDGET['daily']))}")
    else:
        starts = [r for r in st.runs if r["event"] == "run_start"]
        ends = [r for r in st.runs if r["event"] == "run_end"]
        if len(starts) <= len(ends):
            raise Invalid("no run in progress")
        usage = json.loads(a.usage) if a.usage else {}
        if CALLS_FILE.exists():
            usage.update({f"api_{k}": v for k, v in json.loads(CALLS_FILE.read_text()).items()})
            CALLS_FILE.unlink()
        kind = starts[-1]["kind"]
        over = [k for k, lim in config.BUDGET.get(kind, config.BUDGET["daily"]).items() if usage.get(k, 0) > lim]
        L.append("run_end", {"kind": kind, "status": a.status, "usage": usage, "summary": a.summary,
                             "over_budget": over})
        print(f"{kind} run ended: {a.status}" + (f" (OVER BUDGET: {', '.join(over)})" if over else ""))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="fund", description=__doc__)
    sub = ap.add_subparsers(dest="cmd", required=True)

    def cmd(name, fn, help_=None):
        p = sub.add_parser(name, help=help_ or (fn.__doc__ or "").strip().split("\n")[0])
        p.set_defaults(fn=fn)
        return p

    cmd("init", c_init, "create the paper portfolio")
    p = cmd("add", c_add, "record a source|signal|triage|thesis|review|prediction|checkin|lesson|decision (JSON)")
    p.add_argument("type", choices=["source", "signal", "triage", "thesis", "review", "prediction", "checkin", "lesson", "decision"])
    p.add_argument("--file"); p.add_argument("--json")
    p = cmd("screen", c_screen, "first-pass idea screen: flat-earnings value vs market value across SEC filers")
    p.add_argument("--year", type=int, default=dt.date.today().year - 1)
    p.add_argument("--lo", type=int, default=300)
    p.add_argument("--hi", type=int, default=3000)
    p.add_argument("--min-ratio", type=float, default=1.25, dest="min_ratio")
    p.add_argument("--max-prices", type=int, default=1000, dest="max_prices")
    p = cmd("scan", c_scan, "discovery screen: recent 8-Ks from the largest companies, filtered by item")
    p.add_argument("--days", type=int, default=1); p.add_argument("--top", type=int, default=1000)
    p.add_argument("--items", default="2.02")
    p = cmd("model", c_model, "run a driver-based forecast model file (research/models/TICK.json)")
    p.add_argument("path"); p.add_argument("--price", type=float, help="also solve for the yearly return this price offers")
    p = cmd("note", c_note, "register a research note file (industry/company/daily/weekly/monthly/worldview)")
    p.add_argument("kind"); p.add_argument("subject"); p.add_argument("path"); p.add_argument("--summary", required=True)
    p = cmd("revise", c_revise, "new version of a thesis (JSON of changed fields); old versions are kept")
    p.add_argument("thesis"); p.add_argument("--file"); p.add_argument("--json"); p.add_argument("--reason", required=True)
    p = cmd("status", c_status, "change thesis status (activation needs a passing skeptic review)")
    p.add_argument("thesis"); p.add_argument("status", choices=sorted(registry.THESIS_STATUS))
    p.add_argument("--reason", required=True); p.add_argument("--failure-reason", choices=sorted(registry.FAILURE_REASONS))
    p = cmd("resolve", c_resolve, "resolve a prediction (write-once)")
    p.add_argument("prediction"); p.add_argument("--outcome", choices=["true", "false"]); p.add_argument("--actual", type=float)
    p.add_argument("--void", action="store_true"); p.add_argument("--source"); p.add_argument("--note", required=True)
    p = cmd("order", c_order, "paper order: buy|add|reduce|exit, filled at the next open")
    p.add_argument("action", choices=sorted(registry.TRADE_ACTIONS)); p.add_argument("ticker")
    p.add_argument("--weight", type=float); p.add_argument("--thesis", required=True); p.add_argument("--rationale", required=True)
    p = cmd("cancel", c_cancel, "cancel a pending order"); p.add_argument("order"); p.add_argument("--reason", required=True)
    cmd("settle", c_settle, "fill due orders and record daily NAV up to the last completed session")
    p = cmd("price", c_price, "last close"); p.add_argument("tickers", nargs="+")
    p = cmd("bars", c_bars, "daily bars"); p.add_argument("ticker"); p.add_argument("start"); p.add_argument("end", nargs="?")
    p = cmd("snapshot", c_snapshot, "reported fundamentals (SEC XBRL) + derived TTM and valuation"); p.add_argument("ticker")
    p = cmd("filings", c_filings, "list SEC filings"); p.add_argument("ticker"); p.add_argument("--forms"); p.add_argument("--limit", type=int, default=15)
    p = cmd("facts", c_facts, "raw XBRL facts for one concept"); p.add_argument("ticker"); p.add_argument("concept"); p.add_argument("--limit", type=int, default=12)
    p = cmd("search", c_search, "EDGAR full-text search"); p.add_argument("query"); p.add_argument("--forms", default="")
    p.add_argument("--start", default=""); p.add_argument("--end", default=""); p.add_argument("--limit", type=int, default=15)
    p = cmd("text", c_text, "download a sec.gov document as plain text"); p.add_argument("url"); p.add_argument("--out")
    p.add_argument("--grep"); p.add_argument("--max-paras", type=int, default=40); p.add_argument("--max-chars", type=int, default=20000)
    cmd("due", c_due, "predictions to resolve, theses to review, pending orders, unfinished runs")
    p = cmd("show", c_show, "show one record by id"); p.add_argument("id")
    p = cmd("history", c_history); p.add_argument("thesis")
    p = cmd("recall", c_recall); p.add_argument("terms", nargs="+"); p.add_argument("--limit", type=int, default=10)
    cmd("brief", c_brief, "print the dashboard"); cmd("render", c_render, "write reports/dashboard.md")
    cmd("eval", c_eval, "scorecard as JSON"); cmd("verify", c_verify, "ledger integrity")
    p = cmd("doctor", c_doctor); p.add_argument("--offline", action="store_true")
    p = cmd("run", c_run, "run log: start <kind> | end --status ok|partial|failed --usage JSON --summary TEXT")
    p.add_argument("phase", choices=["start", "end"]); p.add_argument("kind", nargs="?", default="daily")
    p.add_argument("--status", choices=["ok", "partial", "failed"], default="ok"); p.add_argument("--usage"); p.add_argument("--summary", default="")

    a = ap.parse_args(argv)
    atexit.register(_persist_calls)
    try:
        a.fn(Ledger(config.LEDGER_PATH), a)
    except (Invalid, RuntimeError, json.JSONDecodeError) as e:
        print(f"ERROR: {e}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
