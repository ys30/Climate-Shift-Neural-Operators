# E1 v6.16 — Source-locked multi-lead Historical FNO year-paired uncertainty and Holm correction

## Source-verifiable observations already completed

The original frozen-source [v6.15 multi-lead CI #47891892361](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47891892361) **SUCCEEDED**, artifact **16093395382**. It used the two immutable source-provenance v6.13 FNO checkpoints, original Historical **2005–2014** daily TAS, fixed common **87 June 1–Aug 26 start dates** each year, and true recursive FNO (no teacher forcing), with exactly the same start/target days for Persistence and FNO at each lead.

| GCM | Lead days | Original pooled Persistence RMSE K | Frozen FNO RMSE K | Observed FNO relative reduction | FNO better years |
|---|---:|---:|---:|---:|---:|
| CESM2 | 1 | 1.79075 | 1.68826 | 5.72% | 10/10 |
| CESM2 | 2 | 2.67391 | 2.42336 | 9.37% | 10/10 |
| CESM2 | 3 | 3.08674 | 2.75581 | 10.72% | 10/10 |
| CESM2 | 4 | 3.30083 | 2.93915 | 10.96% | 10/10 |
| CESM2 | 5 | 3.43159 | 3.06097 | 10.80% | 10/10 |
| CNRM-CM6-1 | 1 | 1.73671 | 1.66685 | 4.02% | 10/10 |
| CNRM-CM6-1 | 2 | 2.66131 | 2.44345 | 8.19% | 10/10 |
| CNRM-CM6-1 | 3 | 3.10218 | 2.76862 | 10.75% | 10/10 |
| CNRM-CM6-1 | 4 | 3.33883 | 2.92619 | 12.36% | 10/10 |
| CNRM-CM6-1 | 5 | 3.47931 | 3.01685 | 13.29% | 10/10 |

The original checkpoint SHA256 values are **CESM2** `6f6c6ba438b1c8d61f6b7fe39d339f7cf6b9c41346ac0a64d1132b6ebc9b5b50` and **CNRM** `ebd5af1368f2cb3785c297a027479c1ee35f641f8ca99872ceb0dd2d53a9e2cd`. They remain frozen and are not retrained in v6.16.

## v6.16 strictly predeclared statistical analysis

- Analyze immutable v6.15 **100 original GCM×Historical-year×lead metric rows** only. Require complete and exactly unique (GCM, 2005–2014 year, 1–5 day lead) identities, 87 same launch days, same source checkpoint SHA, and valid original v6.13/v6.14 outcome JSON SHA256 chain.
- Independently for each GCM, resample ten *paired calendar years* with replacement **10,000 replicates**, with deterministic seed **20261207** (second GCM uses seed + 1). Use the **same year-resampling indices across all five leads within a GCM**. No assumptions that millions of grid points or overlapping forecast launch dates are IID.
- Report the observed pooled annual RMSE reduction, original mean paired annual RMSE gain, 2.5/97.5% bootstrap intervals for both quantities, and ten per-year better/worse counts.
- Compute ten descriptive two-sided **exact sign tests** and a prespecified **Holm adjustment over all 10 comparisons** (2 GCMs × 5 leads). Do not interpret overlapping leads or serially correlated climate years as 10 independent replicates.
- Use identical paired year-bootstrap indices to estimate the **lead-5 minus lead-1 relative improvement** and percentile 95% interval *in percentage points* for each GCM; treat this cross-lead contrast as exploratory.
- **No new model training, no original temperature array re-read, no SSP245/SSP585 `tas` read, no P95 or future calibration, no claim of prospective climate-shift skill.**

## Interpretation safeguards

All findings are Historical JJA, spatially **8×8 area-averaged coarse grids**, with one GCM member per named climate model. The 2005 validation data and other Historical diagnostics were previously inspected, so the test is explicitly **not an untouched blind test**. Year-block bootstrap addresses within-year pixel/forecast overlap, but not multi-year serial correlation or selection on previously seen Historical results. Even if a Holm-adjusted descriptive sign test is small, it cannot certify unseen future SSP generalization or native-scale heatwave-event prediction.

Implementation: `scripts/analyze_cmip6_v616_frozen_multilead_paired_year_CI.py`; `tests/test_cmip6_v616_frozen_multilead_paired_year_CI.py`; `.github/workflows/e1-cmip6-v616-frozen-Historical-multilead-year-CI.yml`.

[Original v6.16 CI #47897578933](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47897578933) was queued when this protocol was committed. No bootstrap CI or adjusted p values should be called verified before the actual v6.16 artifact is inspected.

## Source-verified final v6.16 results

The original [GitHub CI #47897578933](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47897578933) **SUCCEEDED**. The original output artifact **16092634611** includes the validated 10-row CSV and source-SHA-chain-verified JSON; 10,000 fixed-seed within-GCM paired calendar-year bootstrap samples were completed without reloading TAS or training any new model.

| GCM | Recursive lead (days) | FNO pooled RMSE reduction | Paired-year bootstrap 95% CI | Better Historical years | Holm-adjusted two-sided exact sign p |
|---|---:|---:|---:|---:|---:|
| CESM2 | 1 | 5.723% | 4.866–6.560% | 10/10 | 0.01953125 |
| CESM2 | 2 | 9.370% | 8.351–10.365% | 10/10 | 0.01953125 |
| CESM2 | 3 | 10.721% | 9.747–11.654% | 10/10 | 0.01953125 |
| CESM2 | 4 | 10.957% | 9.931–11.938% | 10/10 | 0.01953125 |
| CESM2 | 5 | 10.800% | 9.653–11.934% | 10/10 | 0.01953125 |
| CNRM-CM6-1 | 1 | 4.023% | 3.780–4.238% | 10/10 | 0.01953125 |
| CNRM-CM6-1 | 2 | 8.186% | 7.863–8.479% | 10/10 | 0.01953125 |
| CNRM-CM6-1 | 3 | 10.753% | 10.267–11.220% | 10/10 | 0.01953125 |
| CNRM-CM6-1 | 4 | 12.359% | 11.650–13.016% | 10/10 | 0.01953125 |
| CNRM-CM6-1 | 5 | 13.292% | 12.390–14.155% | 10/10 | 0.01953125 |

Paired calendar-year exploratory lead-5 minus lead-1 relative improvement:

- **CESM2:** +5.077 percentage points; 95% paired year-bootstrap CI **+4.417–+5.933 points**.
- **CNRM-CM6-1:** +9.269 percentage points; 95% CI **+8.243–+10.173 points**.

The 10 unadjusted descriptive exact sign-test p values were all **0.001953125**, corrected by Holm across all ten comparisons to **0.01953125**. These p-values are sensitive to the sign-exchangeability assumption across 10 years. They do not control for climate serial dependence, previously inspected validation data, other exploratory modeling decisions, or unseen future climate distribution shifts.

**Final scope limitation:** these are one member per GCM, 2005–2014 Historical JJA, 8×8 pooled coarse spatial resolution, 87 common daily forecast launches per year, 1–5 days of recursive FNO forecasting. No SSP245/SSP585 temperature array, native extreme heatwave run, independent future climate skill, or untouched blind evaluation was performed. The appropriate next scientific gate is a **preregistered Historical-only extreme-event classification analysis with a train-only threshold** or an independent native-grid source-resolving protocol, before a future SSP test is allowed.
