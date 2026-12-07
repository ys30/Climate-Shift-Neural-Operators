# E1 v6.11 — Complete Historical JJA source quality, 1980–2014, two new GCMs

## Previously verified original source evidence

Original source-locked [v6.10 CI #47774302253](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47774302253) **SUCCESS**, artifact 16039896487: CESM2 and CNRM-CM6-1, six predeclared years per GCM (1980, 1992, 2004; 2005, 2010, 2014), twelve complete 92-day Historical JJA cohorts, 1,104 daily Persistence pairs, 14 original Historical compressed TAS chunks, all finite, original v6.09 source SHA replay and no SSP TAS temperature values.

## Predeclared v6.11 extension

- Every year **1980–2014** inclusive, with **25 training-era JJA years (1980–2004)** and **10 disjoint validation-era JJA years (2005–2014)** per GCM.
- **70 total native Historical JJA GCM×year cohorts**; 92 one-native-day Persistence comparisons per cohort; **6,440 daily date-level pairs** across two distinct GCMs. Native source grids differ: CESM2 192×288 noleap; CNRM-CM6-1 128×256 Gregorian.
- Compute original Historical JJA day June 1 through August 31 plus September 1 endpoint, preserving native calendar and model member. Require every source-grid cell finite within broad original 150–350 K plausibility limits; no interpolation, clipping or imputation.
- Authenticate every original data source via `.zmetadata` and raw binary chunk SHA256. Maximum **96 unique Historical compressed TAS chunks**. Require exact source chunk SHA and JJA RMSE/MAE replay of all **12 original v6.10 source rows**.
- The original v6.03–v6.10 metadata and results are immutable source pinned by SHA256. Only Historical TAS binary chunks may be read. No SSP245 or SSP585 TAS values, FNO fitting, calibration or target-informed policy selection.

## Interpretation limits

A successful v6.11 would verify Historical native daily TAS quality and simple Persistence for all **35 summer seasons** of the two specified source GCM members. It would not establish the other nine months or full annual training/validation arrays, climate uncertainty across GCMs, any source-domain FNO training, or independent future 2060–2069 SSP skill. CESM2's 2015 source boundary overlap is avoided completely. Original AWI/BCC/CAMS FNO checkpoints cannot automatically be treated as transferable to new native-grid architectures.

Before any new SSP forecast test, freeze the new FNO native-grid architecture, train-only 1980–2004 normalization and P95 thresholds, 2005–2014 Historical checkpoint selection and predeclared evaluation protocol. A new CESM2/CNRM FNO trained on Historical must be called new within-GCM model fitting, not frozen old-GCM transfer.

Files: `scripts/audit_cmip6_v611_all_historical_jja_1980_2014_qc.py`; `tests/test_cmip6_v611_all_historical_jja_1980_2014_qc.py`; `.github/workflows/e1-cmip6-v611-all-historical-jja-qc.yml`.

[v6.11 CI #47857188649](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47857188649) was queued when this document was authored. Full 70-cohort results must not be claimed before the original run and its artifact succeed.


## Verified original 70-cohort source result (2026-12-07)

The initial run #47857394557 failed with a **v6.10/v6.11 field-schema mismatch**, not source-data corruption: v6.10 actually used `original_Historical_tas_source_chunks`, but v6.11 first expected `original_source_Historical_chunks`. Source-manifest comparison and synthetic schema regression tests have been corrected; no training years, thresholds, validity criteria or data sources were changed.

The source-locked corrected original [run #47866997000](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47866997000) **SUCCEEDED**, evidence artifact ID **16080717125**. The actual 70-row JSON result was inspected.

| Native GCM | Historical summers | Training-era years | Validation-era years | Mean annual JJA Persistence RMSE (K) | Annual range (K) |
|---|---:|---:|---:|---:|---:|
| CESM2 r10i1p1f1 gn | 35 | 25 | 10 | 2.241381 | 2.118435–2.330750 |
| CNRM-CM6-1 r1i1p1f2 gr | 35 | 25 | 10 | 2.450424 | 2.335116–2.605410 |

Across the two source models, **70/70 full JJA source cohorts**, **6,440 date-level one-day Persistence pairs**, **43 unique Historical TAS source compressed chunks**, **12/12 exact v6.10 cohort replays**, **zero future SSP TAS reads**, and **no FNO fit**. All sampled original JJA cells were finite and inside the predeclared 150–350 K range.

*Scope qualification:* The mean annual RMSE is the arithmetic mean of 35 within-GCM summer RMSE estimates, not the pooled all-grid RMSE, and not a statistical GCM population claim. A successful source data QC does not prove high FNO skill.

**RAM bounded replay:** Subsequent [commit d1dfe0f](https://github.com/ys30/Climate-Shift-Neural-Operators/commit/d1dfe0fd66509fda81d756d4727580dad9a54a79) retains SHA256 source identities but discards large decoded native chunks after each summer, avoiding cumulative multi-year RAM growth. The new memory-bounded CI run [#47867582252](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47867582252) was still awaiting final verification when this addition was written. The original successful scientific evidence remains run #47866997000.

**Next gate:** Predeclared **full-year 1980–2014 original Historical daily TAS QC** is required for full-year FNO training; alternatively label the model explicitly **JJA-only** and restrict its valid training and evaluation task to JJA. The existing new-GCM SSP 2060–2069 temperature targets remain unopened.
