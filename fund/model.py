"""Driver-based forecast model: our own projection of revenue, profit and cash flow.

A model file (research/models/TICK.json) states a starting quarter taken from filings and, per
scenario, our own quarterly assumptions for each revenue line (volume growth, price change) and
for costs, capex and working capital. Everything else is arithmetic, so the same file always
gives the same forecast and every number can be traced to a stated assumption.

    start:      {label: "FQ4-26", fiscal_q: 4, fiscal_year: 2026, lines: {name: revenue}, cogs, opex,
                 da, receivables, net_cash, shares}
    params:     {tax_rate, dso_days, cash_yield, discount_rate, terminal_fcf_multiple}
    scenarios:  {name: {prob, phases: [{quarters: n, lines: {name: {volume, price}}, unit_cost,
                 opex_growth, capex, da_growth}], price_floor: {name: ratio_of_peak}}}
If start has `ppe` (net property, plant and equipment), depreciation is tied to investment: each quarter
da = ppe / life (life = start ppe / start da) and ppe += capex - da; COGS = cash cost (scales with volume and
unit_cost) + da, so heavier capex raises cost. Without `ppe` the legacy da_growth path is used.
Value is reported three ways: full (with terminal value), without terminal value, and with retained cash
credited at params.retained_cash_credit (cash a company keeps is not cash a shareholder receives).
The terminal cash flow is capped at net income (capex cannot stay below depreciation forever).
Units are whatever the file uses (USD billion); rates are per quarter as decimals.
"""
import json


def run(model: dict, scenario: str) -> dict:
    s0, pr, sc = model["start"], model["params"], model["scenarios"][scenario]
    lines = dict(s0["lines"])
    price_idx = {k: 1.0 for k in lines}
    peak = dict(price_idx)
    cogs, opex, da = s0["cogs"], s0["opex"], s0["da"]
    ppe = s0.get("ppe")
    life = ppe / da if ppe else None
    cash_cogs = cogs - da if ppe else None
    ar, cash, shares = s0["receivables"], s0["net_cash"], s0["shares"]
    fq, fy = s0["fiscal_q"], s0["fiscal_year"]
    quarters = []
    for ph in sc["phases"]:
        for _ in range(ph["quarters"]):
            fq = fq % 4 + 1
            fy += fq == 1
            prev_rev = sum(lines.values())
            vol_w = 0.0
            for k, d in ph["lines"].items():
                p = price_idx[k] * (1 + d["price"])
                floor = sc.get("price_floor", {}).get(k)
                if floor is not None:
                    p = max(p, floor * peak[k])
                step = p / price_idx[k]
                vol_w += lines[k] / prev_rev * d["volume"]
                lines[k] *= (1 + d["volume"]) * step
                price_idx[k] = p
                peak[k] = max(peak[k], p)
            rev = sum(lines.values())
            opex *= 1 + ph.get("opex_growth", 0.0)
            if ppe:
                da = ppe / life
                ppe += ph["capex"] - da
                cash_cogs *= (1 + vol_w) * (1 + ph.get("unit_cost", 0.0))
                cogs = cash_cogs + da
            else:
                cogs *= (1 + vol_w) * (1 + ph.get("unit_cost", 0.0))
                da *= 1 + ph.get("da_growth", 0.0)
            # Free cash flow is valued as if paid out each quarter, so interest is earned only on the
            # starting net cash. Earning it on accumulated cash as well would count that cash twice.
            interest = max(s0["net_cash"], 0) * pr["cash_yield"] / 4
            pretax = rev - cogs - opex + interest
            ni = pretax * (1 - pr["tax_rate"]) if pretax > 0 else pretax
            new_ar = rev * pr["dso_days"] / 91
            fcf = ni + da - ph["capex"] - (new_ar - ar)
            ar, cash = new_ar, cash + fcf
            quarters.append({"q": f"FQ{fq}-{fy % 100:02d}", "fy": fy, "revenue": rev, "lines": dict(lines),
                             "price_idx": dict(price_idx), "gross_profit": rev - cogs, "gross_margin": (rev - cogs) / rev,
                             "net_income": ni, "eps": ni / shares, "fcf": fcf, "capex": ph["capex"], "net_cash": cash})
    years = {}
    for q in quarters:
        y = years.setdefault(q["fy"], {"n": 0, "revenue": 0.0, "gross_profit": 0.0, "net_income": 0.0, "eps": 0.0, "fcf": 0.0})
        y["n"] += 1
        for k in ("revenue", "gross_profit", "net_income", "eps", "fcf"):
            y[k] += q[k]
    years = {y: dict(v, gross_margin=v["gross_profit"] / v["revenue"]) for y, v in years.items() if v["n"] == 4}
    # value per share: starting net cash + discounted FCF + discounted terminal value
    r, pv = pr["discount_rate"], 0.0
    for i, q in enumerate(quarters, 1):
        pv += q["fcf"] / (1 + r) ** (i / 4)
    # terminal value on the LAST QUARTER annualised, so a still-falling year is not capitalised at its average
    # never capitalise cash flow above net income: the excess is depreciation not being reinvested
    term_fcf = min(quarters[-1]["fcf"], quarters[-1]["net_income"])
    tv = max(term_fcf * 4, 0) * pr["terminal_fcf_multiple"] / (1 + r) ** (len(quarters) / 4)
    credit = pr.get("retained_cash_credit", 1.0)
    value = (s0["net_cash"] + pv + tv) / shares
    cum = sum(q["fcf"] for q in quarters)
    return {"cum_fcf_per_share": cum / shares, "value_ex_terminal": (s0["net_cash"] + pv) / shares,
            "value_cash_haircut": (s0["net_cash"] + credit * pv + tv) / shares, "scenario": scenario, "prob": sc.get("prob"), "quarters": quarters, "years": years,
            "value_per_share": value, "terminal_share_of_value": tv / (s0["net_cash"] + pv + tv)}


def run_all(model: dict) -> dict:
    out = {name: run(model, name) for name in model["scenarios"]}
    probs = [o["prob"] for o in out.values()]
    if all(p is not None for p in probs):
        if abs(sum(probs) - 1) > 1e-6:
            raise ValueError("scenario probabilities must sum to 1")
        uneven = len({len(o["quarters"]) for o in out.values()}) > 1
        out["_expected"] = {k: sum(o["prob"] * o[k] for o in out.values())
                            for k in ("value_per_share", "value_ex_terminal", "value_cash_haircut")}
        if uneven:
            out["_expected"]["warning"] = "scenarios cover different numbers of quarters; values are not comparable"
        yrs = set.intersection(*(set(o["years"]) for o in out.values() if "years" in o))
        out["_expected"]["years"] = {y: {k: sum(o["prob"] * o["years"][y][k] for n, o in out.items() if n != "_expected")
                                         for k in ("revenue", "net_income", "eps", "fcf")} for y in sorted(yrs)}
    return out


def implied_return(model: dict, price: float, lo=-0.5, hi=1.0) -> float | None:
    """Yearly return at which the probability-weighted value equals the price (terminal multiple held fixed).

    A value below the price at a 10% hurdle is not the same as 'worse than cash'; this number can be compared
    with the Treasury yield. None if no rate in [lo, hi] fits."""
    def gap(r):
        m = dict(model, params=dict(model["params"], discount_rate=r))
        return run_all(m)["_expected"]["value_per_share"] - price
    if gap(lo) < 0 or gap(hi) > 0:
        return None
    for _ in range(50):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if gap(mid) > 0 else (lo, mid)
    return (lo + hi) / 2


def load(path: str) -> dict:
    with open(path) as f:
        return json.load(f)


def table(model: dict) -> str:
    res = run_all(model)
    rows = [f"{model.get('ticker', '')} model - start {model['start']['label']} (units: {model.get('units', 'USD billion')})"]
    for name, o in res.items():
        if name == "_expected":
            continue
        rows.append(f"\n[{name}] prob {o['prob']}  value/share {o['value_per_share']:.0f}  "
                    f"[no terminal value {o['value_ex_terminal']:.0f}; retained cash haircut {o['value_cash_haircut']:.0f}]  "
                    f"(terminal value = {o['terminal_share_of_value']:.0%} of it; FCF over the forecast = {o['cum_fcf_per_share']:.0f}/share)")
        rows.append("  quarter   revenue  gross%   EPS     FCF   " + "  ".join(f"{k}_px" for k in o["quarters"][0]["price_idx"]))
        for q in o["quarters"]:
            rows.append(f"  {q['q']:8} {q['revenue']:7.1f}  {q['gross_margin']:6.1%} {q['eps']:6.2f} {q['fcf']:7.1f}   "
                        + "  ".join(f"{v:6.2f}" for v in q["price_idx"].values()))
        for y, v in o["years"].items():
            rows.append(f"  FY{y}: revenue {v['revenue']:.1f}  gross margin {v['gross_margin']:.1%}  "
                        f"net income {v['net_income']:.1f}  EPS {v['eps']:.2f}  FCF {v['fcf']:.1f}")
    if "_expected" in res:
        e = res["_expected"]
        rows.append(f"\n[probability-weighted] value/share {e['value_per_share']:.0f}  "
                    f"[no terminal value {e['value_ex_terminal']:.0f}; retained cash haircut {e['value_cash_haircut']:.0f}]")
        if e.get("warning"):
            rows.append("  WARNING: " + e["warning"])
        for y, v in e["years"].items():
            rows.append(f"  FY{y}: revenue {v['revenue']:.1f}  net income {v['net_income']:.1f}  EPS {v['eps']:.2f}  FCF {v['fcf']:.1f}")
    return "\n".join(rows)
