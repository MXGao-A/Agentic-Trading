"""Boston Scientific: sales by franchise, adjusted profit, cash flow per share. USD billion. All forward numbers are my assumptions.
2026 base: company guidance (sales +4.25% on 2025, adjusted EPS 3.16-3.18); franchise split = nine months plus my Q4 split."""
P=45.90; SH=1.449; EPS=3.17; S25=20.07
B={"EP":3.43,"Watchman":1.97}; B["Rest"]=S25*1.0425-sum(B.values())
def run(g,pen,tg,conv,drop=.38,r=.09,margin_step=0.0,ma=1.2,show=""):
    """g: {line: [growth 2027..2033]}; drop: share of each sales change that reaches pre-tax profit; cost saving and
    inflation enter through margin_step (pre-tax, per year); conv: free cash flow / adjusted net income (0.73 trailing).
    ma: small acquisitions a year that the growth needs (2019-25 average was 2.35 with larger deals; 2026 above 2); tg: growth after 2033."""
    s=dict(B); pre=EPS*SH/.875; pv=0; eps=[]; tot=[]
    for i in range(7):
        old=sum(s.values()); s={k:v*(1+g[k][i]) for k,v in s.items()}; new=sum(s.values()); pre+=(new-old)*drop+margin_step*new
        ni=pre*.875; eps.append(round(ni/SH,2)); tot.append(round(new,1)); cf=ni*conv-ma; pv+=cf/SH/(1+r)**(i+1)
    v=pv+cf*(1+tg)/(r-tg)/SH/(1+r)**7+pen
    if show: print(show,round(v,1),"sales",tot,"EPS",eps)
    return v
S={"bull":dict(g={"EP":[-.03,.07,.09,.08,.07,.07,.06],"Watchman":[.0,.08,.10,.09,.08,.07,.07],"Rest":[.05,.07,.07,.07,.065,.06,.06]},pen=0,tg=.045,conv=.85),
"base":dict(g={"EP":[-.08,.0,.03,.04,.04,.04,.04],"Watchman":[-.06,-.01,.03,.04,.04,.04,.04],"Rest":[.04,.05,.055,.055,.05,.05,.05]},pen=-2.5,tg=.04,conv=.80),
"bear":dict(g={"EP":[-.15,-.12,-.08,-.03,.0,.0,.0],"Watchman":[-.15,-.10,-.05,.0,.0,.0,.0],"Rest":[.025,.03,.03,.03,.03,.03,.03]},pen=-5,tg=.03,conv=.75)}
W={"bull":.25,"base":.50,"bear":.25}
if __name__=="__main__":
    for r in (.08,.09,.10):
        v={k:run(r=r,show=k if r==.09 else "",**x) for k,x in S.items()}; w=sum(W[k]*v[k] for k in v); print(r,{k:round(x,1) for k,x in v.items()},"weighted",round(w,1),f"{w/P-1:+.0%}")
    def w(**k): v={n:run(**{**x,**k}) for n,x in S.items()}; return {n:round(x,1) for n,x in v.items()},round(sum(W[n]*v[n] for n in v),1),f"{sum(W[n]*v[n] for n in v)/P-1:+.0%}"
    for k in (dict(drop=.30),dict(drop=.45),dict(ma=0),dict(ma=.8),dict(ma=2.0),dict(r=.08,ma=0)): print(k,*w(**k))
    print("flat earnings at 10%",round(EPS/.1,1),round(EPS/.1/P,2),"P/E",round(P/EPS,1),"trailing free cash flow yield",round(3.331/SH/P,3))
