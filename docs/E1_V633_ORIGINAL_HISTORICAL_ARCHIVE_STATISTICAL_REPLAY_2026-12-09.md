# E1 v6.33 — Original archived 1970s statistical replay and manuscript provenance (2026-12-09)

## Purpose and source identity

This stage independently re-opens **the archived JSON files**, not original climate temperature grids, from the original [v6.26 Historical assessment run 48112916699](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699) and [v6.27 year-paired uncertainty run 48113724766](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766). Both are original successful runs. The two artifacts are downloaded via the original run IDs rather than reconstructed from prose.

[New original-artifact statistical replay CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368279528).

## Immutable replay checks

- Validate the raw byte SHA256 of the original v6.26 JSON against v6.27's stored `original_v626_JSON_SHA256`.
- Import the existing original v6.27 `verify()`, `rates()` and `analyze()` routines and check exactly two named source GCMs, ten unique years 1970–1979 in each GCM, an unchanged 0 K calibration-only offset, fixed five-day/87-launch event definition, and each integer TP/FP/FN/TN total against original coarse-grid dimensions.
- Rerun exactly **10,000 source-defined calendar-year paired bootstrap replicates** per GCM with original seed 20261208; require full JSON field equality against the archived v6.27 report except for the source SHA appended in v6.27's original file-writing wrapper.
- Verify both FNO and Persistence have the same truth-positive denominator for each GCM/year, with FPR denominators drawn only from original negative event days.
- Export all 20 source-year rows of original counts and rates plus original aggregated GCM metrics and bootstrap intervals; preserve archive file SHA fingerprints.

## Scientific interpretation

If this audit passes, original **Historical event-confusion and statistical-summary reproduction** is verified from archived JSON bytes. It does **not** imply bitwise reproduction of the original FNO forecast temperature arrays, full pipeline retesting, or resolution of the separate old 81/84 cross-version source-equivalence discrepancy.

Historical Results remain: CESM2 1970s FNO-minus-Persistence Recall = −11.5262 percentage points, paired-year 95% interval [−13.9307, −7.8388]; CNRM-CM6-1 = −13.7061 points [−15.5961, −11.1831]. Under the frozen 1960s-calibrated 0 K offset, the FNO Recall was lower in ten out of ten original Historical summers in each GCM. These are **within-GCM retrospective and serial-dependence-unadjusted** results, not evidence of prospective future 2060s SSP generalization.

## Code

- `scripts/audit_cmip6_v633_original_v626_v627_archive_replay.py`
- `tests/test_cmip6_v633_original_v626_v627_archive_replay.py`
- `.github/workflows/e1-cmip6-v633-original-archive-statistical-replay.yml`

No new climate temperature bytes are accessed; no calibration/training/checkpoint evaluation occurs; no future SSP result is claimed. Next candidate work: compare statistical consistency and historical source event denominator across all archived years, then complete independent future source acquisition attestation before any prospective SSP scoring.
