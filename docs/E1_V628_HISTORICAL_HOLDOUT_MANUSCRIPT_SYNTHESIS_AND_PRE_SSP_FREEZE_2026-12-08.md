# E1 v6.28 — Manuscript-ready Historical holdout evidence and prospective SSP freeze gate

**Status:** Source-derived synthesis only; no new model run, no new temperature download, no SSP outcome, and no claim of publication. Prepared 2026-12-08 from the successful original v6.26 and v6.27 GitHub Actions artifacts.

## Verified evidence chain

- Original reserved 1970s assessment: [v6.26 successful run #48112916699](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699), artifact 16191159911.
- Source-only paired-calendar-year uncertainty: [v6.27 successful run #48113724766](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766), artifact 16192475850.
- Frozen decision source: [v6.25 successful run #48112541235](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112541235), 1960s-only selected offset 0 K in both GCMs.
- Source verification, exact counts, statistical rules and limitations: [v6.27 source report](E1_V627_FROZEN_1970S_EVENT_TRADEOFF_PAIRED_YEAR_RESULTS_2026-12-08.md).
- Model weights trained on 1980–2004 JJA; the training-derived monthly coarse-grid P95 and original frozen checkpoints were not changed. Native TAS inputs were verified before averaging to the fixed 8×8 grid. Each summer includes 87 overlapping five-day forecasts. Year, not individual launch or grid cell, is the unit resampled in the uncertainty analysis.

## Manuscript Results — draft paragraph

In a retrospective source-verified Historical assessment, we evaluated the original frozen FNO against a same-origin persistence reference on 1970–1979 summers in CESM2 and CNRM-CM6-1. The FNO forecast offset was selected exclusively using 1960–1969 Historical source data under a prespecified within-stage false-positive-rate (FPR) budget equal to the contemporaneous persistence FPR; the resulting selected offset was 0 K for both GCMs and was not revisited on the assessment decade. With a training-derived monthly local P95 threshold and a three-consecutive-day hot-event criterion on the fixed 8×8 coarse grid, FNO Recall was 26.62% versus 38.14% for persistence in CESM2 (difference −11.53 percentage points, 95% paired-year bootstrap interval [−13.93, −7.84]) and 29.12% versus 42.83% in CNRM-CM6-1 (difference −13.71 points, [−15.60, −11.18]). FNO Recall was lower in all ten assessed calendar years in each model. The FPR difference was also negative: −0.42 points [−0.72, −0.14] in CESM2 and −0.90 points [−1.05, −0.76] in CNRM-CM6-1, demonstrating fewer false alarms alongside substantially fewer detected hot-event days. The Precision effect differed by GCM, −1.93 points [−2.73, −1.06] for CESM2 and +0.96 points [+0.0035, +2.03] for CNRM-CM6-1. These are retrospective within-GCM year-paired summaries, not independent GCM-population confidence intervals or evidence of prospective SSP climate-shift skill.

## Table: model minus persistence, percentage points

| Historical assessment GCM | Recall Δ (95% year-paired interval) | Precision Δ (95% interval) | FPR Δ (95% interval) | Recall FNO < Persistence per year |
|---|---:|---:|---:|---:|
| CESM2 | −11.5262 [−13.9307, −7.8388] | −1.9303 [−2.7258, −1.0575] | −0.4178 [−0.7166, −0.1423] | 10/10 |
| CNRM-CM6-1 | −13.7061 [−15.5961, −11.1831] | +0.9565 [+0.0035, +2.0262] | −0.9019 [−1.0513, −0.7560] | 10/10 |

**Uncertainty scope:** 10,000 same-year paired resamples per GCM; years may be serially dependent. Do not report cross-GCM pooled p-values or infer two GCMs represent the climate-model population. The apparently positive lower Precision bound for CNRM is particularly close to zero, and exploratory/multiple-comparison caveats apply.

## Discussion — draft paragraph

The Historical holdout demonstrates that a frozen FNO's forecast-level skill and operationally relevant multi-day hot-event detection need not rank models identically. When the offset selection is constrained not to exceed the calibration-period persistence FPR, a constant forecast bias adjustment does not recover persistence-relative hot-event Recall on the reserved decade. This is an operating-point tradeoff, not proof that neural-operator architecture intrinsically suppresses extremes: coarse spatial averaging, model training budget, threshold construction, five-day recursive error propagation, domain differences and event dependence could contribute. Both decades predate the 1980–2014 FNO fitting/checkpoint-selection chronology, and the 1970s native TAS was already used for quality control; therefore the exercise is a retrospective internal Historical transfer diagnostic, not a wholly untouched or prospective temporal holdout. Historical evidence must not be presented as an independent future-SSP result.

## Pre-SSP prospective analysis freeze checklist (not yet executed)

1. **New target:** Specify the new GCMs (CESM2 and CNRM-CM6-1) and still-unopened 2060s SSP245/SSP585 TAS years, native calendars, ensemble member, regional bounds, grid mapping and source version before accessing target outcomes.
2. **Model and baselines:** Preserve v6.13 FNO checkpoints and original frozen 1980–2004 training-derived monthly P95 for the primary no-adaptation comparison. Keep same-input, same-lead persistence. Clearly separate any later non-FNO comparison.
3. **Two declared operating policies:** Report primary unshifted 0 K FNO versus persistence; optionally report *only* the same pre-1970s source-selected 0 K policy (identical here), never an SSP-tuned offset. A richer recalibration policy must be separately specified and fitted entirely on Historical calibration information before SSP opening.
4. **Metrics:** Predeclare pooled and per-year RMSE, Recall, Precision, FPR, CSI, complete event-run miss proportion, source-relative base rate, and lead-specific stratification. Keep grid-level and run-level denominators explicit, and define how zero-event years are treated.
5. **Uncertainty:** Preserve calendar-year pairing within GCM; assess sensitivity to serial dependence via a moving-block bootstrap or explicitly qualify if too few target years. Do not treat cells, overlapping windows, scenario combinations or multiple seeds as independent GCMs.
6. **Shift claim:** Test and report whether the change in FNO-minus-persistence Recall from Historical to future is distinguishable from zero, not only whether future Recall gaps are present. Treat SSPs and years within a GCM as repeated conditions.
7. **Integrity gate:** Hash and publish the frozen protocol, code SHA, training checkpoints, thresholds, source catalog identifiers and chosen offsets **before** reading new SSP TAS. Record failed reads or inaccessible scenarios rather than substituting an already-seen SSP evaluation.

## Publication status and caveats

The manuscript remains an internal working draft. The older 84-row source-equivalence comparison still stands at **81/84**, not 84/84; its AWI float32 P95 boundary issue is separate from these v6.26–v6.27 source-verified CESM2/CNRM analyses. No new 2060s future climate results, independent observational validation, or causal mechanism identification have been generated by this v6.28 document.
