# E1 v6.01 — Genuine novel-source SSP validation: readiness contract

**Scope:** Before any new claim of *prospective* climate-shift generalization, ensure there is **genuinely unexamined** source-model projected temperature target data, compatible model checkpoints, original native calendars and a frozen policy. This is a source-readiness gate, **not** a forecast experiment or manuscript result.

## Why old data cannot serve as fresh validation

The original AWI, BCC and CAMS 2040 and 2050 SSP245/SSP585 native daily-temperature fields have already been evaluated repeatedly in v5.48–v5.99. In particular, v5.81 selected transformations using future SSP outcomes in two source GCMs before evaluating a third. These experiments can be reported honestly as retrospective source-model projection studies, but inspecting those outcomes already means they cannot be used as a new *blind* 2040/2050 test.

The newest scientifically independent check should require **both**:
1. A **new GCM native source/member** not previously part of the three-model SSP cohort, with matched Historical, SSP245 and SSP585 source member, `table_id=day`, `variable_id=tas`, original native grid, units K and explicit calendar.
2. A **new, genuinely unexamined multi-year future window**, provisionally 2060–2069 inclusive. Prefer both pathways for the same single member/grid. Neither past or future target outcomes may be examined to choose forecasting models, postprocessing, thresholds or which GCM to report.

**Critical caveat:** Even a new GCM and 2060s window do not automatically prove independent holdout integrity. Audit source access history, checkpoint provenance, data selection, calendar, target resolution, and whether any 2060s outcomes had already shaped the choice of this test. The metadata-only field `access_history_attestation` is an **attestation**, not an independently verified access log.

## Exact experimental sequence, after metadata clearance

1. Download matched GCM member Historical/day/tas, SSP245/day/tas and SSP585/day/tas **without opening future target arrays for parameter selection**. Identify exact native calendar and 2060–2069 contiguous target dates, plus at least five valid native daily lead-in days.
2. Authenticate source identity and byte-level SHA256s; reject incompatible calendars/member IDs/grids and missing variables. A new external GCM grid will ordinarily differ from AWI/BCC/CAMS; **do not claim original native frozen FNO checkpoints can run on an incompatible grid without an explicitly justified, pre-frozen spatial harmonization pipeline**.
3. Verify the original model training, checkpoint and scalar-correction times against any newly acquired candidate source. No use of 2005–2014 original checkpoint selection years for new postprocessing fitting.
4. Freeze before looking at the new targets: baseline Persistence and fixed FNO policy, original P95 definition and whether threshold is within-source Historical or transported to the independent member, native lead-five evaluation, qualified >=3-day hot-run policy, FPR/CSI/Recall and complete-run omission, within-GCM original seed aggregation, and primary metric.
5. Evaluate whole, contiguous, calendar-correct 2060s summers using both SSP projections and original prechosen policy; document whether each model is genuine within-source transfer, cross-model transfer, or model retraining. If new GCM retraining is required, call this a **new trained model** (not frozen original checkpoint transfer).
6. Quantify uncertainty using whole summer-year blocks **within** the new GCM, separately by pathway. Do not treat the two SSPs, pixels, or seeds as independent source-model replicates or report spurious population-level model p-values.
7. Report source GCM-simulated future temperature as simulated target truth, **not physically observed weather of the future**. Include native grids, calendar, model IDs, year coverage, provenance SHA256, missing-data criteria, RMSE, Recall, FPR, CSI and hot-run omissions.

## Implementation and current status

- Metadata-only preflight: `scripts/preflight_cmip6_v601_new_ssp_source_access.py`.
- Contract tests: `tests/test_cmip6_v601_new_ssp_source_access.py`.
- Explicit source inventory: `data/metadata/v601_new_SSP_untouched_source_candidates.json`. **Currently zero verified candidates**. We do not manufacture dataset URLs, source SHA256s or human audit attestations.
- Workflow: `.github/workflows/e1-cmip6-v601-novel-ssp-source-preflight.yml`.

With an empty inventory, the correct CI output is **`BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE`**, even if the software tests and audit job succeed. The CI must never label that outcome `PROSPECTIVE_SSP_SKILL_CONFIRMED`, `SOURCE_VERIFIED` or `EXPERIMENT_COMPLETE`.

The v6.00 Historical retrospective evidence [verified #47689724993](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47689724993) remains the appropriate scientifically supported current results section; the older SSP strict cross-version replay remains 81/84, with three numerically traced AWI float32 P95 boundary discrepancies. Neither fills this new-source prospective validation gap.
