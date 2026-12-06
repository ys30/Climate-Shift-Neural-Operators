# E1 v6.04 — Three new GCMs: native time coordinates only

**Objective:** inspect exact source-native daily calendar coverage for 2060–2069 from already discovered and source-hashed `.zmetadata`, without opening any temperature data. This stage is an original-source **coordinate audit**, not the first blind SSP forecast test.

## Source cohort

- ACCESS-CM2 / `r1i1p1f1` / `gn` — original consolidated metadata reports 144 × 192 grid and `proleptic_gregorian`.
- CESM2 / `r10i1p1f1` / `gn` — 192 × 288 grid and `noleap`.
- CNRM-CM6-1 / `r1i1p1f2` / `gr` — 128 × 256 grid and `gregorian`.

The original v6.03 [successful metadata CI #47694075947](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47694075947) verified all nine metadata sources were accessible. Notable anomaly: ACCESS-CM2 SSP585 declared `days since 2201-01-01`, unlike its SSP245 `days since 2015-01-01`; the native offset values may still represent 2015–2100, and cannot be resolved by treating the reference origin as the data start date.

## Mandatory protections

1. **Only** fetch original `.zmetadata` files and `time/<integer chunk>` binary coordinate URLs under the public Pangeo `https://storage.googleapis.com/cmip6/` path. `tas/<chunk>` and any other climate variable chunk URL is refused. No source temperature forecast target is read.
2. Replay SHA256 for all original v6.03 metadata and hash each downloaded time-coordinate chunk. Use original Zarr 2 compressor codec and native numeric dtype.
3. Decode `time` using original CF units/calendar with `cftime`; require strictly contiguous +1 native day. Calendar-specific 360-day, 365-day and Gregorian leap-year lengths must be respected. Validate each 2060–2069 annual January 1–December 30/31 coverage separately for both future SSP pathways.
4. Do not infer actual date coverage from Zarr `time.shape` or the declared reference origin; construct it from the original numeric coordinate values.
5. Any failed store remains explicitly BLOCKED with a failure type; never claim that a Zarr metadata read or a time-only read confirms real SSP predictive skill.
6. Native model grids differ from previously trained original AWI/BCC/CAMS checkpoints. Even after time completeness passes, **cross-source checkpoint transfer is not yet established**, and a new GCM may require separately trained checkpoints, predeclared compatibility processing and untouched future target validation.

## Artifacts and claims

Code: `scripts/audit_cmip6_v604_three_new_gcm_time_coordinates_only.py`, tests: `tests/test_cmip6_v604_three_new_gcm_time_coordinates_only.py`, workflow: `.github/workflows/e1-cmip6-v604-three-gcm-time-only.yml`.

CI [v6.04](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v604-three-gcm-time-only.yml) publishes a native date coverage report. It **does not** validate original climate chunks, future historical GCM truth, frozen model compatibility, independent source access history or future forecasting performance.

Current scientific cross-model future generalization status remains **not yet established**; the existing v6.00 Historical-only evidence is retrospective. The 81/84 original future-SSP cross-version source equivalence remains a separate strict unresolved source issue.
