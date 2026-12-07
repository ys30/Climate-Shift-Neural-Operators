# E1 v6.10 — New GCM Historical JJA stratified source qualification

## Verified basis

[v6.09 source-locked successful CI #47774045565](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47774045565), original artifact 16038862983, verifies four **complete contiguous original Historical June–August next-day Persistence cohorts** in two GCMs: 1980 and 2005, 92 daily pairs per summer, original July v6.08 SHA256 replay, zero future-SSP TAS reads.

| Source GCM | Original Historical summer | Persistence RMSE (K) | MAE (K) |
|---|---:|---:|---:|
| CESM2 r10i1p1f1 gn | 1980 | 2.236439 | 1.259502 |
| CESM2 r10i1p1f1 gn | 2005 | 2.281421 | 1.288560 |
| CNRM-CM6-1 r1i1p1f2 gr | 1980 | 2.605410 | 1.428883 |
| CNRM-CM6-1 r1i1p1f2 gr | 2005 | 2.501295 | 1.366128 |

All four summers had native original 92-day inputs plus the September 1 target, 100% finite grid values, broadly plausible 150–350 K temperatures, and **6 unique Historical TAS source chunks** used. These are not prospective SSP skill or a controlled GCM-population model performance comparison.

## Predeclared v6.10 work

The next data-readiness gate selects **three train-era summers (1980, 1992, 2004)** and **three disjoint checkpoint-validation-era summers (2005, 2010, 2014)** for **each of CESM2 and CNRM-CM6-1**: 12 complete native Historical JJA cohorts, 92 daily Persistence pairs per cohort. Dates are fixed independently of model performance; each daily TAS source chunk is authenticated and capped. The original v6.09 complete 1980 and 2005 summers must exactly replay their RMSE/MAE and source chunk SHA fingerprints.

Strict boundaries: no SSP245/SSP585 temperature chunks opened, no new or old FNO model training, no threshold/offset fitting, no original AWI/BCC/CAMS checkpoint assumed transferable. This remains **12/70 potential full summer years in the combined two-GCM train/validation period**, not complete 1980–2014 coverage. CESM2's 2015 boundary overlap is outside selected Historical years and never concatenated.

## Implementation and status

- `scripts/audit_cmip6_v610_stratified_historical_jja_qc.py`
- `tests/test_cmip6_v610_stratified_historical_jja_qc.py`
- `.github/workflows/e1-cmip6-v610-stratified-historical-jja-qc.yml`
- [CI v6.10 #47774302253](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47774302253) queued at protocol creation. Do not report v6.10 real results before CI completion.

Primary next science gate after source qualification: obtain authenticated complete Historical training/validation summer time series, freeze a native-grid FNO architecture and training-only P95/calibration policy, then train/checkpoint exclusively on Historical before touching new 2060s SSP target values. Existing old 84-row strict source replay remains 81/84 and unrelated.
