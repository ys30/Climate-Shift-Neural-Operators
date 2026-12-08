# E1 v6.26 — Reserved 1970s original Historical internal assessment, frozen 1960s-selected policy

## Original calibration policy frozen before assessment

[v6.24 1960s-only FNO fixed-offset run #48112015067](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112015067) succeeded and source-pinned 1960–1969 Historical forecasts for CESM2 and CNRM-CM6-1. [v6.25 source-only FPR-budget policy #48112541235](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112541235) **SUCCEEDED**, original artifact **16189124474**, with a frozen rule: among five original fixed offsets `[-1,-0.5,0,+0.5,+1] K`, require pooled FNO FPR ≤ same-1960s pooled Persistence FPR, then maximize pooled FNO Recall. Source-selected offset was **0 K for both GCMs**, with leave-one-year-out stability **10/10** for each; 1970s model forecast targets were still sealed at this decision point.

Original 1960s aggregate operating points for the selected 0 K: CESM2 FNO Recall **24.96%**, Precision **8.10%**, FPR **2.06%**, while Persistence had Recall **34.30%**, Precision **10.06%**, FPR **2.23%**. CNRM FNO Recall **29.48%**, Precision **15.80%**, FPR **1.37%**, while Persistence had Recall **42.26%**, Precision **14.91%**, FPR **2.11%**.

## Exactly defined internal assessment protocol

- After archived v6.25 source-locked policy selection, **open original Historical 1970–1979 JJA TAS for each GCM once per source-verified year**. Require SHA256 replay of the native compressed Zarr source chunks from the already completed v6.22 quality audit, and original v6.03/v6.04 metadata/v6.11 provenance chain plus the immutable v6.23, v6.24, v6.25 source JSON hashes.
- Use **unchanged original v6.13 FNO model checkpoints** trained only on 1980–2004 Historical JJA and the **unchanged 1980–2004 train-only monthly coarse-cell P95** authenticated from original v6.17 source JSON and per-month SHA256. Do not fit new P95, update model weights, choose epochs, calibrate bias or revisit 1960s temperatures.
- For each of **10 assessment summers per GCM**, run **87 common launch dates** with true recursive lead1–5 forecasts. Compare only **the already-frozen per-GCM selected 0 K FNO offset** versus original same-origin Persistence, scoring five-day horizons containing three or more consecutive strict-above-P95 exceedance days. No other four offset variants are evaluated on the 1970s, no alternate models, no teacher forcing.
- Record exact same source 1970s year indices, original TAS SHA fingerprints, native-to-coarse spatial pooling, per-year TP/FP/FN/TN with Recall/Precision/FPR, and descriptive frozen FNO/Persistence lead1–5 RMSE.
- Assessment is reserved from **offset selection**, but *not literally untouched*: v6.22 already read 1970–1979 native TAS for initial source QC and Persistence metrics. Both calibration and assessment precede FNO's training period; this is a **retrospective early Historical transfer diagnostic**, not a prospective independent future climate generalization test. Source years may be temporally correlated; multiple overlapping forecast windows are not independent samples.
- **Zero SSP245/SSP585 future TAS reads**, no FNO refit or final operating-point retuning based on assessment outcomes. Any observed failure should remain documented; do not change the selected 0 K post hoc.

Implementation: `scripts/evaluate_cmip6_v626_1970s_frozen_selected_offset_internal_assessment.py`, `tests/test_cmip6_v626_1970s_frozen_selected_offset_internal_assessment.py`, `.github/workflows/e1-cmip6-v626-reserved-1970s-frozen-offset-assessment.yml`.

[Original v6.26 CI #48112916699](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699) was queued when this protocol was recorded. **No 1970s forecast skill should be reported until the original CI completes and the original artifact is inspected.**

## Verified original 1970s assessment results

The original [v6.26 CI #48112916699](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699) **SUCCEEDED**, artifact **16191159911**, downloaded and inspected. The original source SHA-verified **1970–1979** fields were used exclusively for the already-1960s-selected **0 K** FNO/Persistence same-input comparison; no alternate offset was examined and no future SSP TAS was opened.

| GCM | Selected model | 1970s event Recall | Precision | FPR |
|---|---|---:|---:|---:|
| CESM2 | Frozen FNO 0 K | 26.6178% | 9.6391% | 2.4805% |
| CESM2 | Same-origin Persistence | 38.1440% | 11.5694% | 2.8983% |
| CNRM-CM6-1 | Frozen FNO 0 K | 29.1220% | 17.4371% | 1.5711% |
| CNRM-CM6-1 | Same-origin Persistence | 42.8281% | 16.4806% | 2.4730% |

The frozen FNO event Recall is lower than Persistence in **all 10/10** source years for each GCM. Native calendar sources were SHA authenticated before 8×8 coarse pooling. The 1970s difference remained consistent with the *qualitative* Historical calibration-era conclusion, despite lower coarse temperature RMSE. This was an internal early-Historical transfer test; reserved 1970s model event outcomes were not used to change the selected 0 K parameter.

A separate source-only [v6.27 1970s paired-year CI #48113724766](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766) has also **SUCCEEDED**, artifact **16192475850**, providing exact source-sha-hashed 10,000 paired calendar-year resampling intervals without any TAS read or model fit.
