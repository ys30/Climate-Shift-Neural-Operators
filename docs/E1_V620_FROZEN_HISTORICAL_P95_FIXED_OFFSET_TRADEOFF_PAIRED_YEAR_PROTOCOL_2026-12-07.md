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

## Final source-verified v6.20 result

The initial CI #47929269620 failed **only** because one test expected error wording excluding the correctly raised `Invalid full forecast cell counts` on intentionally corrupted confusion counts. The scientific computation did not execute. The regression error-pattern was broadened without weakening any source checks (commit [1f20103](https://github.com/ys30/Climate-Shift-Neural-Operators/commit/1f2010341604ca031403c419518970004b3163c1)).

The corrected original [v6.20 Actions #47935182295](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47935182295) **SUCCEEDED**; downloaded artifact **16110283363** was independently checked and contains the complete source-verified original JSON and CSV. **All 100 GCM-year-offset cohorts, 10,000 within-GCM paired calendar-year resamples and zero SSP target reads passed.**

| GCM | FNO forecast shift | ΔRecall, pp [95% paired-year CI] | ΔFPR, pp [95% paired-year CI] | ΔPrecision, pp [95% paired-year CI] |
|---|---:|---:|---:|---:|
| CESM2 | −1.0 K | −53.80 [−56.21, −51.32] | −7.62 [−8.38, −6.85] | +11.89 [+6.99, +16.82] |
| CESM2 | −0.5 K | −41.42 [−42.83, −39.60] | −6.51 [−7.24, −5.79] | +10.53 [+7.70, +12.85] |
| CESM2 | 0 K | −13.51 [−15.95, −11.23] | −1.90 [−2.65, −1.21] | +0.27 [−1.34, +1.93] |
| CESM2 | +0.5 K | +10.10 [+8.31, +12.19] | +9.45 [+8.47, +10.51] | −12.28 [−13.69, −10.74] |
| CESM2 | +1.0 K | +20.17 [+18.49, +22.13] | +22.56 [+21.48, +23.58] | −18.67 [−20.19, −17.06] |
| CNRM-CM6-1 | −1.0 K | −49.68 [−53.07, −45.36] | −6.21 [−7.13, −5.38] | +11.49 [+7.09, +16.57] |
| CNRM-CM6-1 | −0.5 K | −41.41 [−44.52, −37.22] | −5.51 [−6.36, −4.75] | +8.92 [+6.97, +11.10] |
| CNRM-CM6-1 | 0 K | −16.55 [−17.81, −15.04] | −2.63 [−3.09, −2.25] | +3.19 [+2.10, +4.10] |
| CNRM-CM6-1 | +0.5 K | +10.99 [+8.77, +12.54] | +6.58 [+5.48, +7.40] | −9.33 [−10.43, −8.14] |
| CNRM-CM6-1 | +1.0 K | +23.69 [+22.11, +25.04] | +19.80 [+18.37, +20.82] | −16.31 [−17.39, −15.10] |

All ten Historical years support the higher Recall and higher FPR directions at +0.5 K for both GCMs. These CIs **do not account for interannual autocorrelation or the fact that these operating points were explored after looking at Historical validation results**. There is no selected `best offset` and no prospective independent climate generalization claim. In particular, this five-point grid cannot rule out a feasible intermediate offset, different detector or calibration policy.

**Next scientific gate:** source-only feasibility audit for genuinely disjoint older Historical summers (for example, 1960–1979) as candidate calibration data, without opening temperature targets or choosing offsets at this stage. Historical calibration must be separated from both 1980–2004 fitting and already inspected 2005–2014 validation, and later independently evaluated. Calibration on 1960–1979 is pretraining chronologically and may face climate nonstationarity; evaluate this as a limitation. No post-2014 Historical period is assumed available.
