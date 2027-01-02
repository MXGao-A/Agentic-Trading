"""Unit + end-to-end tests. No network: prices come from a deterministic fake feed."""
import datetime as dt
import json
import os
import tempfile
import unittest
from pathlib import Path
from zoneinfo import ZoneInfo

from fund import config, evaluate, portfolio, registry
from fund.ledger import Ledger
from fund.registry import Invalid, State

ET = ZoneInfo("America/New_York")
DAYS = ["2026-01-05", "2026-01-06", "2026-01-07", "2026-01-08", "2026-01-09", "2026-01-12", "2026-01-13",
        "2026-01-14", "2026-01-15", "2026-01-16"]
T0 = "2026-01-05"


def feed(overrides=None, dividend=None):
    """SPY/XLK flat at 100; ACME opens 50 and gains 1/day; optional adj rebasing after a dividend."""
    def fetch(sym, start, end):
        out = {}
        for i, d in enumerate(DAYS):
            if not start <= d <= end:
                continue
            if sym == "ACME":
                o, c = 50.0 + i, 51.0 + i
            elif sym.startswith("N"):
                o = c = 10.0
            else:
                o = c = 100.0
            k = 1.0
            if dividend and sym == dividend["sym"] and d < dividend["ex"] and end >= dividend.get("known", dividend["ex"]):
                k = dividend["factor"]  # earlier adjusted prices are scaled down once the dividend is known
            out[d] = {"open": o, "close": c, "adj_open": o * k, "adj_close": c * k}
        if overrides and sym in overrides:
            for d in overrides[sym]:
                out.pop(d, None)
        return out
    return fetch


def at(day, hh=18):
    y, m, d = map(int, day.split("-"))
    return dt.datetime(y, m, d, hh, 0, tzinfo=ET)


def source(L, day=T0):
    return registry.add(L, "source", {"url": "https://www.sec.gov/x", "title": "10-K", "publisher": "SEC",
                                      "published": "2025-12-01", "kind": "filing", "summary": "revenue grew"}, day)["id"]


JUDG = {"type": "judgment", "why_no_base_rate": "no comparable reference class found"}
BASE = {"type": "base_rate", "reference_class": "capacity-closure upcycles since 2000", "frequency": 0.5,
        "adjustment": "none", "computed_from": "counted 6 of 12 episodes in industry note"}


def triage(L, day=T0, ticker="ACME"):
    """Register a signal and a scored triage that selects it; returns the triage id."""
    src = source(L, day)
    sig = registry.add(L, "signal", {"title": f"{ticker} supply", "industry": "widgets", "observation": "o",
                                     "why_it_matters": "w", "evidence": [src], "next_step": "research"}, day)["id"]
    scores = {k: {"score": 4, "why": "w"} for k in registry.TRIAGE_CRITERIA}
    return registry.add(L, "triage", {"candidates": [{"ref": sig, "scores": scores}], "selected": sig,
                                      "reason": "only candidate"}, day)["id"]


def thesis_body(src, ticker="ACME", next_review="2026-01-20", tri=None):
    return {
        "triage": tri,
        "title": "Supply is tighter than priced", "ticker": ticker, "name": "Acme Corp", "industry": "widgets",
        "benchmark": "XLK", "horizon_months": 18, "summary": "s", "what_is_changing": "capacity exits",
        "causal_chain": [{"step": "capacity closed", "type": "fact", "evidence": [src]},
                         {"step": "prices rise", "type": "inference"}],
        "market_expectation": {"description": "flat margins", "implied_assumptions": ["no pricing power"],
                               "repricing_trigger": "Q2 print"},
        "expectation_gap": {"my_view": "margins expand", "why_market_may_be_wrong": "anchored on last cycle"},
        "valuation": {"method": "P/E on normalised EPS", "price_at_analysis": 50.0, "price_date": T0, "summary": "12x"},
        "fundamentals": {"business_model": "b", "moat": "m", "earnings_elasticity": "e", "financial_quality": "f",
                         "management": "g"},
        "scenarios": {"bull": {"prob": 0.25, "return_pct": 80, "assumptions": "a", "prob_basis": JUDG},
                      "base": {"prob": 0.5, "return_pct": 25, "assumptions": "a", "prob_basis": BASE},
                      "bear": {"prob": 0.25, "return_pct": -35, "assumptions": "a", "prob_basis": JUDG}},
        "leading_indicators": [{"name": "spot price", "source": "trade press", "confirms": "up", "refutes": "down"}],
        "catalysts": [{"event": "Q2 earnings", "expected_date": "2026-07"}],
        "invalidation": ["capacity restarts"], "next_review": next_review}


def review_body(tid, verdict="pass"):
    return {"thesis": tid, "reviewer": "skeptic", "verdict": verdict, "strongest_bear_case": "imports fill the gap",
            "counterarguments": [{"point": "imports", "severity": "high", "response": "tariffs"},
                                 {"point": "demand weak", "severity": "medium", "response": "backlog"}]}


def pred_body(tid=None, prob=0.7, cat="earnings"):
    b = {"category": cat, "statement": "FY26 revenue > $1bn", "kind": "binary", "prob": prob,
         "resolve_by": "2027-03-01", "resolution_source": "10-K", "prob_basis": JUDG}
    if tid:
        b["thesis"] = tid
    return b


class Base(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.L = Ledger(Path(self.dir.name) / "ledger.jsonl")

    def tearDown(self):
        self.dir.cleanup()

    def active_thesis(self, ticker="ACME", day=T0):
        src = source(self.L, day)
        tid = registry.add(self.L, "thesis", thesis_body(src, ticker, tri=triage(self.L, day, ticker)), day)["id"]
        registry.add(self.L, "prediction", pred_body(tid), day)
        registry.add(self.L, "review", review_body(tid), day)
        registry.set_status(self.L, tid, "active", "passed review", day)
        return tid


class LedgerTests(Base):
    def test_chain_detects_edit_and_delete(self):
        for i in range(3):
            source(self.L)
        self.assertEqual(self.L.verify(), [])
        lines = self.L.path.read_text().splitlines()
        tampered = json.loads(lines[1])
        tampered["body"]["summary"] = "revenue fell"
        self.L.path.write_text("\n".join([lines[0], json.dumps(tampered), lines[2]]) + "\n")
        self.assertTrue(Ledger(self.L.path).verify())
        self.L.path.write_text("\n".join([lines[0], lines[2]]) + "\n")
        self.assertTrue(Ledger(self.L.path).verify())

    def test_reload_round_trip(self):
        source(self.L)
        self.assertEqual(Ledger(self.L.path).events, self.L.events)


class RegistryTests(Base):
    def test_fact_needs_dated_source(self):
        with self.assertRaises(Invalid):
            registry.add(self.L, "source", {"url": "https://x", "title": "t", "publisher": "p", "kind": "news",
                                            "summary": "s"}, T0)  # no published date
        src = source(self.L)
        body = thesis_body(src, tri=triage(self.L))
        body["causal_chain"][0]["evidence"] = []
        with self.assertRaises(Invalid):
            registry.add(self.L, "thesis", body, T0)
        body["causal_chain"][0]["evidence"] = ["E-9999"]
        with self.assertRaises(Invalid):
            registry.add(self.L, "thesis", body, T0)

    def test_thesis_requires_scenarios_and_falsifiers(self):
        src, tri = source(self.L), triage(self.L)
        for mutate in (lambda b: b["scenarios"]["bull"].update(prob=0.5),
                       lambda b: b["scenarios"]["base"].pop("prob_basis"),
                       lambda b: b["scenarios"]["base"].update(prob_basis={"type": "base_rate", "reference_class": "x"}),
                       lambda b: b.update(triage=None),
                       lambda b: b.pop("invalidation"),
                       lambda b: b.pop("leading_indicators"),
                       lambda b: b.pop("market_expectation"),
                       lambda b: b.update(horizon_months=60),
                       lambda b: b.update(next_review="2026-12-31")):
            body = thesis_body(src, tri=tri)
            mutate(body)
            with self.assertRaises(Invalid):
                registry.add(self.L, "thesis", body, T0)

    def test_activation_gates(self):
        src = source(self.L)
        tid = registry.add(self.L, "thesis", thesis_body(src, tri=triage(self.L)), T0)["id"]
        with self.assertRaises(Invalid):  # no review
            registry.set_status(self.L, tid, "active", "r", T0)
        registry.add(self.L, "review", review_body(tid, "revise"), T0)
        with self.assertRaises(Invalid):  # review did not pass
            registry.set_status(self.L, tid, "active", "r", T0)
        registry.add(self.L, "review", review_body(tid), T0)
        with self.assertRaises(Invalid):  # no falsifiable prediction
            registry.set_status(self.L, tid, "active", "r", T0)
        registry.add(self.L, "prediction", pred_body(tid), T0)
        registry.set_status(self.L, tid, "active", "r", T0)
        self.assertEqual(State(self.L).theses[tid]["status"], "active")

    def test_revision_is_versioned_and_needs_fresh_review(self):
        tid = self.active_thesis()
        registry.set_status(self.L, tid, "watch", "valuation ran", T0)
        registry.revise_thesis(self.L, tid, {"summary": "updated view"}, "new 10-Q", T0)
        th = State(self.L).theses[tid]
        self.assertEqual((th["version"], th["summary"]), (2, "updated view"))
        self.assertEqual(self.L.of("thesis")[0]["body"]["summary"], "s")  # v1 untouched
        with self.assertRaises(Invalid):  # the old review does not cover v2
            registry.set_status(self.L, tid, "active", "r", T0)

    def test_invalidated_needs_failure_reason_and_is_terminal(self):
        tid = self.active_thesis()
        with self.assertRaises(Invalid):
            registry.set_status(self.L, tid, "invalidated", "r", T0)
        registry.set_status(self.L, tid, "invalidated", "r", T0, "competition")
        with self.assertRaises(Invalid):
            registry.set_status(self.L, tid, "active", "r", T0)

    def test_triage_scoring_rules(self):
        src = source(self.L)
        sig = lambda: registry.add(self.L, "signal", {"title": "t", "industry": "i", "observation": "o",
                                                      "why_it_matters": "w", "evidence": [src], "next_step": "research"}, T0)["id"]
        a, b = sig(), sig()
        sc = lambda n: {k: {"score": n, "why": "w"} for k in registry.TRIAGE_CRITERIA}
        with self.assertRaises(Invalid):  # every criterion needs a score and a reason
            registry.add(self.L, "triage", {"candidates": [{"ref": a, "scores": {"gap_size": {"score": 5, "why": "w"}}}],
                                            "selected": a, "reason": "r"}, T0)
        with self.assertRaises(Invalid):  # cannot pick a lower-scored idea without saying why
            registry.add(self.L, "triage", {"candidates": [{"ref": a, "scores": sc(2)}, {"ref": b, "scores": sc(4)}],
                                            "selected": a, "reason": "r"}, T0)
        with self.assertRaises(Invalid):  # top-scored but below the bar
            registry.add(self.L, "triage", {"candidates": [{"ref": a, "scores": sc(3)}], "selected": a, "reason": "r"}, T0)
        g = registry.add(self.L, "triage", {"candidates": [{"ref": a, "scores": sc(2)}, {"ref": b, "scores": sc(4)}],
                                            "selected": None, "reason": "nothing clears the bar"}, T0)["id"]
        self.assertEqual(State(self.L).triages[g]["candidates"][1]["total"], 4.0)
        with self.assertRaises(Invalid):  # a triage that selected nothing cannot back a thesis
            registry.add(self.L, "thesis", thesis_body(src, tri=g), T0)

    def test_binary_prediction_needs_probability_basis(self):
        body = pred_body()
        body.pop("prob_basis")
        with self.assertRaises(Invalid):
            registry.add(self.L, "prediction", body, T0)
        registry.add(self.L, "prediction", dict(pred_body(), prob_basis=BASE), T0)
        stats = evaluate.predictions_by_category(State(self.L))
        self.assertIn("basis:base_rate", stats)

    def test_predictions_are_write_once(self):
        src = source(self.L)
        pid = registry.add(self.L, "prediction", pred_body(), T0)["id"]
        with self.assertRaises(Invalid):  # deadline must be in the future
            registry.add(self.L, "prediction", dict(pred_body(), resolve_by=T0), T0)
        with self.assertRaises(Invalid):  # needs evidence
            registry.add(self.L, "resolution", {"prediction": pid, "outcome": True, "note": "n"}, T0)
        registry.add(self.L, "resolution", {"prediction": pid, "outcome": True, "source": src, "note": "n"}, T0)
        with self.assertRaises(Invalid):
            registry.add(self.L, "resolution", {"prediction": pid, "outcome": False, "source": src, "note": "n"}, T0)


RATIONALE = "Thesis T-0001 passed skeptic review; base case +25% vs bear -35%; best use of cash."


class PortfolioTests(Base):
    def setUp(self):
        super().setUp()
        portfolio.init(self.L, T0)

    def test_fill_at_next_open_with_costs(self):
        tid = self.active_thesis()
        portfolio.settle(self.L, feed(), at(DAYS[0]))  # baseline NAV on day 0
        portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, RATIONALE, at(DAYS[0]))
        portfolio.settle(self.L, feed(), at(DAYS[1]))
        book = portfolio.Book(self.L)
        f = book.fills[0]
        self.assertEqual(f["date"], DAYS[1])  # not the decision day
        self.assertAlmostEqual(f["price"], 51.0 * (1 + config.SLIPPAGE), places=4)  # day-1 OPEN, not close
        self.assertEqual(f["shares"], 195)  # floor(10,000 / (51.051 + 0.005))
        self.assertAlmostEqual(f["fees"], 1.0)  # minimum commission
        self.assertAlmostEqual(book.cash, 100_000 - 195 * 51.051 - 1.0, delta=0.01)
        nav = book.last_nav
        self.assertAlmostEqual(nav["nav"], book.cash + 195 * 52.0, places=2)
        self.assertEqual(portfolio.settle(self.L, feed(), at(DAYS[1])), [])  # idempotent

    def test_premarket_decision_fills_same_day_open(self):
        tid = self.active_thesis()
        portfolio.settle(self.L, feed(), at(DAYS[0]))
        portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, RATIONALE, at(DAYS[1], 8))
        portfolio.settle(self.L, feed(), at(DAYS[1]))
        self.assertEqual(portfolio.Book(self.L).fills[0]["date"], DAYS[1])

    def test_order_rules(self):
        src = source(self.L)
        cand = registry.add(self.L, "thesis", thesis_body(src, tri=triage(self.L)), T0)["id"]
        with self.assertRaises(Invalid):  # not skeptic-reviewed
            portfolio.place_order(self.L, "buy", "ACME", 0.10, cand, RATIONALE, at(T0))
        tid = self.active_thesis()
        with self.assertRaises(Invalid):  # above the 15% cap
            portfolio.place_order(self.L, "buy", "ACME", 0.16, tid, RATIONALE, at(T0))
        with self.assertRaises(Invalid):  # no rationale
            portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, "because", at(T0))
        with self.assertRaises(Invalid):  # thesis is about another ticker
            portfolio.place_order(self.L, "buy", "OTHER", 0.10, tid, RATIONALE, at(T0))
        with self.assertRaises(Invalid):  # cannot sell what is not held (no shorting)
            portfolio.place_order(self.L, "exit", "ACME", 0, tid, RATIONALE, at(T0))
        portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, RATIONALE, at(T0))
        with self.assertRaises(Invalid):  # duplicate pending
            portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, RATIONALE, at(T0))

    def test_max_ten_positions(self):
        tids = [self.active_thesis(f"N{i}") for i in range(11)]
        for i in range(10):
            portfolio.place_order(self.L, "buy", f"N{i}", 0.05, tids[i], RATIONALE, at(T0))
        with self.assertRaises(Invalid):
            portfolio.place_order(self.L, "buy", "N10", 0.05, tids[10], RATIONALE, at(T0))
        portfolio.settle(self.L, feed(), at(DAYS[1]))
        self.assertEqual(len(portfolio.Book(self.L).positions), 10)

    def test_exit_and_halt_and_expiry(self):
        tid = self.active_thesis()
        portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, RATIONALE, at(DAYS[0]))
        portfolio.settle(self.L, feed(), at(DAYS[1]))
        portfolio.place_order(self.L, "exit", "ACME", 0, tid, RATIONALE, at(DAYS[1]))
        halted = feed({"ACME": [DAYS[2]]})
        portfolio.settle(self.L, halted, at(DAYS[2]))
        self.assertIn("ACME", portfolio.Book(self.L).positions)  # no print, no fill
        portfolio.settle(self.L, halted, at(DAYS[3]))
        book = portfolio.Book(self.L)
        self.assertEqual(book.positions, {})
        sell = book.fills[-1]
        self.assertAlmostEqual(sell["price"], 53.0 * (1 - config.SLIPPAGE), places=4)
        self.assertAlmostEqual(book.last_nav["nav"], book.cash, places=2)
        # an order that can never fill expires
        tid2 = self.active_thesis("GONE", DAYS[3])
        portfolio.place_order(self.L, "buy", "GONE", 0.05, tid2, RATIONALE, at(DAYS[3]))
        portfolio.settle(self.L, feed({"GONE": DAYS}), at(DAYS[9]))
        self.assertEqual(portfolio.Book(self.L).orders["O-0003"]["state"], "expired")

    def test_no_leverage(self):
        tids = [self.active_thesis(f"N{i}") for i in range(8)]
        for i in range(8):  # 8 x 15% = 120% requested
            portfolio.place_order(self.L, "buy", f"N{i}", 0.15, tids[i], RATIONALE, at(T0))
        portfolio.settle(self.L, feed(), at(DAYS[1]))
        book = portfolio.Book(self.L)
        self.assertGreaterEqual(book.cash, 0)
        self.assertLess(len(book.positions), 8)

    def test_dividend_rebasing_keeps_value_continuous(self):
        tid = self.active_thesis()
        portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, RATIONALE, at(DAYS[0]))
        portfolio.settle(self.L, feed(), at(DAYS[3]))
        before = portfolio.Book(self.L).last_nav
        # the data vendor now rescales all pre-dividend adjusted prices by 0.98
        div = {"sym": "ACME", "ex": DAYS[5], "factor": 0.98}
        portfolio.settle(self.L, feed(dividend=div), at(DAYS[4]))
        after = portfolio.Book(self.L).last_nav
        shares = before["positions"]["ACME"]["shares_equiv"]
        self.assertAlmostEqual(after["nav"] - before["nav"], shares * 1.0, places=1)  # +$1/share, no jump
        portfolio.settle(self.L, feed(dividend=div), at(DAYS[6]))
        nav6 = portfolio.Book(self.L).last_nav  # past the ex-date: holder earned the 2% dividend
        self.assertAlmostEqual(nav6["positions"]["ACME"]["value"], shares * 57.0 / 0.98, delta=1.0)

    def test_dividend_applied_late_by_the_vendor_is_not_lost(self):
        tid = self.active_thesis()
        portfolio.place_order(self.L, "buy", "ACME", 0.10, tid, RATIONALE, at(DAYS[0]))
        portfolio.settle(self.L, feed(), at(DAYS[3]))
        shares = portfolio.Book(self.L).last_nav["positions"]["ACME"]["shares_equiv"]
        late = {"sym": "ACME", "ex": DAYS[5], "factor": 0.98, "known": DAYS[6]}  # history re-based a day after the ex-date
        for d in DAYS[4:9]:  # one settlement per evening, as in production
            portfolio.settle(self.L, feed(dividend=late), at(d))
        value = portfolio.Book(self.L).last_nav["positions"]["ACME"]["value"]
        self.assertAlmostEqual(value, shares * 59.0 / 0.98, delta=1.0)


class EvaluationTests(Base):
    def test_brier_and_calibration(self):
        src = source(self.L)
        for prob, outcome in ((0.9, True), (0.9, True), (0.7, False), (0.3, False)):
            pid = registry.add(self.L, "prediction", pred_body(prob=prob), T0)["id"]
            registry.add(self.L, "resolution", {"prediction": pid, "outcome": outcome, "source": src, "note": "n"}, T0)
        registry.add(self.L, "prediction", {
            "category": "earnings", "statement": "FY26 EPS", "kind": "numeric", "estimate": 2.0, "low": 1.6,
            "high": 2.4, "unit": "USD", "resolve_by": "2027-03-01", "resolution_source": "10-K"}, T0)
        registry.add(self.L, "resolution", {"prediction": "P-0005", "actual": 2.5, "source": src, "note": "n"}, T0)
        s = evaluate.predictions_by_category(State(self.L))["earnings"]
        self.assertAlmostEqual(s["brier"], (0.01 + 0.01 + 0.49 + 0.09) / 4)
        self.assertEqual(s["hit_rate"], 0.75)
        self.assertEqual(s["median_abs_pct_error"], 0.2)
        self.assertEqual(s["interval80_coverage"], 0.0)

    def test_end_to_end_scorecard(self):
        portfolio.init(self.L, T0)
        src = source(self.L)
        tid = registry.add(self.L, "thesis", thesis_body(src, tri=triage(self.L)), T0)["id"]
        registry.add(self.L, "prediction", pred_body(tid), T0)
        registry.add(self.L, "review", review_body(tid), T0)
        registry.set_status(self.L, tid, "active", "passed", T0)
        portfolio.place_order(self.L, "buy", "ACME", 0.15, tid, RATIONALE, at(DAYS[0]))
        portfolio.settle(self.L, feed(), at(DAYS[5]))
        registry.add(self.L, "checkin", {"thesis": tid, "logic": "intact", "expectation_change": "none",
                                         "note": "on track", "next_review": "2026-02-01"}, DAYS[5])
        portfolio.place_order(self.L, "exit", "ACME", 0, tid, RATIONALE, at(DAYS[5]))
        portfolio.settle(self.L, feed(), at(DAYS[9]))
        sc = evaluate.scorecard(State(self.L), portfolio.Book(self.L))
        pos = sc["positions"][0]
        self.assertGreater(pos["return"], 0.08)       # bought 51, sold 56
        self.assertAlmostEqual(pos["excess_vs_market"], pos["return"])  # benchmark flat
        self.assertAlmostEqual(pos["excess_vs_industry"], pos["return"])
        self.assertEqual(sc["portfolio"]["benchmark_return"], 0.0)
        self.assertGreater(sc["portfolio"]["excess_return"], 0.01)
        self.assertEqual(sc["stability"]["short_round_trips_under_60d"], 1)
        self.assertGreater(sc["portfolio"]["fees"], 0)
        self.assertEqual(self.L.verify(), [])
        from fund import cli
        self.assertIn("Agentic Equity Fund", cli.render(self.L))


class ModelTest(unittest.TestCase):
    def test_implied_return_recovers_the_discount_rate(self):
        from fund import model
        m = {"start": {"label": "FQ4-26", "fiscal_q": 4, "fiscal_year": 2026, "lines": {"a": 10.0}, "cogs": 5.0, "opex": 2.0,
                       "da": 1.0, "receivables": 0.0, "net_cash": 0.0, "shares": 1.0},
             "params": {"tax_rate": 0.2, "dso_days": 0, "cash_yield": 0.0, "discount_rate": 0.11, "terminal_fcf_multiple": 12},
             "scenarios": {"only": {"prob": 1.0, "phases": [{"quarters": 12, "lines": {"a": {"volume": 0.01, "price": 0}}, "capex": 1.0}]}}}
        price = model.run_all(m)["_expected"]["value_per_share"]
        self.assertAlmostEqual(model.implied_return(m, price), 0.11, places=6)
        self.assertLess(model.implied_return(m, price * 1.3), 0.11)
        self.assertIsNone(model.implied_return(m, 1e9))

    def test_passed_ideas_measure_from_first_triage_and_list_failures(self):
        class St:
            theses = {}
            signals = {"S-1": {"tickers": ["ACME"]}, "S-2": {"tickers": ["GONE"]}}
            triages = {"G-1": {"id": "G-1", "date": "2026-01-10", "candidates": [{"ref": "S-1", "total": 3.0}, {"ref": "S-2", "total": 2.0}]},
                       "G-2": {"id": "G-2", "date": "2026-01-14", "candidates": [{"ref": "S-1", "total": 3.4}]}}

        def bars(sym, start, end):
            if sym == "GONE":
                raise RuntimeError("no data")
            px = {"ACME": (50, 60), "SPY": (100, 110)}[sym]
            return {"2026-01-09": {"adj_close": px[0]}, "2026-01-16": {"adj_close": px[1]}}
        out = evaluate.passed_ideas(St, bars, "2026-01-16")
        self.assertEqual(out["no_price"], ["GONE"])
        self.assertEqual((out["n"], out["rows"][0]["from_close"], out["rows"][0]["excess"]), (1, "2026-01-09", 0.1))

    def test_driver_model_arithmetic(self):
        from fund import model
        ph = lambda n, price: {"quarters": n, "lines": {"A": {"volume": 0.0, "price": price}}, "capex": 1.0}
        m = {"start": {"label": "Q4", "fiscal_q": 4, "fiscal_year": 2026, "lines": {"A": 100.0}, "cogs": 40.0, "opex": 10.0,
                       "da": 5.0, "receivables": 0.0, "net_cash": 0.0, "shares": 10.0},
             "params": {"tax_rate": 0.2, "dso_days": 0, "cash_yield": 0.0, "discount_rate": 0.0, "terminal_fcf_multiple": 0},
             "scenarios": {"up": {"prob": 0.5, "phases": [ph(4, 0.0)]},
                           "down": {"prob": 0.5, "price_floor": {"A": 0.8}, "phases": [ph(4, -0.5)]}}}
        r = model.run_all(m)
        y = r["up"]["years"][2027]
        self.assertAlmostEqual(y["revenue"], 400.0)
        self.assertAlmostEqual(y["net_income"], 4 * (100 - 40 - 10) * 0.8)
        self.assertAlmostEqual(y["fcf"], 4 * (40 + 5 - 1))
        self.assertAlmostEqual(r["up"]["value_per_share"], 4 * 44 / 10)       # no discounting, no terminal value
        self.assertAlmostEqual(r["down"]["quarters"][-1]["revenue"], 80.0)   # price floor at 80% of peak binds
        self.assertAlmostEqual(r["_expected"]["years"][2027]["revenue"], (400 + 320) / 2)
        m["scenarios"]["up"]["prob"] = 0.6
        with self.assertRaises(ValueError):
            model.run_all(m)

    def test_model_does_not_count_cash_twice(self):
        # A business earning a constant amount, valued as a perpetuity, must be worth income / rate.
        # Interest on accumulated cash (already valued as paid out) or a terminal value on cash flow
        # above net income would push the value higher.
        from fund import model
        m = {"start": {"label": "Q4", "fiscal_q": 4, "fiscal_year": 2026, "lines": {"A": 100.0}, "cogs": 40.0, "opex": 10.0,
                       "da": 5.0, "receivables": 0.0, "net_cash": 0.0, "shares": 1.0},
             "params": {"tax_rate": 0.2, "dso_days": 0, "cash_yield": 0.05, "discount_rate": 0.10, "terminal_fcf_multiple": 10},
             "scenarios": {"flat": {"prob": 1.0, "phases": [{"quarters": 20, "lines": {"A": {"volume": 0.0, "price": 0.0}},
                                                             "capex": 5.0}]}}}
        r = model.run(m, "flat")
        self.assertAlmostEqual(r["quarters"][-1]["net_income"], 40.0)          # no interest on retained cash
        self.assertLess(abs(r["value_per_share"] / 1600.0 - 1), 0.05)          # 160 a year / 10%
        m["scenarios"]["flat"]["phases"][0]["capex"] = 0.0                      # cash flow now above net income
        r2 = model.run(m, "flat")
        tv = lambda o: o["value_per_share"] - o["value_ex_terminal"]
        self.assertAlmostEqual(tv(r2), tv(r))                                   # terminal value stays on net income

    def test_report_move_spans_the_release_and_never_guesses(self):
        from fund import sec
        b = {d: {"adj_close": c} for d, c in {"2026-10-28": 100.0, "2026-10-29": 101.0, "2026-10-30": 85.0}.items()}
        self.assertAlmostEqual(sec.report_move(b, "2026-10-29"), -0.15)        # close before to close after
        self.assertIsNone(sec.report_move(b, "2026-10-30"))                     # no session after it yet

    def test_screen_check_leaves_failed_lookups_unknown(self):
        from unittest import mock
        from fund import sec
        with mock.patch.object(sec, "company_facts", side_effect=OSError), mock.patch.object(sec, "filings", side_effect=OSError):
            r = sec._screen_check("XXXX", 1e9, 0.1)
        self.assertEqual(set(r.values()), {None})


if __name__ == "__main__":
    unittest.main()
