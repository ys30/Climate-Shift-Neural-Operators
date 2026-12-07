# E1 v6.06 — Two-date original Historical TAS quality pilot (CESM2, CNRM-CM6-1)

## Design and data-isolation contract

Based on actual successful [v6.05 source-join #47740436771](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47740436771), two genuinely different original native grids have qualified **time coordinates** for Historical and 2060–2069 in both SSP245/SSP585: CESM2 r10i1p1f1 (192×288 noleap) and CNRM-CM6-1 r1i1p1f2 (128×256 Gregorian). Those have not been established as interchangeable with the original AWI/BCC/CAMS frozen checkpoints.

This pilot predeclares exactly two Historical sampling dates **per GCM**: 1980-07-15 in the existing historical training-era period and 2005-07-15 in the disjoint historical checkpoint validation-era period. They are examined only as **sample data-quality probes**, not used to train models or select checkpoints. Dates are located by original native calendars and the already authenticated Historical coordinate origin, not by assuming 365.25 days.

The code re-fetches exact source-pinned Historical `.zmetadata`, verifies SHA256 against original v6.03 and v6.04 artifacts, then reads ONLY specifically authorized original Historical `tas/<time_chunk>.0.0` native Zarr binary chunks. A refusal gate prevents downloading any original `ssp245`/`ssp585` TAS binary data. Chunk byte size is capped at 225 MB; uncompressed logical array is capped at 250 MB, each original raw compressed blob is SHA256 recorded.

Measured for the selected dates: grid shape, proportion finite, raw finite Kelvin min/max/mean, all-cell-finite flag and a loose 150–350 K plausibility range. Values are **not imputed, clipped, normalized, threshold-tuned or fitted**. Out-of-range samples are reported, not coerced into a PASS. A missing chunk or invalid source metadata fails the pilot.

## What the result is NOT

- Two original date slices do **not** establish all 1980–2004 and 2005–2014 Historical TAS values are available or finite.
- Downloaded Zarr chunks can contain other Historical days in the same native chunk; **only the two predeclared day slices are scored**. No future SSP array chunk is requested.
- No training-only P95 thresholds, FNO fits, model selection, precision/recall or model forecasts are performed.
- Original 2015 CESM2 Historical–SSP boundary overlap is avoided by retaining Historical 1980–2004 training and 2005–2014 checkpoint selection windows, with no 2015 data merged.
- Any first independent 2060s SSP evaluation still requires complete Historical training data, an authenticated native-grid model, a locked evaluation protocol, verified source-data access history and no future-outcome tuning.

## Implementation

- `scripts/audit_cmip6_v606_new_gcm_historical_tas_quality_pilot.py`
- `tests/test_cmip6_v606_new_gcm_historical_tas_quality_pilot.py`
- `.github/workflows/e1-cmip6-v606-historical-tas-sample-only.yml`
- Original source CI [v6.06 #47746913324](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47746913324), queued at document creation; any later failure must be diagnosed from logs rather than relabeled as a quality result.

**Interpretation:** successful run establishes only bounded original Historical data samples from two newly qualified CMIP6 source models. It does not extend v6.00's retrospective scientific findings to future SSP skill.
