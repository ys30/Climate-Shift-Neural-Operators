# E1 v6.19 — Fixed forecast temperature offsets and event operating-point sensitivity

## Motivation and verified source finding

The original [v6.18 CI #47917591533](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47917591533) passed and established a nontrivial descriptive Historical-only operating-point tradeoff in two new GCM members: v6.13 frozen coarse-grid FNO lowered RMSE at leads 1–5, but relative to Persistence reduced P95-qualified five-day hot-event Recall in all 10 validation years in each GCM. FNO's FPR also declined. The original Historical 2005–2014 validation was inspected in previous studies; this is not blind, nor future SSP generalization.

## Predeclared fixed-offset sensitivity (not calibration)

1. **Freeze everything from v6.17:** 1980–2004 original Historical JJA monthly per-source-GCM coarse-grid-cell P95 (separate June, July, August, strictly > quantile); 2005–2014 Historical evaluation; v6.13 two existing original frozen FNO2d checkpoints; 87 common JJA initial dates and five recursive forecast days per launch, with no teacher forcing and three consecutive exceedance days required **within each 5-day horizon**.
2. Before evaluating the new sensitivity outputs, fix **five additive forecast-only offsets** `[-1.0, -0.5, 0.0, +0.5, +1.0] K`. Apply offset only to the already-frozen FNO forecast Kelvin field **after** recursion. This does NOT change model weights, intermediate recursive forecasts, target Historical temperatures, monthly training-only P95 thresholds, or zero-offset Persistence. Positive offset means more FNO event-day predictions and generally more false alarms; negative offset means fewer.
3. Require original compressed Historical source SHA256, original v6.13 checkpoint SHA, v6.15 same-date recursive RMSE replay, v6.17 training-only monthly P95 SHA256, and exact zero-offset FNO and Persistence event confusion replay for each of the **20 GCM×year cohorts**. Also require source v6.18 JSON SHA to match exactly.
4. Record all **five offsets for both GCMs and all ten validation years** (100 GCM×year×offset rows). Compare TP, FP, FN, TN, Recall, Precision and FPR. Do **not** select a winner, tune offset to a target FPR, compute prospective performance for a selected offset, or claim threshold calibration. These are five explicitly **post hoc descriptive sensitivity settings** motivated by already-seen Historical outcomes. They should not become final model operating points without a disjoint independent calibration/verification design.
5. Do not read SSP245 or SSP585 temperature chunks, refit/train FNO, or infer native-resolution extreme temperature/heatwave skill. Data remains unweighted 8×8 area-averaged coarse grid; forecast origins overlap and are not independent.

## Sources and implementation

- `scripts/evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity.py`
- `tests/test_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity.py`
- `.github/workflows/e1-cmip6-v619-frozen-Historical-fixed-offset-events.yml`

[GitHub v6.19 run #47925765705](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47925765705) was queued at protocol creation. **Do not claim sensitivity results until its original source-authenticated artifact passes.**
