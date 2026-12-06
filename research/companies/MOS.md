# Mosaic (MOS) - sulfur cost rollover vs firm DAP

*Deep dive, 2026-12-06 (first research experiment). Price $21.41 (2026-12-04 close). Thesis T-0001. Verdict: **partial gap - watch, no position.***

Legend: **[F]** fact with registered source · **[I]** inference · **[A]** assumption · **[U]** unknown.

## What is changing
- **[F]** Mosaic's phosphate segment earned adj. EBITDA of $49M in Q3'26 vs $280M a year earlier *despite* a higher DAP price ($838/t vs $714/t), because sulfur in cost of goods sold reached $715/LT and plants were curtailed for lack of affordable sulfur (idle/unabsorbed costs $77M). Consolidated adj. EBITDA $324M vs $806M. (E-0001)
- **[F]** The Q4'26 sulfur contract settled at $615/LT; because of a 2-3 month inventory cycle, management expects Q4 margins to fall further and the earnings benefit "primarily in the first quarter of 2027". (E-0001)
- **[F]** Sulfur use: ~2.9M LT/yr in North America (0.40 LT per tonne DAP) plus ~0.9M LT in Brazil (80% spot). Company sensitivity: $10/t sulfur = ~$10M EBITDA per quarter; $10/t DAP = $60M per year. (E-0003, E-0004, E-0001)
- **[F, secondary]** Tampa contract: Q2'26 $655, Q3'26 record $705; Gulf spot $1,100-1,150 in July; the deficit is supply-driven by the Middle East war / Hormuz. (E-0006). Q4'25 sulfur in COGS was $306/t (E-0004).
- **[F]** China exported minimal DAP/MAP and little is expected through spring (company statement, E-0001; S&P reporting, E-0007).
- **[F]** FY2025 adj. EBITDA was $2,421M (Phosphate 917, Potash 1,183, Fertilizantes 567, Corp -246). Q3'26 annualised is ~$1,296M. (E-0004, E-0001)

## Causal chain
1. **[F]** Hormuz disruption removed Gulf sulfur from the seaborne market -> sulfur tripled -> Mosaic's phosphate margin collapsed even at high DAP prices.
2. **[I]** As Gulf exports recover (bypass routes, any ceasefire), sulfur falls; each $100/LT is worth ~$290M/yr to North American phosphates and ~$90M/yr to Brazil.
3. **[A]** DAP falls more slowly than sulfur because Chinese exports stay restricted and inventories are low in North America, Brazil and India -> stripping margin widens in 2027.
4. **[I]** Curtailed plants restart -> volumes and fixed-cost absorption recover (2026 guidance was >=7Mt phosphate; Q3 run-rate 5.6Mt).
5. **[U]** Timing of Hormuz normalisation; whether DAP is itself cost-supported by sulfur and will deflate in step; Chinese export policy after spring 2027; a current FY2027 consensus.

## What the market believes (expectation gap)
- **[F]** Market cap $6.81B (317.9M shares x $21.41); net debt $5.64B (debt $5,913M - cash $273M; excludes $402M structured payables and AROs) -> EV ~$12.45B. Debt rose ~$860M in nine months. (E-0002)
- **[I]** At 6.5x EV/EBITDA (**[A]** mid-cycle multiple, not verified against history) today's EV needs ~$1.9B of EBITDA: above the current $1.3B run-rate, well below 2025's $2.4B. The price already assumes a substantial recovery, but not a return to 2025.
- **[F, secondary]** Sell side: average target $28.47, 4 Buy / 6 Hold / 2 Sell; UBS Neutral, target $22 (E-0005). The stock jumped 17.4% on the Q3 report (E-0017), i.e. "Q4 is the trough" is already a public, traded narrative. **[U]** No current FY2027 EPS/EBITDA consensus was found.
- **Gap**: my base case ($1.87B) is roughly what the price implies. A gap exists only if sulfur normalises *faster than DAP* (bull). I have no informational edge on Hormuz timing or Chinese export policy.

## Scenarios for FY2027 (computed, see `.scratch` model in journal; USD M)

| | Sulfur $/LT | DAP $/t | Phosphate | Potash | Fertilizantes | Corp | EBITDA | Multiple | Net debt | Value/sh | Total return | Prob |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Bull | 400 | 830 | 1,212 | 1,250 | 598 | -220 | 2,839 | 6.0x | 5,200 | $37.23 | +78% | 25% |
| Base | 500 | 770 | 532 | 1,130 | 428 | -220 | 1,869 | 6.5x | 5,700 | $20.28 | -1% | 45% |
| Bear | 700 | 840 | 252 | 1,050 | 178 | -220 | 1,259 | 8.0x | 6,400 | $11.55 | -44% | 30% |

Method: start from Q3'26 annualised segment EBITDA; apply company sensitivities to sulfur and DAP deltas; add volume/idle-cost recovery ([A] $120-150M) and Brazil demand recovery ([A]); returns include dividends ($0.88/yr; halved in bear). **Probability-weighted return ~ +6%** over ~13 months - not enough for a cyclical, levered, low-cash-conversion business (TTM FCF -$0.8B; FY2025 OCF $0.82B on $2.4B EBITDA).

## Fundamentals in brief
- Business: largest North American phosphate producer, #2-3 potash producer, Brazilian production + distribution. Potash is the stable profit pool (~$1.1-1.2B EBITDA).
- Financial quality: weak cash conversion (AROs, environmental reserves, heavy sustaining capex $1.2-1.4B), repeated "notable items", impairments; leverage rising. Dividend $0.88/yr (~4%) is not covered by FCF today.
- Management: cutting capex (<$1B in 2027), selling non-core assets, CFO transition under way (**[F, secondary]**).

## Tracking plan
- Leading indicators: Tampa quarterly sulfur contract (Q1'27 settlement, late Dec/Jan); DAP NOLA/FOB plant price; Chinese export policy; Mosaic's January market update; Hormuz flows.
- Catalysts: Q4'26 results (late Feb 2027) with Q1 guidance; Q1'27 results (early May 2027).
- Reopen as a candidate if: (a) Q1'27 sulfur contract <= $450/LT while DAP FOB plant guidance >= $780/t and the stock is still <= $23; or (b) the stock falls to <= $16 without a change in the potash outlook (bear case largely priced).
- Invalidation of the bullish reading: sulfur contract back above $700/LT; DAP below $700/t with sulfur above $450; dividend cut or equity issuance; potash price below $240/t.

## Decision
**Watch - no action.** The thesis is real and well evidenced, but the price already reflects the base case and the upside depends on a geopolitical variable where we have no edge.
