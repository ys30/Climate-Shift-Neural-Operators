# E1 v5.84: Original frozen BCC true lead-5 forecast tensors on real 1960–1979 Historical daily TAS

**Status:** Original BCC [v5.83 successful source CI #47555089655](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555089655) independently exported and SHA-verified the complete native **7,300 days** of Historical Kelvin `tas` at 23×23 Western-US native grid resolution: 1960–1969 and 1970–1979, **3,650 days per decade**. The initial exporter failure [#47549861519](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47549861519) was fixed by decoding noleap CF coordinates as original *dates* rather than assuming timestamps at midnight; strict full-calendar coverage still holds. The source artifact **15946334877** includes complete provenance and two compressed actual-source NPZs.

The new [v5.84 original frozen inference CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v584-bcc-real-historical-frozen-lead5-forecast.yml) has been started but should **not be called successful until actual execution and source archive verification are complete**. No model corrections or calibration gains have been claimed.

## Source-locked baseline forecasting design

- Only the **original BCC 1980–2004 Historical-trained and 2005–2014 checkpoint-selected FNO4×** (weight 3; original seeds 11, 22, 33) is used. All 18 original FNO/UNet source checkpoints are SHA-verified against the original v5.1 Historical NPZ **before** access to the new 1960–1979 source arrays.
- Predictor preserves original Historical-only mean, standard deviation and **monthly per-native-cell P95**. No refit, no SSP opening, no teacher forcing or intervention.
- For every Historical year, the native-calendar June 1–August 31 temperatures form **92 contiguous source days**. Precisely **87 native June 6–August 31 evaluation targets** share common origin-day dates across models. The FNO is recursively applied five times to the original truth temperature on target minus five days, **without any intermediate target temperature**.
- Two independent decades `correction_fit` (1960–1969) and `untouched_validation` (1970–1979) are processed **separately**, each containing exactly `10×87×23×23` target temperatures, matching five-day Persistence, and original-frozen FNO4× forecasts for three original seeds.
- Each decade's 3D daily TAS fields and original P95 are stored in a source-hashed NPZ; each file includes full `year_ids`, `target_month` and native latitude/longitude. The new output contains eight descriptive baseline rows (two periods × four models, counting FNO seeds separately) and a source/frozen-checkpoint SHA256 manifest.
- **No correction parameters are selected, no calibration policy is fitted or evaluated**, and the second decade is not used to choose any adjustment.
- Evaluation of sustained hot-event runs **must treat all ten summers as separate contiguous series**; concatenating 1970–1979 summers would spuriously connect August to the following June. Run boundaries June 6 and August 31 are censored.

## Why it matters scientifically

These are the first full Historical-native daily continuous calibration/holdout source windows wholly disjoint from the original frozen model training and checkpoint-selection cohorts. Importantly, both new decades precede 1980, so the design is *backward* relative to frozen training years and cannot demonstrate prospective chronological skill or future SSP generalization.

After v5.84 succeeds, fit any prospective bias/variance correction rule exclusively on 1960–1969, **predeclare the loss/operating threshold and freeze parameters** before any use of 1970–1979 for selection. Then evaluate untouched Historical predictions separately across RMSE, P95 event Recall, FPR, CSI and complete event omission. This is an independent within-Historical test only. Historical 2040/2050 SSP evaluations have already been inspected and are not newly untouched tests. Three-GCM reproducibility requires corresponding original native data exports and frozen Historical forecasts for AWI and CAMS.

## Files and tracking

- [Verified v5.83 real BCC daily Historical source report](E1_V583_REAL_BCC_PRE1980_NATIVE_HISTORICAL_SOURCE_EXPORT_2026-12-05.md)
- [v5.84 true-lead-five source-locked inference code](../scripts/run_cmip6_v584_bcc_real_historical_frozen_fno_lead5.py)
- [v5.84 original checkpoint and real-native Historical CI](../.github/workflows/e1-cmip6-v584-bcc-real-historical-frozen-lead5-forecast.yml)
- Older strict cross-version source equivalence remains **81/84 FAILED** and is unrelated to the current real-Historical source export success.
