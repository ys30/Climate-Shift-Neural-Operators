# E1 v5.95 — Fixed training-only P95 event-margin diagnosis protocol

**Status:** v5.95 [source-locked CI run #47607686219](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47607686219) was queued at manuscript protocol creation. Do not report real event-margin results until the complete job succeeds and publishes its artifact.

## Why this diagnostic is needed

The three native GCM Historical back-tests show that temperature RMSE, duration-qualified hot-event Recall, and false-positive rates do not respond alike to scalar-bias correction. The model-adjustment analysis [v5.94 success #47606634224](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47606634224) found a **heterogeneous CSI response**, including positive incremental CSI in BCC even though corrected BCC CSI remains below Persistence. This motivates a descriptive threshold-distance audit, not a post hoc search for a better event threshold.

## Locked source and diagnostic rule

- Same actual AWI/BCC/CAMS Historical 1970–1979 *untouched* source tensors from original successful v5.87/v5.84/v5.89 frozen 5-day prediction archives.
- Same unmodified original train-only 1980–2004 local monthly daily mean TAS P95 reference and 1960s-only scalar offsets; original FNO seeds 11,22,33 remain fixed.
- Exactly 87 forecast target days for each calendar-year summer; no event runs spanning adjacent summers.
- Same pixel-native duration-qualified event indicator: **≥3 consecutive days above P95**, computed separately from observed and predicted time series.
- Partition each original target time/latitude/longitude record by **observed** signed Kelvin margin `actual TAS - training P95`, not by a predicted margin or retrospectively selected risk score.
- Predeclared fixed Kelvin bands: `(-∞,-2), [-2,-1), [-1,-0.5), [-0.5,0), [0,0.5), [0.5,1), [1,2), [2,+∞)`. Exact equality to P95 is *not* a hot exceedance.
- Preserve original cosine-latitude area weights, and independently recompute TP, FP, FN, TN for each individual year, GCM, model and frozen seed before aggregating margin bands. Every band sum must exactly reproduce that same original year/model's v5.92 archived event contingency within numeric tolerance.
- For descriptive summaries, report conditional Recall **among true qualified event-days within the given observed-margin band** and conditional FPR **among non-event-days within the same observed-margin band**. Do not confuse these with full-model Recall/FPR or treat them as event probability forecasts.

Expected audit output: 3 GCMs × 7 original seed/model paths × 8 fixed bands = **168 aggregate rows**, and the same times 10 calendar years = **1,680 yearwise binned confusion records**. Event denominators that are genuinely zero should remain undefined/missing, never be replaced with zero or one.

## Preventing leakage and unwarranted claims

This is explicitly a *diagnostic on already-inspected* 1970s model validation years. It cannot serve as independent hypothesis validation, causal mediation of the error trade-off, a calibrated future SSP operating point, or prospective threshold selection. All thresholds and original model selection are fixed upstream. Diagnostic stratification by **ground truth margin** cannot be used directly at forecast time because true target temperature is unavailable until observed.

The earlier v5.92 paired-year exploratory intervals and v5.93 leave-one-year-out sensitivity should be described separately. Neither permits declaring random GCM population significance. Original 84-row future replay still only matched 81/84 and must not be represented as fully equivalent.

## Implementation and CI evidence

- Script: `scripts/diagnose_cmip6_v595_three_gcm_fixed_p95_margins.py`
- Contract tests: `tests/test_cmip6_v595_three_gcm_fixed_p95_margins.py`
- Workflow: `.github/workflows/e1-cmip6-v595-three-gcm-fixed-p95-margins.yml`
- Expected archived provenance: original AWI [#47588749423](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47588749423), BCC [#47555274435](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555274435), CAMS [#47592209944](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47592209944), original 1970s independent holdouts, and audited v5.92 annual confusion [#47604077600](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600).
