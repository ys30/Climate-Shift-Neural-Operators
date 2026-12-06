# E1 v5.86 — Preregistered AWI/CAMS real-Historical replication of the BCC v5.85 split-decade correction

**Status (2026-12-05): DESIGN ONLY — NOT RUN.** BCC v5.83–v5.85 has real-source verified successful Actions; AWI and CAMS outputs do **not** yet exist under this protocol. This document commits the criteria before inspecting AWI/CAMS holdout scores. It does not change the archived v5.85 results.

## Research question

Does a single source-fitted, cos(latitude)-weighted additive correction of frozen FNO 4× true five-day forecasts improve average temperature RMSE while producing heterogeneous or adverse changes in sustained local-P95 heat-event fidelity across independent GCM sources?

## Locked sources and cohort separation

1. Select the exact original AWI and CAMS Historical simulations, variant IDs, native calendars, native coordinate grid, checkpoint SHA256 values, seed IDs 11/22/33, weight-3 FNO4× architecture, training mean/std and *training-only* native local monthly P95 documented in their original successful source artifacts. Do **not** silently reuse BCC values or switch grid/calendar/variant. If a source cannot be matched unambiguously, mark its cohort **NOT EVALUABLE**, not zero events or a failed prediction.
2. Export complete real Historical daily `tas` with native calendar-aware time coordinates for 1960–1969 (fit) and 1970–1979 (untouched evaluation). Validate calendar completeness for every year, monotonic unique times, grid/coordinate equality, finite Kelvin temperatures, physical value bounds, exact CMIP6 source identity and SHA256 for all immutable inputs. Calendar lengths differ; do not hard-code 365 when the original source uses another calendar. **Verified actual CAMS v5.16 native CF calendar is gregorian (NOT noleap), 3,653 days in 1960–69 and 3,652 in 1970–79.** This corrects the preliminary v5.82 calendar assumption; original AWI proleptic_gregorian and BCC noleap remain unchanged. Require a complete June 1–August 31 source segment for each year, including five native forecast lead-in days.
3. Both evaluation blocks must remain disjoint from the original checkpoint fit and selection years (original BCC 1980–2004 and 2005–2014 are established, but AWI/CAMS exact cohorts must be inspected individually). Report the relationship to each source's original training epoch. These earlier decades constitute **backward-in-time transfer**, not prospective or external observational validation.
4. All evaluation dates: common June 6–August 31 target days within each of ten years, always forecast target `t` from observed `t−5` by five recursively rolled-out FNO steps, **without intermediate teacher forcing**. Persistence uses the very same origin field. Preserve native cells and area weights; no regridding or future-data normalization.

## Frozen correction and independent evaluation

For source `g` and frozen seed `s`, fit exactly one scalar (Kelvin) in the 1960s:

`b[g,s] = sum_{1960s summer targets,lat,lon}(cos(lat) * (tas_true − tas_FNO)) / sum(cos(lat))`

Sum the weights over **every date/cell**, not only spatial cells. Apply `tas_FNO_corrected = tas_FNO + b[g,s]` to the untouched 1970–1979 outputs, once. No clipping or refitting based on the latter decade. No new test-selected correction strengths, thresholds, or learned selection policies.

Predeclare outputs: per-seed and seed-mean area-weighted RMSE (K), three-day-qualified local Historical P95 event-day Recall, FPR, Precision, CSI, and percentage of true sustained runs entirely missed. Recompute event-run qualification **within** each year only; June–August boundaries are censored and must not be bridged between years. Count empty-denominator events explicitly as N/A rather than converting to zero. Preserve the original source/native threshold and latitude weighting. Report Persistence, unchanged FNO4× and corrected FNO4× in identical evaluation cells/times.

## Verification gates and CI dependency plan

- **Gate A — provenance:** cite the original AWI/CAMS Historical export/checkpoint SHA source; verify variant/calendar/grid/monthly-P95 and all 18 expected original checkpoint entries if that original experiment actually contains 18. Do not declare the BCC SHA or inventory sufficient for other models.
- **Gate B — raw source:** independent 20-year source export; validate per-year daily completeness and encode dates as calendar-safe strings. Save source hashes, metadata, QA counts and raw immutable source archive.
- **Gate C — frozen inference:** verify all weights and preprocessing before prediction. Save fit/holdout original `tas`, FNO-seed prediction, Persistence and `year_ids` arrays with content hashes. CI must assert no `1970s` truth is accessed during fitted-bias computation.
- **Gate D — separated scoring:** compile 1960s `b[g,s]`, then generate original/corrected holdout metrics. Unit-test weighting normalization and summertime run boundaries with synthetic fixtures before real scoring. Save full per-seed csv, aggregate csv, fit coefficients and input/output SHA manifest.
- **Gate E — cross-GCM audit:** independently replay all three sources (BCC unchanged, AWI, CAMS), verify metric definitions and provenance side by side. Test source-level sign consistency but avoid inferential p-values or confidence bounds based on pseudo-independent seed×summer×pixel observations.

**Stop rules:** Any mismatch in original checkpoints, original training period overlap, native month/P95, calendars, source IDs or missing 1960s/1970s coverage prevents scientific reporting for that GCM. CI launch/queued state must not be reported as successful.

## Reporting template — unfilled until each original CI succeeds

| GCM | Gate A/B/C/D | Persistence RMSE | FNO RMSE | Corrected RMSE | FNO Recall | Corrected Recall | FNO FPR | Corrected FPR | FNO CSI | Corrected CSI | FNO missed runs | Corrected missed runs |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| BCC | VERIFIED v5.83/v5.84/v5.85 | 4.3195 | 4.1623 | 4.1157 | 20.620% | 19.449% | 5.475% | 4.590% | 4.739% | 5.158% | 73.405% | 73.682% |
| AWI | NOT RUN | — | — | — | — | — | — | — | — | — | — | — |
| CAMS | NOT RUN | — | — | — | — | — | — | — | — | — | — | — | — |

BCC row is a **reference**, not newly generated v5.86 results. BCC coefficients by seed: −0.740219669, −0.053640038, +0.704303460 K.

## Interpretation constraints

Mean RMSE and event Recall are not interchangeable. Lower FPR / higher CSI can coexist with reduced Recall and a higher number of completely missed hot runs. Operating-point selection needs an explicit cost constraint; post hoc selecting the best metric on 1970s is forbidden. If the independent GCMs disagree, report heterogeneity rather than pooling it away. The prior 81/84 original cross-version equivalence audit remains unresolved and must not be represented as repaired by new source archives.

## Exact next implementation work

1. Audit original AWI/CAMS source data cards, checkpoint inventories and available CMIP6 Historical 1960–1979 archive endpoints.
2. Generalize v5.83 native calendar/export and v5.84 frozen lead-five inference into source-ID-configured **AWI** and **CAMS** workflows with separate manifests and distinct artifacts.
3. Reuse the **unchanged** v5.85 scalar and holdout metric formulas; wire real source-specific Action dependencies and inspect archived outputs before filling the table.
4. Only then update manuscript Table 12 and Discussion to reflect actual number of independently verified GCMs.

**Source precedent:** [v5.85 real BCC results](E1_V585_BCC_REAL_HISTORICAL_INDEPENDENT_SCALAR_BIAS_HOLDOUT_RESULTS_2026-12-05.md), [source export](../scripts/export_cmip6_v583_bcc_pre1980_contiguous_historical.py), [frozen inference](../scripts/run_cmip6_v584_bcc_real_historical_frozen_fno_lead5.py), [independent holdout scoring](../scripts/evaluate_cmip6_v585_bcc_holdout_bias_correction.py).

## v5.86 real CI correction (2026-12-05)

AWI actual original-source full daily Historical export [#47571036047](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47571036047) **SUCCEEDED**. CAMS first real export workflow [#47571050603](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47571050603) **FAILED during an incorrect `noleap` assertion after the actual v5.16 CAMS source reconstruction succeeded**. The v5.16 execution log directly established `native_calendar: gregorian` and a 23×23 grid. The CAMS source-contract, synthetic tests, and actual source workflow were corrected to a native Gregorian leap-year calendar; new runs require independent verification before claiming successful CAMS full export. Neither AWI nor CAMS five-day FNO calibration has been run at this point.


## Verified follow-on CI and active original-frozen tests (December 5, 2026)

- **AWI actual full Historical native export SUCCESS**, source [v5.86 workflow #47571036047](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47571036047).
- **CAMS actual full Historical native export SUCCESS**, source [v5.86 workflow #47588849744](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47588849744). The CAMS original source uses **r2i1p1f1, gn, gregorian**; earlier assumptions of r1/noleap were incorrect and the previous failed jobs must not be treated as valid source outputs.
- **AWI original 18-checkpoint verified FNO4× 5-day real Historical predictions SUCCESS**, [v5.87 workflow #47588749423](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47588749423). Not a fitted correction or validated performance claim.
- **AWI independent 1960s scalar-bias fitting / untouched 1970s heat-event evaluation submitted:** [v5.88 workflow #47592137521](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47592137521), pending verification at protocol update.
- **CAMS original frozen FNO4× real Historical five-day forecast submitted:** [v5.89 workflow #47592209944](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47592209944), pending verification at protocol update.
- Keep the old exact original cross-version 84-row replay **FAILED at 81/84**. No future SSP test claims from these backward-in-Historical validations.


## v5.91–v5.92 post-forecast phase (2026-12-05)

- All three independently run original 1970s Historical evaluation workflows succeeded: AWI [#47594666188](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47594666188), BCC [#47555746233](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555746233), CAMS [#47594707235](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47594707235).
- Unified original 3-GCM nine-method source-provenance synthesis **SUCCEEDED** in [v5.91 run #47596210982](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47596210982). This is *descriptive*, not a population-level statistical test.
- v5.92 adds **original tensor-based replication of each archived 1970s metric** and conditional **paired 10-year, within-GCM bootstrap** of RMSE and duration-qualified-event Recall/FPR/CSI, using 2,000 fixed-RNG resamples. New job [#47598406483](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47598406483) was queued at submission; its validity depends on source replay and CI success.
- Bootstrap resamples **whole summers** instead of daily pixels or correlated 5-day target windows. It holds all original seed models and the 1960s fitted scalar corrections fixed. Any percentile intervals are **exploratory for the selected three native GCM members**, not evidence of a randomly sampled GCM population or independent future-SSP skill.
- Original cross-version exact 84-row replay remains **81/84**. Neither a complete exact replay nor causal attribution is established.
