# E1 v5.68 — Exact one-ULP P95 boundary attribution for three AWI 84-row mismatches

**Status:** numerical counterfactual identified; **STRICT 84/84 original source equivalence remains FAILED (81/84)**. This is a diagnostic, not a threshold adjustment, corrected forecast, calibration or scientific source verification.

## Sources actually inspected

- Successful original reconstructed v5.65 84-row weighted confusion archive: [run 46237399588](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588).
- Successful original AWI daily frozen forecast archive used for this forensic run: [run 46744098211](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46744098211).
- BCC source [46737630758](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46737630758); CAMS source [46744129159](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46744129159).
- Independent whole-84 source mismatch table: [run 46739584034](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46739584034/artifacts/15537442567).

All AWI forecasts in the inspected archive are **already float32** at inference output. Removing a subsequent export float32 cast did not eliminate the source differences.

## Exact event-mask counterfactual

For each of the three nonmatching seed rows, one AWI native source forecast value **equals its original fixed Historical monthly-local P95 exactly in float32**. The production definition uses strictly `forecast TAS > P95`, not `>=`. Change only that single day/cell's forecast value from equality to the immediate **next representable float32** value using `np.nextafter(value, np.float32(np.inf))`. Recompute all qualifying >=3-consecutive-day masks and weighted TP/FP; the resulting *increase* equals the original v5.65 reconstructed minus v5.68 direct-native confusion counts:

| Frozen AWI case | FNO arm / seed | Native target index (0-based day, lat index, lon index) | Latitude | Counterfactual ΔTP area | Counterfactual ΔFP area | Explanation |
|---|---|---|---:|---:|---:|---|
| 2040 SSP245 | 4×, 11 | (63, 8, 11) | 33.19467875° | +1.673630327766 | +0.836815163883 | One additional qualifying run segment adds three area-weighted event days: 2 TP + 1 FP |
| 2040 SSP585 | 1×, 33 | (47, 1, 0) | 26.64925366° | 0 | +0.893768995545 | 1 FP event day |
| 2050 SSP245 | 1×, 33 | (36, 8, 20) | 33.19467875° | 0 | +3.347260655532 | 4 FP event days |

These exactly account for the previously reported **three** strict mismatches. For the other **three** AWI FNO arrays with an exact P95 equality, raising their equality pixel by one float32 ULP does **not** change the qualifying event-day confusion counts. This provides a useful negative control: **six arrays have equality pixels, but only the three anomalous arrays have a relevant >=3-day threshold-boundary sensitivity**.

The original observed-event denominators remain unchanged across all source rows; their maximum difference versus v5.65 was approximately 3.64e-12 weighted area units.

## Reproducible calculation (read-only, non-authoritative)

Use the downloaded AWI v5.68 artifact and v5.65 original reconstructed archive; do not alter or overwrite either. For example, after loading `AWI_2040_ssp245_original_native_daily_TAS.npz`, with `p95` derived from the archived `target_month`:

```python
import numpy as np
from scripts.cmip6_v568_threshold_kernel import event_confusion

with np.load("AWI_2040_ssp245_original_native_daily_TAS.npz",
             allow_pickle=False) as z:
    forecast = z["fno_weight_3_seed_11_TAS_K"].copy()
    threshold = z["historical_monthly_p95_K"][z["target_month"]-1]
    reference = z["reference_TAS_K"]
    latitude = z["native_latitude_degrees"]

original = event_confusion(reference, forecast, threshold, latitude)
position = (63, 8, 11)
assert forecast.dtype == np.float32
assert forecast[position] == threshold[position]
forecast[position] = np.nextafter(forecast[position], np.float32(np.inf))
counterfactual = event_confusion(reference, forecast, threshold, latitude)
assert np.isclose(counterfactual.tp-original.tp, 1.673630327766, atol=1e-8)
assert np.isclose(counterfactual.fp-original.fp, 0.836815163883, atol=1e-8)
```

Do not replace `original` with `counterfactual` in any released raw forecast or compute an artificially corrected scientific 84/84 PASS.

## Scientific interpretation and next check

This **identifies a sufficient numerical mechanism**, not historical causation: archived v5.46 source forecasts were not retained as raw Kelvin tensors in the v5.65 reconstructive audit, so one cannot conclusively assert that the original v5.46 inference produced one ULP more at these positions. Platform/torch numerical differences, original source evaluation environment, or other provenance differences still need examination.

For publication, keep v5.65 reconstructed operating points and v5.68 direct-native threshold sensitivity **separately and clearly named**. The independently reproduced direct-native 372-row fixed offset scan is explicitly exploratory, not source-equivalent or calibrated. Underlying independent climate-member count is **3**, not the 12 correlated year×scenario pairs or 84 arm/seed rows.
