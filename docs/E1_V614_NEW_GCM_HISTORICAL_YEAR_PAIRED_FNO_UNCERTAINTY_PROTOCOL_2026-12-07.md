# E1 v6.14 — Source-locked paired-year uncertainty for Historical FNO vs Persistence

## Confirmed source experiment

[v6.13 fixed full-Historical training #47878039126](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47878039126) **SUCCEEDED**, artifact **16088444277**, including original model checkpoint SHA256 for both CESM2 and CNRM-CM6-1. Fixed new GCM Historical JJA training used 1980–2004 (25 summers, 2,300 within-year next-day pairs per GCM) and evaluated Historical 2005–2014 (10 summers, 920 pairs per GCM). Training used only original Historical sources, 8×8 native-grid average pooling, residual FNO2d width=8/modes=4/depth=2, two epochs, seed=11, and train-only normalization.

| GCM | Original 2005–2014 Persistence RMSE (K) | Original FNO RMSE (K) | Original relative RMSE reduction | Better annual RMSE |
|---|---:|---:|---:|---:|
| CESM2 | 1.7931845 | 1.6908004 | 5.71% | 10/10 |
| CNRM-CM6-1 | 1.7502929 | 1.6776248 | 4.15% | 10/10 |

These findings **are not a blind test**: Historical validation records (notably 2005) had already been seen during v6.06–v6.12 engineering and Persistence pilots. The same fixed architecture and two epochs were carried over deliberately; no v6.13 checkpoint tuning on future SSP data was performed.

## v6.14 preregistered frozen-result statistical analysis

- Read ONLY the immutable original v6.13 annual-result JSON and source checkpoint files; require exact artifact schema, all ten disjoint Historical calendar years 2005–2014, and both checkpoint SHA256 matches.
- Analyze positive paired annual RMSE difference **Persistence minus FNO**, holding each year’s GCM and same-grid validation days matched.
- For each GCM independently, use exactly **10,000 reproducible calendar-year cluster bootstrap replicates** with RNG seed **20261207**, sampling ten complete year IDs with replacement. Compute 2.5/97.5% percentile CIs for (a) mean paired annual RMSE improvement in Kelvin and (b) relative reduction of pooled annual RMSE weighted uniformly across the ten source-year summers. These are *paired-year bootstrap uncertainty estimates*, not pixel/day IID confidence intervals.
- Report the **two-sided exact sign test** for nonzero paired annual RMSE differences as descriptive/exploratory. For ten improvements of one sign, the unadjusted nominal two-sided p-value is 2/1024=0.001953125. It does **not** control family-wise inference across multiple GCMs or analyses and assumes sign exchangeability. Adjacent-year climate dependence is not assessed.
- Explicitly compare pooled RMSE from source-level annual RMSE values with the original saved v6.13 2005–2014 RMSE; fail closed if values do not reconstruct within a tight numerical tolerance.
- No new FNO fit, no new checkpoints, no original Historical temperature re-read, no SSP245/SSP585 TAS source opened or 2060s forecast tested.

## Interpretation limits

This checks whether the v6.13 Historical validation advantage remains consistent at the **year-cluster level**, not whether the same will hold across independent future CMIP6 climate scenarios, unseen spatial patterns, extreme-event metrics or native-resolution heatwaves. Equal year weighting matches the 92 forecast-day cohort design, but source native models have different spatial grids and are **not** independent randomized replicates. Historic validation was previously inspected, so an untouched blinded inference claim would be false.

Implementation: `scripts/analyze_cmip6_v614_v613_paired_year_uncertainty.py`; tests `tests/test_cmip6_v614_v613_paired_year_uncertainty.py`; workflow `.github/workflows/e1-cmip6-v614-historical-paired-year-uncertainty.yml`.

[v6.14 original CI #47887213697](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47887213697) was queued at document creation. No v6.14 bootstrap intervals should be represented as source-verified until the real CI and resulting source artifact pass.
