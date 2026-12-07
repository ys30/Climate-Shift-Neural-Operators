# E1 v6.08 — Predeclared four-season Historical Persistence pilot

**Purpose:** Extend the original successfully source-replayed [v6.07 Historical three-day windows](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47760681954) beyond the single July month, without inspecting any 2060s SSP future temperature values.

## Prespecified data and task

- Two independent GCM source names only: CESM2 `r10i1p1f1` `gn` native 192×288 noleap; CNRM-CM6-1 `r1i1p1f2` `gr` native 128×256 Gregorian.
- Two disjoint Historical eras only: **1980** (training-era spot check) and **2005** (checkpoint-validation-era spot check). No 2015 CESM2 overlap is ever merged.
- Four fixed seasons per era: **January 15, April 15, July 15 and October 15**, each followed by two native calendar days.
- Total: **16 nonoverlapping three-day windows**, two next-day Persistence pairs each, 32 prediction-day comparisons within sampled global grids. This does not equate to 32 independent GCM replicates.
- Original Zarr TAS chunks retrieved only from a hardcoded `historical` path, de-duplicated across windows, capped at **24** compressed original chunks, each independently SHA256 logged in the output. A window crossing a Zarr chunk boundary reads the adjacent Historical chunk only.
- All four previously successful July windows MUST match v6.07 RMSE and original raw-source chunk SHA256 **exactly**. This is an independent run-level regression preventing silent calendar shift, changed source archive or accidental dataset substitution.
- Report every window's Persistence RMSE and native-grid temperature sanity check. The strict source sampling does not impute or clip missing temperature. Future SSP TAS chunk reads = **0**.

## Interpretation safeguards

The diagnostic can identify seasonally different sample-day Persistence errors, and validates whether original native input-to-target day alignment works across the major seasons. These four sample dates per Historical era **do not** establish whole-year forecast performance or statistical significance. CESM2 and CNRM have different native grids and different climate projections, so absolute RMSE comparisons must not be interpreted as a controlled model skill benchmark.

No FNO checkpoint has been trained for the new original native source member; no original AWI/BCC/CAMS checkpoint is assumed transferable, no Historical train-only P95 threshold has been fitted, and no SSP forecast/target data is read or scored. The original legacy 81/84 strict future-SSP source mismatch remains an unrelated open documentation issue.

Implementation: `scripts/audit_cmip6_v608_two_gcm_four_season_historical_persistence.py`; regression tests `tests/test_cmip6_v608_two_gcm_four_season_historical_persistence.py`; workflow `.github/workflows/e1-cmip6-v608-four-season-historical-persistence.yml`.

[GitHub Actions run #47760975467](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47760975467) is the original predeclared v6.08 CI, queued at document creation. Success may be claimed only after the job and its 16-row source artifact have been verified.
