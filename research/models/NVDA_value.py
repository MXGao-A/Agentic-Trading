import json,copy
from fund import model
P=136.67
def ph(n,dv,dp,ev,uc,og,cx): return {"quarters":n,"lines":{"DataCenter":{"volume":dv,"price":dp},"Edge":{"volume":ev,"price":0}},"unit_cost":uc,"opex_growth":og,"capex":cx}
q4=ph(1,.125,.0,.05,.142,.20,3.5)     # guided quarter: 130B, 71.5% margin, opex 11.0; 14 weeks
m={"ticker":"NVDA","version":1,"units":"USD billion","as_of":"2026-12-30","sources":[],
"notes":{"start":"FQ3-27 (Oct 2026) from the 10-Q. First forecast quarter = company guidance (130B, 71.5% margin, 14 weeks).",
"net_cash":"53.5 cash and debt securities less 32.4 debt. Equity stakes (44.2 listed current + 4.7 listed long-term + 65.5 private) are added per scenario in NVDA_value.py: 90% / 60% / 25% of book.",
"commitments":"Bear case deducts a write-down on supply commitments and guarantee losses in NVDA_value.py.",
"all_assumptions":"Volumes, prices, cost, opex and capex after FQ4-27 are my own assumptions."},
"start":{"label":"FQ3-27","fiscal_q":3,"fiscal_year":2027,"lines":{"DataCenter":107.6,"Edge":8.244},"cogs":29.168,"opex":9.156,"da":1.25,"ppe":19.227,"receivables":81.0,"net_cash":21.1,"shares":24.186},
"params":{"tax_rate":.17,"dso_days":62,"cash_yield":.04,"discount_rate":.11,"terminal_fcf_multiple":14},
"scenarios":{
"bull":{"prob":.25,"label":"Guidance met (FY28 about +75%), FY29 +~15%, then slow growth; margin fades from 71% to about 69%","phases":[q4,ph(1,.085,0,0,.0,.06,4),ph(3,.185,0,.02,.0,.06,4.5),ph(4,.0,0,.02,.0,.04,5),ph(12,.01,-.005,.01,.0,.015,5)]},
"base":{"prob":.45,"label":"Growth a little short of guidance, flat FY29, then a normal digestion: volume -5% and price -3% a quarter for five quarters, then recovery","phases":[q4,ph(1,.02,0,0,.0,.06,4),ph(3,.135,0,.02,.0,.06,4.5),ph(4,.01,-.01,.01,.0,.03,5),ph(5,-.05,-.03,0,-.01,.0,4),ph(7,.03,-.01,.01,-.01,.01,4)]},
"bear":{"prob":.30,"label":"Funding or policy breaks the boom in FY28: volume -12% and price -5% a quarter for six quarters, then partial recovery","phases":[q4,ph(3,.05,0,0,.0,.05,4),ph(6,-.12,-.05,-.02,-.01,-.02,3),ph(11,.03,-.005,.01,-.005,.005,3)]}}}
eq=(44.2+4.7+65.5); adj={"bull":.90*eq,"base":.60*eq-15,"bear":.25*eq-70}
mult={"bull":17,"base":15,"bear":14}
json.dump(m,open("research/models/NVDA.json","w"),indent=1)
def go(dr=.11,dm=0,show=False,pr=None,mm=m):
    r={}
    for n in m["scenarios"]:
        x=copy.deepcopy(mm); x["params"].update(discount_rate=dr,terminal_fcf_multiple=mult[n]+dm); o=model.run(x,n); r[n]=o["value_per_share"]+adj[n]/24.186
        if show:
            print(n,round(r[n]),{y:(round(v["revenue"]),f"{v['gross_margin']:.0%}",round(v["eps"],2),round(v["fcf"])) for y,v in o["years"].items()}); q=o["quarters"]; pk=max(z["revenue"] for z in q); print("   first q",round(q[0]["revenue"],1),round(q[0]["gross_margin"],3),round(q[0]["eps"],2),"peak q",round(pk),"trough after",round(min(z["revenue"] for z in q[[z["revenue"] for z in q].index(pk):])),"FY28 rev",round(sum(z["revenue"] for z in q if z["fy"]==2028)),"terminal share",round(o["terminal_share_of_value"],2))
    pr=pr or {n:m["scenarios"][n]["prob"] for n in r}; w=sum(pr[n]*r[n] for n in r); return {k:round(v) for k,v in r.items()},round(w),f"{w/P-1:+.0%}"
if __name__=="__main__":
    print(go(show=True)); 
    for a in ((.10,0),(.12,0),(.11,-3),(.11,3),(.13,-3)): print(a,go(*a))
    for p in ((.15,.45,.40),(.2,.4,.4),(.3,.45,.25),(.35,.4,.25)): print(p,go(pr=dict(zip(("bull","base","bear"),p))))
    # price-implied: weight on bear if bull:base stay 25:45
    lo,hi=0,1
    for _ in range(40):
        x=(lo+hi)/2; w=go(pr={"bull":(1-x)*25/70,"base":(1-x)*45/70,"bear":x}); r=w[0]; v=(1-x)*25/70*r["bull"]+(1-x)*45/70*r["base"]+x*r["bear"]; lo,hi=(x,hi) if v>P else (lo,x)
    print("price-implied bear probability",round(x,2))
    # value two years out if the path is followed: undiscounted return check
    r=go()[0]; print("value in 24 months at 11%:",{k:round(v*1.11**2) for k,v in r.items()},{k:f"{v*1.11**2/P-1:+.0%}" for k,v in r.items()},"weighted",f"{sum(m['scenarios'][k]['prob']*v for k,v in r.items())*1.11**2/P-1:+.0%}")
