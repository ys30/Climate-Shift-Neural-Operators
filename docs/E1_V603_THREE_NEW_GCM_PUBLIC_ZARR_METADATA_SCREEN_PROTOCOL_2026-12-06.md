# E1 v6.03 — Three newly discovered GCMs: source-native Zarr metadata preflight

**Purpose:** advance from publicly catalogued candidate GCMs to bounded original Zarr **metadata** checks without opening any past or future daily-temperature array, fitted model, time-coordinate chunk or evaluation outcome.

The [successful v6.02 public catalog discovery #47692375192](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47692375192) found **235 distinct source/member/grid combinations across 33 GCM source names** in the original Pangeo public Google Cloud catalog, with all Historical, SSP245 and SSP585 `day/tas` metadata references. The number of new **independent GCMs** is 33 names, not 235 independent physics models. The 235 number includes additional within-model ensemble members and sometimes grids.

## Bounded first three original source names

Predeclared for this technical screening: `ACCESS-CM2`, `CESM2`, `CNRM-CM6-1`. For each original GCM, choose the **first lexicographically sorted original (member_id, grid_label)** among the already-bounded v6.02 candidates, without opening temperature predictions or selecting by forecast performance.

For each of three experiments `historical`, `ssp245`, `ssp585`, the reader fetches ONLY the original public Zarr v2 consolidated `.zmetadata` file from the corresponding original Pangeo `gs://cmip6/` URL. A 24MB hard cap is enforced per metadata request. Read root attributes and metadata for `tas`, `time`, `lat/lon` variables if declared: array **shapes, chunks, dtype, dimensions, variable unit and declared calendar**. Missing metadata becomes an explicit unavailable status for that store, not a silent success.

A source that passes this step **still is not verified** for:
- Exact actual 2060–2069 calendar dates, chronological continuity, required days of source lead-in, missingness or monotonic coordinate values; these need independent coordinate-only verification, not inferred from shapes.
- Temperature units beyond metadata declarations, actual source chunk checksums, physical data correctness or full native data coverage.
- A genuinely unexamined model/source/test-cohort or auditable human prior access history.
- Ability to use a checkpoint trained on **AWI/BCC/CAMS native grids** with a new GCM grid. Existing original FNO weights are **not assumed grid-compatible**, and using a new GCM could require explicitly retraining and revalidating its own model.
- Any future SSP test accuracy or generalization result. This step reads neither observational truth nor original model simulated future temperature values.

**Integrity:** All original v5.92–v6.00 backward Historical results remain untouched. The old 81/84 strict cross-version SSP source replay mismatch remains unresolved under the original `>` P95 rule; the v5.99 one-ULP result is a numerical diagnostic, not source equivalence.

## Implementation

- `scripts/inspect_cmip6_v603_new_gcm_zarr_metadata_only.py`
- `tests/test_cmip6_v603_new_gcm_zarr_metadata_only.py`
- `.github/workflows/e1-cmip6-v603-new-gcm-zarr-metadata-only.yml`
- Source artifact: v6.02 original `e1-v602-public-Pangeo-new-GCM-paired-day-tas-CATALOG-CANDIDATES-ONLY` from run #47692375192.

**Outcome labels:** If all public metadata downloads work, the result can state `CONSOLIDATED_METADATA_READ_ONLY` per experiment, but **never** `PROSPECTIVE_SSP_VALIDATION_COMPLETE`, `2060s_YEAR_COVERAGE_VERIFIED`, or `ORIGINAL_FNO_CHECKPOINT_TRANSFER_SUPPORTED`.
