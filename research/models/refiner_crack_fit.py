from fund import market,sec
import datetime as d
cl=market.bars("CL=F","2024-01-01","2026-12-29"); rb=market.bars("RB=F","2017-01-01","2026-12-29"); ho=market.bars("HO=F","2017-01-01","2026-12-29"); cl2=market.bars("CL=F","2017-01-01","2026-12-29")
def avg(b,s,e): v=[x["close"] for k,x in b.items() if s<=k<=e]; return sum(v)/len(v)
Q=[("2024-07-01","2024-09-30"),("2024-10-01","2024-12-31"),("2025-01-01","2025-03-31"),("2025-04-01","2025-06-30"),("2025-07-01","2025-09-30"),("2025-10-01","2025-12-31"),("2026-01-01","2026-03-31"),("2026-04-01","2026-06-30"),("2026-07-01","2026-09-30"),("2026-10-01","2026-12-29")]
W={e:avg(cl,s,e) for s,e in Q}; print("WTI",{k:round(v,1) for k,v in W.items()})
crack=lambda s,e:(2*avg(rb,s,e)+avg(ho,s,e))*42/3-avg(cl2,s,e)
print("321 crack by quarter",{e:round(crack(s,e),1) for s,e in Q}); print("321 by year",{y:round(crack(f"{y}-01-01",f"{y}-12-31"),1) for y in range(2017,2027)}); k=max(rb); print("today",k,round((2*rb[k]["close"]+ho[k]["close"])*14-cl2[k]["close"],1))
def quarters(g,tags):
    R={}
    for t in tags:
        Y={(x["start"],x["end"]):x["val"]/1e6 for x in g.get(t,{}).get("units",{}).get("USD",[]) if x.get("start") and x["end"]>"2023-12-01"}
        for (s,e),v in Y.items():
            n=(d.date.fromisoformat(e)-d.date.fromisoformat(s)).days
            if n<100: R.setdefault(e,v)
            else:
                p=[vv for (ss,ee),vv in Y.items() if ss==s and 80<=(d.date.fromisoformat(e)-d.date.fromisoformat(ee)).days<=100]
                if p: R.setdefault(e,v-p[0])
    return R

def fit(x,y):
    mx=sum(x)/len(x); my=sum(y)/len(y); b=sum((a-mx)*(z-my) for a,z in zip(x,y))/sum((a-mx)**2 for a in x); a0=my-b*mx
    return a0,b,1-sum((z-a0-b*a)**2 for a,z in zip(x,y))/sum((z-my)**2 for z in y)
K={e:crack(s_,e) for s_,e in Q}
def netinc(F):
    g=F["facts"]["us-gaap"]; R=quarters(g,["NetIncomeLoss"]); return R
for t in ("VLO","MPC","PSX","DINO"):
    F=sec.company_facts(t); n=netinc(F); ks=sorted(k for k in n if k in K); print(t,"quarters",{k:round(n[k]) for k in ks})
    a0,b,r2=fit([K[k] for k in ks],[n[k] for k in ks]); sh=max(F["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"],key=lambda x:x["end"])["val"]/1e6; cap=market.last_close(t)[1]*sh
    print("   n",len(ks),"R2",round(r2,2),"annual income per $1 crack",round(4*b),"| income at crack",{c:round(4*(a0+b*c)) for c in (20,25,32,40,50)},"| yield",{c:f"{4*(a0+b*c)/cap:.1%}" for c in (20,25,32,40,50)},"| crack for 10%:",round((cap*.1/4-a0)/b,1),"8%:",round((cap*.08/4-a0)/b,1))
for t in ("VLO","MPC","PSX","DINO"):
    F=sec.company_facts(t); g=F["facts"]["us-gaap"]; A={}
    for x in g["NetIncomeLoss"]["units"]["USD"]:
        if x.get("start") and x["form"]=="10-K" and 350<=(d.date.fromisoformat(x["end"])-d.date.fromisoformat(x["start"])).days<=380: A[x["end"][:4]]=round(x["val"]/1e6)
    sh=max(F["facts"]["dei"]["EntityCommonStockSharesOutstanding"]["units"]["shares"],key=lambda x:x["end"])["val"]/1e6; cap=market.last_close(t)[1]*sh; n=[v for k,v in sorted(A.items())[-8:]]; q=sec.ttm(F,["NetIncomeLoss"])["value"]/1e6
    print(t,"cap",round(cap),dict(sorted(A.items())[-8:]),"TTM",round(q),f"P/E ttm {cap/q:.1f}, avg {cap/(sum(n)/len(n)):.0f}, 2024-25 avg {cap/(sum(n[-2:])/2):.0f}, income for 10%: {cap*.1:.0f}")
