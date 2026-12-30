"""Base rate: after a company's revenue at least triples in three years, how often does it later fall?
Source: SEC XBRL frames (calendar-year revenue, all US filers). Mergers are not removed (they make revenue
stickier), and companies that stop filing drop out, so the frequencies are rough."""
from fund import sec
R={}
for y in range(2009,2026):
    d={}
    for t in sec.REVENUE_TAGS:
        for c,v in sec._frame("us-gaap",t,"USD",f"CY{y}").items(): d[c]=max(d.get(c,0),v)
    R[y]=d
import json
raw=json.loads(sec._get("https://www.sec.gov/files/company_tickers.json")); name={v["cik_str"]:v["ticker"] for v in raw.values()}
def study(mult,floor,label,g1=None):
    ev={}
    for y in range(2012,2023):
        for c,v in R[y].items():
            b=R[y-3].get(c); p=R[y-1].get(c)
            if b and v>=floor and b>5e7 and v/b>=mult and (g1 is None or (p and v/p>=g1)) and c not in ev:
                f=[R[k].get(c) for k in range(y+1,min(y+4,2026))]; f=[x for x in f if x]
                if len(f)>=3: ev[c]=(y,v,f)
    n=len(ev); path=[]
    for c,(y,v,f) in ev.items():
        pk=v; dd=0
        for x in f: pk=max(pk,x); dd=min(dd,x/pk-1)
        path.append((name.get(c,c),y,round(v/1e9,1),round(f[0]/v-1,2),round(dd,2),round(f[-1]/v,2)))
    k=lambda t:sum(p[4]<=t for p in path)
    print(label,"n",n,"| fell >=20% below peak within 3y",f"{k(-.2)}/{n}={k(-.2)/n:.0%}","| >=33%",f"{k(-.33)}/{n}={k(-.33)/n:.0%}","| next-year growth >=50%",f"{sum(p[3]>=.5 for p in path)}/{n}","| year+3 above start",sum(p[5]>1 for p in path)/n)
    return sorted(path,key=lambda p:-p[2])
print(study(3,1e9,"3x in 3y, >$1B")[:40]); print(study(3,1e9,"3x in 3y, last year >=+60%",1.6)[:40])
N=[("FY%d"%y,v) for y,v in ((2019,11.716),(2020,10.918),(2021,16.675),(2022,26.914),(2023,26.974),(2024,60.922),(2025,130.497),(2026,215.9))]; print(N)
