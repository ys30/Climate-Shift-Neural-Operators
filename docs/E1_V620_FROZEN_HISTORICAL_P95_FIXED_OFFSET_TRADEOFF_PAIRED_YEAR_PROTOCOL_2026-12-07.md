# E1 v6.20 — Original Historical fixed-offset event tradeoff with paired-year uncertainty

## Verified v6.19 original source result

Original [GitHub CI v6.19 #47925765705](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47925765705) **SUCCESS**, downloaded artifact **16108027076**. All two GCM members × ten Historical JJA validation years × five *fixed forecast-only* Kelvin offsets were source-verified. The 0 K event TP, FP, FN and TN matched original v6.17 EXACTLY, as did train-only monthly P95 SHA256 and v6.15 original model RMSE. No FNO retraining, threshold selection, or SSP TAS reads.

Original pooled event scores:

| GCM | Frozen FNO +K offset | Recall % | Precision % | FPR % |
|---|---:|---:|---:|---:|
| CESM2 | −1.0 | 6.5723 | 46.1484 | 0.5402 |
| CESM2 | −0.5 | 18.9490 | 44.7890 | 1.6452 |
| CESM2 | 0.0 | 46.8584 | 34.5300 | 6.2576 |
| CESM2 | +0.5 | 70.4706 | 21.9853 | 17.6127 |
| CESM2 | +1.0 | 80.5403 | 15.5872 | 30.7204 |
| CNRM-CM6-1 | −1.0 | 4.8135 | 40.5644 | 0.3483 |
| CNRM-CM6-1 | −0.5 | 13.0809 | 37.9968 | 1.0541 |
| CNRM-CM6-1 | 0.0 | 37.9385 | 32.2736 | 3.9316 |
| CNRM-CM6-1 | +0.5 | 65.4791 | 19.7479 | 13.1405 |
| CNRM-CM6-1 | +1.0 | 78.1851 | 12.7725 | 26.3679 |

Persistence has no offset and remains **CESM2 Recall 60.3722%, Precision 34.2616%, FPR 8.1587%** and **CNRM Recall 54.4934%, Precision 29.0794%, FPR 6.5630%**. In this five-point sensitivity grid, restoring Persistence-level Recall occurs at +0.5 K, but FPR exceeds Persistence substantially: 17.6127% versus 8.1587% for CESM2 and 13.1405% versus 6.5630% for CNRM. This is a descriptive **finite grid** finding, not a proof that no other offsets, detectors or FPR-constrained operating points could do better.

## Prespecified v6.20 retrospective statistical analysis

- Input is **only the archived original v6.19 JSON**: verify source status, original frozen 0 K source replay, exactly five offsets and ten years for each of CESM2 and CNRM-CM6-1, original training-only P95, unmodified Persistence/truth counts and all TP/FP/FN/TN and rate identities.
- For each of ten source operating points, report FNO−Persistence **Recall, Precision and FPR** in percentage points. Compute **10,000 paired calendar-year resamples**, using the same resampled years for FNO and Persistence at each offset; use seed 20261207 for CESM2 and 20261208 for CNRM.
- Resample whole years within each GCM, **not overlapping daily launches or millions of grid cells**. Explicitly error for undefined denominators, rather than inventing missing rates or confidence bounds.
- Report percentile 95% intervals for each of 30 rate differences and the annual direction counts. This is **exploratory after observing v6.19 results**, not registered prior to the v6.19 outcomes, not blind and not proof of cross-model causal mechanisms.
- No selection of a best offset, no model retraining, no P95 re-estimation, no opening original Historical TAS nor future SSP245/SSP585 TAS values. No claim of independent future climate-shift event forecast skill.

This stage makes no policy recommendation about selecting a forecast operating point. A future threshold or calibration policy would require a non-overlapping Historical calibration cohort and untouched independent testing; the current 2005–2014 Historical validation has already been inspected, so it cannot also serve as a clean independent holdout.

Implementation: `scripts/analyze_cmip6_v620_frozen_offset_paired_year_uncertainty.py`, `tests/test_cmip6_v620_frozen_offset_paired_year_uncertainty.py`, `.github/workflows/e1-cmip6-v620-Historical-offset-year-bootstrap.yml`.

[Original v6.20 Actions #47929269620](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47929269620) was queued when this protocol was authored. **Do not claim validated v6.20 intervals before the real CI and its artifact are inspected.**
