# E1 v5.68 — Source replay feasibility and evidence gates (2026-11-29)

**Status: original frozen 3-GCM source archives identified; v5.68 calibration NOT RUN.**

## Source-level finding

The source-locked v5.34 AWI, v5.35 BCC and v5.36 CAMS evaluators each call the original frozen FNO inference function in the inner model/seed loop, evaluate episode masks, and write a **summary JSON**. Specifically:

- AWI: `scripts/evaluate_cmip6_v534_awi_duration_sensitivity.py`, original audit run #46109631398.
- BCC: `scripts/evaluate_cmip6_v535_bcc_duration_sensitivity.py`, original audit run #46117110466.
- CAMS: `scripts/evaluate_cmip6_v536_cams_duration_sensitivity.py`, original audit run #46117486346.

The original BCC/CAMS workflows restore Historical native-grid datasets and the matching immutable 18 checkpoint files, then reproduce original 3-day results. This is **evidence that the original scripts can compute continuous daily frozen forecasts**, not evidence that the currently uploaded summary artifacts contain raw continuous forecast arrays. The original duration sensitivity archives are small JSON summaries; do not treat them as `[91,lat,lon]` prediction tensors.

## Frozen sources verified as present in GitHub Actions metadata

| GCM | Original Historical archive run | Dataset artifact | Status |
|---|---:|---|---|
| AWI | 45857281051 | e1-cmip6-v45-awi-historical-only-training-data | GitHub artifact exists (not NPZ contents independently checked) |
| BCC | 45868844059 | e1-v51-bcc-historical-noleap-training-cohort | GitHub artifact exists |
| CAMS | 45900398047 | e1-v516-cams-native-historical-only-training-data | GitHub artifact exists |
| Three-GCM v5.65 | 46237399588 | e1-v565-three-GCM-original-frozen-native-3day-TP-FP-FN-TN-FPR | GitHub artifact exists |

The pinned v5.68 source-inventory workflow downloads these artifacts, computes SHA256, inventories numeric NPZ arrays, and writes `outputs/v568_source_inventory.json`. `npz_structure_readable` alone does not imply model/source-level validation and **cannot** authorize calibration.

## Reproduction plan / no leakage

1. Obtain an actual successful v5.68 inventory artifact and inspect keys, shapes, hashes and the v5.65 audit gate. If workflow failure occurs, inspect job log; do not assume success from a committed YAML file.
2. Build a separate SHA-pinned frozen-forecast exporter using the original AWI/BCC/CAMS inference functions, preserving exact native summer 91-day windows, grid and original Historical month-local P95.
3. At delta=0 K, regenerate event-day masks and strictly reproduce original source-based 3-day Recall, Precision, predicted-event-day area weights and independent v5.65 weighted TP/FP/FN/TN per original arm/seed. Do NOT average seed temperatures before event detection.
4. Seek genuinely out-of-training Historical calibration windows. Historical training archives alone do **not** establish an out-of-sample calibration partition; if unavailable, v5.68 must remain blocked rather than using any future SSP labels/targets for selection.
5. Only then freeze offset grid, Historical objective/budget and provenance manifest, and evaluate on SSP245/585 for 2040/2050 without retuning.

## Scope and independence

Native model simulated **daily mean TAS**, per-pixel run-qualified Historical monthly-P95 3-day events, not observed temperature maxima or regional heat-wave object tracking. Three independent GCM models, 12 correlated conditions, 54 original Historical-only checkpoints, 84 source arm/seed records. Never use 12/84/pixels as independent GCM replication.

## Evidence status checklist

- [x] Original aggregate v5.65 source result is documented and verified by successful prior run.
- [x] Historical archive names and run IDs mapped to original inference code.
- [x] Fail-closed source inventory code and workflow submitted.
- [x] Synthetic-source inventory unit tests added.
- [ ] Latest v5.67 figure workflow success independently verified.
- [ ] Latest v5.68 unit-test and inventory workflow success independently verified.
- [ ] Original continuous daily forecast export with checkpoint SHA and zero-offset reproduction completed.
- [ ] Independent Historical calibration periods verified as disjoint from all training dates.
- [ ] Any v5.68 calibrated future-SSP result produced.


## 2026-11-29 provenance correction: original Historical validation is NOT untouched calibration

Original Historical frozen training and model-selection implementations confirm:

- `scripts/run_cmip6_v47_historical_arms.py` (AWI): train 1980–2004 (900 sparse daily pairs); validation 2005–2014 (240 sparse daily pairs); checkpoint chosen by Historical validation MSE.
- `scripts/run_cmip6_bcc_v53_historical_arms.py` (BCC): train 1980–2004; validation 2005–2014; unweighted Historical validation MSE used for checkpoint selection.
- `scripts/run_cmip6_v517_cams_historical_arms.py` (CAMS): 900 train / 240 validation; the original module explicitly states 2005–2014 validation selects checkpoints, not untouched testing.

Therefore **neither the 1980–2004 training cohort nor the 2005–2014 checkpoint-selection cohort qualifies as an independent Historical-only calibration cohort**. Merely disjoint training/validation masks is insufficient, because the frozen checkpoint has been selected using the validation years.

The v5.68 threshold kernel now includes `assert_calibration_not_checkpoint_selected()`, which rejects candidate calibration years overlapping either original train or checkpoint-selection years. A hypothetical pre-1980 Historical candidate must first be provenance-verified on the same native grid and genuinely never used in training or model selection, and must be evaluated for distributional relevance. It is **not claimed to be available or suitable**. Since the standard CMIP6 Historical experiment ends in 2014, dates after 2014 must not be silently labeled Historical; they may instead belong to SSP simulations.

If an independent calibration source cannot be secured, maintain the original zero-offset replay and report threshold sensitivity as an **exploratory, pre-specified fixed-grid diagnostic** rather than labeling its selection/effectiveness independent or leakage-free. SSP forecasts/labels may not be used to choose offsets in either design.

This section supersedes any earlier suggestion that simply splitting the existing 2005–2014 validation cohort would create untouched model-selection-independent calibration.

