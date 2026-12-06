"""Research registry: validation rules and current state derived from the ledger.

The validators encode the research standards mechanically:
- a fact without a dated source cannot be registered;
- a thesis must state the market's expectation, three scenarios, leading
  indicators, catalysts and invalidation conditions;
- a thesis cannot become investable without an independent red-team review;
- predictions and their resolutions are write-once.
"""
import datetime as dt
import re

from . import config

SOURCE_KINDS = {"filing", "transcript", "company", "official_data", "industry_body", "academic",
                "news", "broker_research", "market_data", "other"}
CLAIM_TYPES = {"fact", "inference", "assumption", "unknown"}
PRED_CATEGORIES = {"industry_trend", "earnings", "stock_relative", "event", "other"}
THESIS_STATUS = {"candidate", "watch", "active", "rejected", "invalidated", "realized", "closed"}
TRANSITIONS = {
    "candidate": {"watch", "active", "rejected"},
    "watch": {"candidate", "active", "rejected"},
    "active": {"watch", "invalidated", "realized", "closed"},
}
FAILURE_REASONS = {
    "demand_misjudged", "supply_misjudged", "timing_wrong", "competition", "policy",
    "already_priced_in", "execution_or_governance", "data_or_analysis_error",
    "exogenous_shock", "other",
}
TRADE_ACTIONS = {"buy", "add", "reduce", "exit"}
NON_TRADE_ACTIONS = {"watch", "research", "hold", "no_action"}
NOTE_KINDS = {"industry", "company", "daily", "weekly", "monthly", "resource", "worldview"}
RUN_KINDS = {"daily", "weekly", "monthly", "adhoc"}
LOGIC_STATES = {"intact", "strengthened", "weakened", "broken"}

# Triage: how a candidate is chosen for a deep dive. Scores are 1-5, each with a written reason.
TRIAGE_CRITERIA = {
    "gap_size": 0.30,         # how large the difference between our view and the price-implied view could be
    "edge": 0.25,             # can OUR OWN work (models, base rates, reading primary documents) produce a differentiated,
                              # checkable view BEFORE the data is published? "Wait for the print" is never a reason for a low score
    "verifiability": 0.20,    # can the key claims be checked against primary data we can actually reach
    "time_to_evidence": 0.10, # how soon dated, observable evidence arrives (5 = within 3 months)
    "downside": 0.15,         # 5 = limited loss if wrong (balance sheet, valuation support), 1 = fragile
}
BASIS_TYPES = {"base_rate", "judgment"}


class Invalid(Exception):
    pass


def _need(body, *keys):
    missing = [k for k in keys if body.get(k) in (None, "", [], {})]
    if missing:
        raise Invalid(f"missing required field(s): {', '.join(missing)}")


def _date(s, field, allow_month=False):
    pat = r"\d{4}-\d{2}(-\d{2})?" if allow_month else r"\d{4}-\d{2}-\d{2}"
    if not isinstance(s, str) or not re.fullmatch(pat, s):
        raise Invalid(f"{field} must be an ISO date, got {s!r}")
    if len(s) == 10:
        dt.date.fromisoformat(s)


def _review_date(s, today):
    _date(s, "next_review")
    limit = (dt.date.fromisoformat(today) + dt.timedelta(days=config.REVIEW_MAX_GAP_DAYS)).isoformat()
    if not today < s <= limit:
        raise Invalid(f"next_review must be after today and within {config.REVIEW_MAX_GAP_DAYS} days")


def _basis(b, st, field):
    """A probability must say what it rests on: a reference class with a frequency, or plain judgment."""
    pb = b.get("prob_basis")
    if not isinstance(pb, dict) or pb.get("type") not in BASIS_TYPES:
        raise Invalid(f"{field}: prob_basis.type must be one of {sorted(BASIS_TYPES)}")
    if pb["type"] == "base_rate":
        _need(pb, "reference_class", "frequency", "adjustment")
        if not isinstance(pb["frequency"], (int, float)) or not 0 <= pb["frequency"] <= 1:
            raise Invalid(f"{field}: prob_basis.frequency must be a number between 0 and 1")
        if not pb.get("evidence") and not pb.get("computed_from"):
            raise Invalid(f"{field}: a base rate needs evidence ids or computed_from (how it was computed)")
        _refs(st, pb.get("evidence"), f"{field}.prob_basis.evidence")
    else:
        _need(pb, "why_no_base_rate")


def triage_total(scores: dict) -> float:
    return round(sum(TRIAGE_CRITERIA[k] * scores[k]["score"] for k in TRIAGE_CRITERIA), 2)


def _refs(state, ids, field, prefix="E"):
    known = {"E": state.sources, "T": state.theses, "P": state.predictions}[prefix]
    for i in ids or []:
        if i not in known:
            raise Invalid(f"{field}: unknown reference {i}")


# -- validators -------------------------------------------------------------
def v_source(b, st, today):
    _need(b, "url", "title", "publisher", "published", "kind", "summary")
    _date(b["published"], "published", allow_month=True)
    if b["published"] > today:
        raise Invalid("published date is in the future")
    if b["kind"] not in SOURCE_KINDS:
        raise Invalid(f"kind must be one of {sorted(SOURCE_KINDS)}")
    if not re.match(r"https?://", b["url"]):
        raise Invalid("url must be http(s)")


def v_signal(b, st, today):
    _need(b, "title", "industry", "observation", "why_it_matters", "evidence", "next_step")
    _refs(st, b["evidence"], "evidence")
    if b["next_step"] not in {"research", "monitor", "drop"}:
        raise Invalid("next_step must be research|monitor|drop")


def v_thesis(b, st, today, new=True):
    _need(b, "title", "ticker", "name", "industry", "benchmark", "horizon_months", "summary",
          "what_is_changing", "causal_chain", "market_expectation", "expectation_gap", "valuation",
          "fundamentals", "scenarios", "leading_indicators", "catalysts", "invalidation", "next_review")
    _review_date(b["next_review"], today)
    lo, hi = config.HORIZON_MONTHS
    if not lo <= b["horizon_months"] <= hi:
        raise Invalid(f"horizon_months must be within {lo}-{hi}")
    for i, c in enumerate(b["causal_chain"], 1):
        _need(c, "step", "type")
        if c["type"] not in CLAIM_TYPES:
            raise Invalid(f"causal_chain[{i}].type must be one of {sorted(CLAIM_TYPES)}")
        if c["type"] == "fact" and not c.get("evidence"):
            raise Invalid(f"causal_chain[{i}] is a fact without a source")
        _refs(st, c.get("evidence"), f"causal_chain[{i}].evidence")
    _need(b["market_expectation"], "description", "implied_assumptions", "repricing_trigger")
    _need(b["expectation_gap"], "my_view", "why_market_may_be_wrong")
    _need(b["valuation"], "method", "price_at_analysis", "price_date", "summary")
    _need(b["fundamentals"], "business_model", "moat", "earnings_elasticity", "financial_quality", "management")
    sc = b["scenarios"]
    if set(sc) != {"bull", "base", "bear"}:
        raise Invalid("scenarios must be exactly bull/base/bear")
    for k, s in sc.items():
        _need(s, "assumptions")
        if not isinstance(s.get("prob"), (int, float)) or not isinstance(s.get("return_pct"), (int, float)):
            raise Invalid(f"scenario {k} needs numeric prob and return_pct")
        _basis(s, st, f"scenario {k}")
    if abs(sum(s["prob"] for s in sc.values()) - 1) > 0.011:
        raise Invalid("scenario probabilities must sum to 1")
    if not sc["bull"]["return_pct"] >= sc["base"]["return_pct"] >= sc["bear"]["return_pct"]:
        raise Invalid("scenario returns must be ordered bull >= base >= bear")
    for i, li in enumerate(b["leading_indicators"], 1):
        _need(li, "name", "source", "confirms", "refutes")
    if new:  # a new thesis must come out of a recorded, scored triage that selected it
        tr = st.triages.get(b.get("triage"))
        if not tr:
            raise Invalid("thesis needs `triage`: the id (G-xxxx) of the triage record that selected this idea")
        if tr["selected"] is None:
            raise Invalid(f"{b['triage']} selected nothing; record a new triage")


def v_review(b, st, today):
    _need(b, "thesis", "reviewer", "verdict", "counterarguments", "strongest_bear_case")
    _refs(st, [b["thesis"]], "thesis", "T")
    if b["verdict"] not in {"pass", "revise", "reject"}:
        raise Invalid("verdict must be pass|revise|reject")
    if len(b["counterarguments"]) < 2:
        raise Invalid("a review must record at least 2 counterarguments")
    for i, c in enumerate(b["counterarguments"], 1):
        _need(c, "point", "severity", "response")
        if c["severity"] not in {"high", "medium", "low"}:
            raise Invalid(f"counterarguments[{i}].severity must be high|medium|low")
        _refs(st, c.get("evidence"), f"counterarguments[{i}].evidence")


def v_prediction(b, st, today):
    _need(b, "category", "statement", "kind", "resolve_by", "resolution_source")
    if b["category"] not in PRED_CATEGORIES:
        raise Invalid(f"category must be one of {sorted(PRED_CATEGORIES)}")
    _date(b["resolve_by"], "resolve_by")
    if b["resolve_by"] <= today:
        raise Invalid("resolve_by must be in the future")
    if b.get("thesis"):
        _refs(st, [b["thesis"]], "thesis", "T")
    if b.get("view") and not re.fullmatch(r"W-\d{2,}", str(b["view"])):
        raise Invalid("view must be a worldview belief id like W-01 (see research/worldview.md)")
    if b["kind"] == "binary":
        p = b.get("prob")
        if not isinstance(p, (int, float)) or not 0 < p < 1:
            raise Invalid("binary prediction needs 0 < prob < 1")
        _basis(b, st, "prediction")
    elif b["kind"] == "numeric":
        _need(b, "unit")
        for k in ("estimate", "low", "high"):
            if not isinstance(b.get(k), (int, float)):
                raise Invalid("numeric prediction needs estimate, low, high (80% interval)")
        if not b["low"] <= b["estimate"] <= b["high"]:
            raise Invalid("need low <= estimate <= high")
    else:
        raise Invalid("kind must be binary|numeric")


def v_resolution(b, st, today):
    _need(b, "prediction", "note")
    _refs(st, [b["prediction"]], "prediction", "P")
    p = st.predictions[b["prediction"]]
    if p.get("resolution"):
        raise Invalid(f"{b['prediction']} is already resolved; resolutions are write-once")
    if b.get("void"):
        return
    _need(b, "source")
    _refs(st, [b["source"]], "source")
    if p["kind"] == "binary" and not isinstance(b.get("outcome"), bool):
        raise Invalid("binary prediction resolves with outcome true/false")
    if p["kind"] == "numeric" and not isinstance(b.get("actual"), (int, float)):
        raise Invalid("numeric prediction resolves with a numeric actual")


def v_checkin(b, st, today):
    _need(b, "thesis", "logic", "expectation_change", "note", "next_review")
    _review_date(b["next_review"], today)
    _refs(st, [b["thesis"]], "thesis", "T")
    if b["logic"] not in LOGIC_STATES:
        raise Invalid(f"logic must be one of {sorted(LOGIC_STATES)}")
    _refs(st, b.get("evidence"), "evidence")


def v_triage(b, st, today):
    _need(b, "candidates", "reason")
    if "selected" not in b:
        raise Invalid("triage needs `selected` (a candidate ref, or null for 'nothing clears the bar')")
    refs = []
    for i, c in enumerate(b["candidates"], 1):
        _need(c, "ref", "scores")
        if c["ref"] not in st.signals and c["ref"] not in st.theses:
            raise Invalid(f"candidates[{i}].ref must be a registered signal or thesis id")
        if set(c["scores"]) != set(TRIAGE_CRITERIA):
            raise Invalid(f"candidates[{i}].scores must have exactly {sorted(TRIAGE_CRITERIA)}")
        for k, v in c["scores"].items():
            if not isinstance(v, dict) or v.get("score") not in (1, 2, 3, 4, 5) or not v.get("why"):
                raise Invalid(f"candidates[{i}].scores.{k} needs an integer score 1-5 and a `why`")
        refs.append(c["ref"])
    if len(set(refs)) != len(refs):
        raise Invalid("duplicate candidate refs")
    if b["selected"] is not None:
        if b["selected"] not in refs:
            raise Invalid("selected must be one of the candidates")
        totals = {c["ref"]: triage_total(c["scores"]) for c in b["candidates"]}
        if totals[b["selected"]] < max(totals.values()) and not b.get("override_reason"):
            raise Invalid("selected is not the top-scoring candidate; add override_reason or re-score")
        if totals[b["selected"]] < config.TRIAGE_MIN_SCORE and not b.get("override_reason"):
            raise Invalid(f"selected scores {totals[b['selected']]} < {config.TRIAGE_MIN_SCORE}: nothing clears the "
                          "bar - set selected to null, or add override_reason")


def v_lesson(b, st, today):
    _need(b, "title", "lesson", "derived_from", "applies_when", "tags")


def v_decision(b, st, today):
    _need(b, "action", "subject", "rationale")
    if b["action"] not in NON_TRADE_ACTIONS:
        raise Invalid(f"action must be one of {sorted(NON_TRADE_ACTIONS)}; trades go through `fund order`")


def v_note(b, st, today):
    _need(b, "kind", "subject", "path", "summary", "sha256")
    if b["kind"] not in NOTE_KINDS:
        raise Invalid(f"kind must be one of {sorted(NOTE_KINDS)}")


VALIDATORS = {"source": v_source, "signal": v_signal, "thesis": v_thesis, "review": v_review,
              "prediction": v_prediction, "resolution": v_resolution, "checkin": v_checkin,
              "lesson": v_lesson, "decision": v_decision, "note": v_note, "triage": v_triage}


# -- state --------------------------------------------------------------------
class State:
    """Current view of the registry, rebuilt by replaying the ledger."""

    def __init__(self, ledger):
        self.sources, self.signals, self.theses = {}, {}, {}
        self.predictions, self.lessons = {}, {}
        self.decisions, self.notes, self.runs = [], [], []
        self.triages = {}
        for e in ledger.events:
            t, b = e["type"], e["body"]
            if t == "source":
                self.sources[e["id"]] = dict(b, id=e["id"], accessed=e["date"])
            elif t == "signal":
                self.signals[e["id"]] = dict(b, id=e["id"], date=e["date"])
            elif t == "thesis":
                self.theses[e["id"]] = dict(b, id=e["id"], created=e["date"], status="candidate",
                                            version=1, version_seq=e["seq"], reviews=[],
                                            checkins=[], status_log=[])
            elif t == "thesis_revision":
                th = self.theses[b["thesis"]]
                th.update(b["changes"])
                th["version"] += 1
                th["version_seq"] = e["seq"]
            elif t == "thesis_status":
                th = self.theses[b["thesis"]]
                th["status"] = b["status"]
                th["status_log"].append(dict(b, date=e["date"]))
            elif t == "review":
                self.theses[b["thesis"]]["reviews"].append(dict(b, id=e["id"], seq=e["seq"], date=e["date"]))
            elif t == "checkin":
                self.theses[b["thesis"]]["checkins"].append(dict(b, id=e["id"], date=e["date"]))
                self.theses[b["thesis"]]["next_review"] = b["next_review"]
            elif t == "prediction":
                self.predictions[e["id"]] = dict(b, id=e["id"], created=e["date"], resolution=None)
            elif t == "resolution":
                self.predictions[b["prediction"]]["resolution"] = dict(b, date=e["date"])
            elif t == "lesson":
                self.lessons[e["id"]] = dict(b, id=e["id"], date=e["date"])
            elif t == "decision":
                self.decisions.append(dict(b, id=e["id"], date=e["date"]))
            elif t == "triage":
                cands = [dict(c, total=triage_total(c["scores"])) for c in b["candidates"]]
                self.triages[e["id"]] = dict(b, candidates=cands, id=e["id"], date=e["date"])
            elif t == "note":
                self.notes.append(dict(b, id=e["id"], date=e["date"]))
            elif t in ("run_start", "run_end"):
                self.runs.append(dict(b, event=t, date=e["date"], ts=e["ts"]))

    @staticmethod
    def expected_return(thesis) -> float:
        return sum(s["prob"] * s["return_pct"] for s in thesis["scenarios"].values())


def add(ledger, etype: str, body: dict, today: str):
    if etype not in VALIDATORS:
        raise Invalid(f"unknown record type {etype}")
    VALIDATORS[etype](body, State(ledger), today)
    return ledger.append(etype, body, date=today)


def revise_thesis(ledger, tid: str, changes: dict, reason: str, today: str):
    st = State(ledger)
    if tid not in st.theses:
        raise Invalid(f"unknown thesis {tid}")
    th = st.theses[tid]
    if th["status"] not in ("candidate", "watch", "active"):
        raise Invalid(f"{tid} is {th['status']}; closed theses are not revised")
    if not reason:
        raise Invalid("a revision needs a reason")
    merged = {k: v for k, v in th.items()}
    merged.update(changes)
    v_thesis(merged, st, today, new=False)
    return ledger.append("thesis_revision", {"thesis": tid, "changes": changes, "reason": reason}, date=today)


def set_status(ledger, tid: str, status: str, reason: str, today: str, failure_reason=None):
    st = State(ledger)
    if tid not in st.theses:
        raise Invalid(f"unknown thesis {tid}")
    th = st.theses[tid]
    if status not in TRANSITIONS.get(th["status"], set()):
        raise Invalid(f"cannot move {tid} from {th['status']} to {status}")
    if not reason:
        raise Invalid("a status change needs a reason")
    if status == "active":
        passed = [r for r in th["reviews"] if r["verdict"] == "pass" and r["seq"] > th["version_seq"]]
        if not passed:
            raise Invalid(f"{tid} v{th['version']} has no passing red-team review of its current "
                          "version; record a review before activating")
        if not any(p.get("thesis") == tid for p in st.predictions.values()):
            raise Invalid(f"{tid} has no registered prediction; register at least one falsifiable "
                          "prediction before activating")
    if status == "invalidated":
        if failure_reason not in FAILURE_REASONS:
            raise Invalid(f"invalidated needs --failure-reason in {sorted(FAILURE_REASONS)}")
    body = {"thesis": tid, "status": status, "from": th["status"], "reason": reason}
    if failure_reason:
        body["failure_reason"] = failure_reason
    return ledger.append("thesis_status", body, date=today)
