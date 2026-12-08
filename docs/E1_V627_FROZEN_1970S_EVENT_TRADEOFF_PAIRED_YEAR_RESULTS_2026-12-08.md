# E1 v6.27 — Original frozen 1970s internal FNO hot-event uncertainty

## Verified source and scientific interpretation

The original [v6.26 1970s reserved selected-offset assessment CI #48112916699](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699) **SUCCEEDED**, original artifact **16191159911**. It source-authenticated each 1970–1979 Historical original TAS year against v6.22 and then evaluated **only the 0 K FNO forecast offset selected from 1960–1969** by original [v6.25 CI #48112541235](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112541235). CESM2 and CNRM-CM6-1 frozen v6.13 checkpoints and 1980–2004 train-only monthly coarse-grid P95 did not change. The 1970s forecast outcomes were never used to choose or change the frozen offset. No SSP future temperature values were opened.

## v6.27 source-only uncertainty analysis

The original initial workflow configuration failed before any job because its job identifier began with a numeral. The job ID was corrected (commit `acedd0429706aff2202f7fc67677d441003fa964`) without altering any original v6.26 source data or statistical rules.

The corrected [GitHub Actions v6.27 #48113724766](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766) **SUCCEEDED**, artifact **16192475850**. The original uploaded JSON and CSV were downloaded and read directly. Exactly **10,000 same-calendar-year paired bootstrap replicates** per GCM (seed 20261208 then 20261209) were completed, with all 1970–1979 original year confusion counts verified and source JSON SHA256 archived.

| GCM | FNO−Persistence metric | Observed difference, pp | 95% paired-year bootstrap CI, pp | Original years FNO higher / lower |
|---|---|---:|---:|---:|
| CESM2 | Recall | **−11.5262** | [−13.9307, −7.8388] | 0 / 10 |
| CESM2 | Precision | **−1.9303** | [−2.7258, −1.0575] | 1 / 9 |
| CESM2 | FPR | **−0.4178** | [−0.7166, −0.1423] | 3 / 7 |
| CNRM-CM6-1 | Recall | **−13.7061** | [−15.5961, −11.1831] | 0 / 10 |
| CNRM-CM6-1 | Precision | +0.9565 | [+0.0035, +2.0262] | 6 / 4 |
| CNRM-CM6-1 | FPR | **−0.9019** | [−1.0513, −0.7560] | 0 / 10 |

These intervals are a **descriptive retrospective internal Historical assessment**, not independent prospective generalization to 2060s SSP scenarios, and they do not account for interannual serial climate dependence. Original temperature grids are native source-verified, but the 5-day forecast/event detector itself operates on fixed **8×8 spatially averaged coarse grid cells** with 87 overlapping forecast launches per year; these are not 87 independent year replicates.

### Implications

The most defensible paper-level finding from v6.17–v6.27 is **a repeated disconnect between daily temperature RMSE and persistence-relative 3-day extreme-heat-event recall at the chosen coarse-grid event threshold**, across original Historical 2005–2014 and earlier 1970s internal assessment (with 1960s calibration exploration). With the bounded false-positive-rate criterion, the 1960s fixed-grid offset selection returned **0 K** for both GCMs; it carried to the reserved 1970s without improving FNO heat-event recall relative to Persistence. A simple constant Kelvin correction cannot be claimed to fix the demonstrated event-day tradeoff under the specified FPR constraint.

**Limits and research next steps:** This is not a causal diagnosis of smoothing or underdispersion without additional distributional analyses. The same 1970s native temperatures were previously inspected for quality control, so it was never literally untouched. New SSP245/SSP585 2060s temperature data remain unopened; no prospective climate-shift outcome is established. Before any future test, freeze native event definitions, baseline comparison, no-adaptation vs source-trained recalibration choices, and direct robustness checks on event false alarm burden.

## Reproducible GitHub components

- `scripts/analyze_cmip6_v627_frozen_1970s_assessment_yearpaired_uncertainty.py`
- `tests/test_cmip6_v627_frozen_1970s_assessment_yearpaired_uncertainty.py`
- `.github/workflows/e1-cmip6-v627-1970s-yearpaired-assessment-CI.yml`

All v6.27 computations used **original archived JSON confusion matrices only**, no new original Historical temperature re-read, no model retraining, no reselected offsets, no P95 fitting, and **zero future SSP TAS reads**.
