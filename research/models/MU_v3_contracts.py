"""Micron v3: runs MU_v3.json and adds the value of strategic-customer-agreement price floors.
Run: PYTHONPATH=. python3 research/models/MU_v3_contracts.py     (USD billion)
Uplift per quarter = contracted volume x max(0, floor price - scenario price) x (1 - tax). It stops when the contracts do
and is never capitalised in the terminal value."""
import json, sys
from fund import model
m = json.load(open("research/models/MU_v3.json"))
COST = 1 - 0.867                       # FQ1-27 cost per $ of revenue (fact, 10-Q)
RPO = [43, 35, 30, 25, 18, 12, 9]      # floor-priced obligations $172B by year; year 1 ~1/4 and 7-year life are facts, the shape is assumed
def uplift(o, margin, honour=1.0):
    """margin: assumed gross margin at the floor (10-Q: 'meaningfully above' any past peak; past peak 61.0% in FQ4-18)."""
    f = COST / (1 - margin); pv = 0.0; base = m["start"]["lines"]; tot = sum(base.values())
    for i, q in enumerate(o["quarters"]):
        px = sum(q["price_idx"][k] * base[k] for k in base) / tot      # price vs FQ1-27
        vol = RPO[i // 4] / 4 / f                                       # contracted volume valued at FQ1-27 prices
        pv += vol * max(0, f - px) * honour * (1 - m["params"]["tax_rate"]) / 1.1 ** ((i + 1) / 4)
    return pv / m["start"]["shares"]
if __name__ == "__main__":
    r = {n: model.run(m, n) for n in m["scenarios"]}; P = float(sys.argv[1]) if len(sys.argv) > 1 else 760.19
    pr = {n: s["prob"] for n, s in m["scenarios"].items()}
    for n, o in r.items():
        print(f"{n:7} p={pr[n]:.2f} spot-only value {o['value_per_share']:6.0f} | uplift at floor margin 65/70/75%:",
              *(f"{uplift(o, g):5.0f}" for g in (.65, .70, .75)), "| trough px", round(min(q["price_idx"]["DRAM"] for q in o["quarters"]), 2),
              "|", {y: (round(v["revenue"]), round(v["net_income"])) for y, v in o["years"].items()})
    for g in (None, .65, .70, .75):
        v = {n: o["value_per_share"] + (uplift(o, g) if g else 0) for n, o in r.items()}
        w = sum(pr[n] * v[n] for n in v)
        print("floor margin", g, {n: round(x) for n, x in v.items()}, "weighted", round(w), f"{w/P-1:+.0%}")
        if g == .70:
            rest = sum(pr[n] * v[n] for n in v if n != "bull") / (1 - pr["bull"])
            print("   bull probability that justifies the price:", round((P - rest) / (v["bull"] - rest), 2))
