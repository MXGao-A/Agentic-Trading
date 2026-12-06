# Memory (DRAM / NAND) - industry file
Started 2026-12-06. Supports worldview belief W-01 and thesis T-0002 (MU).

## How the industry makes money
Three DRAM producers (Samsung, SK hynix, Micron) plus CXMT in China; NAND adds Kioxia and Sandisk (E-0025).
Cost per bit falls with each node; price is set by the balance of bit supply and bit demand. Because cost is
nearly fixed in the short run, price changes fall straight to profit. Supply takes 2-3 years to add (new fab,
equipment lead times), so shortages and gluts both overshoot.

## Micron's cycle history (XBRL, $B; E-0025)
| FY | Revenue | Gross profit | Net income |
|---|---|---|---|
| 2010 | n/a | 2.71 | 1.85 |
| 2012 | n/a | 0.97 | -1.03 |
| 2014 | n/a | 5.44 | 3.04 |
| 2016 | n/a | 2.50 | -0.28 |
| 2018 | 30.39 | 17.89 | 14.13 |
| 2020 | 21.43 | 6.55 | 2.69 |
| 2022 | 30.76 | 13.90 | 8.69 |
| 2023 | 15.54 | -1.42 | -5.83 |
| 2025 | 37.38 | 14.87 | 8.54 |
| 2026 | 133.19 | 107.50 | 84.97 |

Base rate: after each of the four earlier gross-profit peaks (FY10, FY14, FY18, FY22) gross profit fell >50%
within two fiscal years (4/4), and net income fell >80% (4/4). Command: `sec.annual_series(company_facts("MU"), ...)`.

## Micron guidance vs actual revenue ($B; E-0026)
| Quarter | Guide | Actual | vs midpoint | Above high end? |
|---|---|---|---|---|
| FQ1-24 | 4.40 ± 0.2 | 4.73 | +7.5% | yes |
| FQ2-24 | 5.30 ± 0.2 | 5.82 | +9.8% | yes |
| FQ3-24 | 6.60 ± 0.2 | 6.81 | +3.2% | yes |
| FQ4-24 | 7.60 ± 0.2 | 7.75 | +2.0% | no |
| FQ1-25 | 8.70 ± 0.2 | 8.71 | +0.1% | no |
| FQ2-25 | 7.90 ± 0.2 | 8.05 | +1.9% | no |
| FQ3-25 | 8.80 ± 0.2 | 9.30 | +5.7% | yes |
| FQ4-25 | 10.7 ± 0.3 | 11.32 | +5.8% | yes |
| FQ1-26 | 12.5 ± 0.3 | 13.64 | +9.1% | yes |
| FQ2-26 | 18.7 ± 0.4 | 23.86 | +27.6% | yes |
| FQ3-26 | 33.5 ± 0.75 | 41.46 | +23.8% | yes |
| FQ4-26 | 50.0 ± 1.0 | 54.23 | +8.5% | yes |

Above midpoint 12/12; above high end 9/12. Guided sequential growth versus the quarter just reported has slowed:
+40% (FQ3-26), +21% (FQ4-26), +13% (FQ1-27).
Releases: EDGAR accession folders 0000723125-23-000051, -23-000071, -24-000004, -24-000016, -24-000023,
-24-000046, -25-000006, -25-000019, -25-000024, -25-000044, -26-000004, -26-000013, -26-000018 (Ex. 99.1 each).

## Contracts (E-0025)
Take-or-pay, multi-year, mostly with min/max price bands. Remaining performance obligations ~$134B at minimum
prices and committed volumes; ~25% within 12 months; customer deposits $13B repayable 2029-2031.
Own arithmetic: $33.5B next-12-month floor revenue = ~14% of the $246B guided run-rate.

## Unknowns
- Exact floor and ceiling prices in the agreements; share of bits under agreement.
- Reliable dated figures for 2027-28 bit supply growth and fab start dates (only undated secondary reports seen:
  Samsung P5 mid-2027, SK hynix Yongin early 2027 - unverified, not used as facts).
- Consensus estimates for Micron FQ1-27 and FY27 (no dated source available).
- Micron's FQ1-27 report date (last year: 2025-12-17).
