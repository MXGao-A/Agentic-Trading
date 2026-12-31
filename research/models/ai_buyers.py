"""AI infrastructure spending by buyer, USD billion, cash capex, against NVIDIA data center revenue.
Facts from filings (E-0058..E-0062, E-0096.. and the sources registered 2026-12-31). A = my assumption."""
sep25={"five":109.3,"SpaceX AI":4.76,"CoreWeave":2.39,"Nebius":.96,"small":.18+.04+.23+.25+.24+.24}
sep26={"five":232.8,"SpaceX AI":16.44,"CoreWeave":9.44,"Nebius":6.0,"small":2.13+1.55+.85+2.07+.49+.54}   # Nebius quarter: A (nine months 15.43); Nebius Sep-25: A (nine months 2.01)
dc={"sep25":107.6/2.10,"sep26":107.6}
a,b=sum(sep25.values()),sum(sep26.values())
print("all buyers",round(a,1),round(b,1),"others",round(a-109.3,1),round(b-232.8,1),f"x{(b-232.8)/(a-109.3):.1f}"); print("NVDA share of five",round(dc["sep25"]/109.3,3),round(dc["sep26"]/232.8,3),"share of all",round(dc["sep25"]/a,3),round(dc["sep26"]/b,3))
s=dc["sep26"]/b; edge=34; fy27=423.7
for lab,five,oth in (("low",1000,38+42.5+60+35),("mid",1200,50+42.5+80+45),("high",1400,60+45+110+60)):   # five: A around the $1.2T estimate; others: Nebius 40-45 guided, CoreWeave >= 2026 on backlog alone, SpaceX and small: A
    t=five+oth; r=s*t+edge; print(lab,"2027 spend five",five,"others",round(oth,1),"total",round(t),"-> FY28 revenue",round(r),f"{r/fy27-1:+.0%}")
print("spend needed for +75%",round((741.5-edge)/s),"share needed at mid",round((741.5-edge)/(1200+217.5),2))
print("Anthropic: commitments next 12m 70.7 vs revenue annualised",16.956*4,"compute cost annualised",9.863*4,"rev yoy x",round(16.956/1.382,1),"committed to 2030 per year",round(451.6/4.25,1),"revenue multiple needed for 57% compute ratio",round(451.6/4.25/.57,0))
from importlib import util
