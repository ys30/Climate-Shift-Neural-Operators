# v5.85 — Real BCC Historical separated-fit/holdout scalar correction: lower RMSE does not imply better sustained heat-event recall

**Fully executed experimental status:** Original [v5.83 real BCC 7,300-day source export CI #47555089655](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555089655) **SUCCEEDED**; original [v5.84 frozen FNO4× true five-day 20-year Historical prediction CI #47555274435](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555274435) **SUCCEEDED**; original [v5.85 1960s bias fit → untouched 1970s validation CI #47555746233](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555746233) **SUCCEEDED**. Artifacts v5.83 **15946334877**, v5.84 **15948210078**, v5.85 **15947113412**. The archived source outputs were downloaded and inspected. An initial v5.85 test run failed due to heavy model-package import when only the postprocessing code was being tested; commit `24b22cce` made the event-run calculation self-contained without changing the physical/statistical metric.

## Design and source integrity

This is a **single-GCM**, real BCC-CSM2-MR (`r1i1p1f1`, `gn`) Historical daily-mean simulated 2 m TAS study, not temperature-station observations.

- The original BCC model was frozen after source-verified sparse Historical model training over **1980–2004** and checkpoint selection using **2005–2014**. Exactly the original weight-3 FNO checkpoint and seeds **11, 22, 33** were retained; the full original 18-checkpoint inventory was audited prior to new source forecasts. Training mean, standard deviation and original local monthly Historical P95 were not refitted.
- Data are **actual full Historical native noleap daily temperatures**, 1960–1969 for the fit-only block and 1970–1979 for holdout, **3,650 native days per decade**, disjoint from original train/selection years and from one another.
- Original frozen true lead-five recursive FNO outputs were generated with *no teacher forcing*, for **87 common June 6–August 31 targets in each of ten summers** per decade. The matched Persistence uses target-minus-five-day TAS.
- For each frozen FNO seed, fit **one scalar additive Kelvin bias** *only* on the 1960s source-prediction errors: the cos(latitude)-weighted mean of `reference TAS − original frozen FNO forecast TAS`, over all 10×87×23×23 fit-block temperature cells/dates. The three coefficients were independently estimated with no arbitrary SSP adjustment: seed11 **−0.740219669 K**, seed22 **−0.053640038 K**, seed33 **+0.704303460 K**.
- The correction is applied **once** to the original frozen five-step prediction in the 1970s holdout. The 1970s truth and future SSP outcomes were never used to fit the correction. No model weights, thresholds or hyperparameters changed.
- Three-day-qualified local-P95 event days are computed **separately per summer/year** to avoid artificial continuity between August and the following June. Native cos(latitude)-area TP/FP/FN/TN are pooled across ten years; CSI is `TP/(TP+FP+FN)`. Entire true-event-run omission also uses native cos(latitude)-weighted runs within each year's 87-day window.

**Scope limitation:** The fit period and validation period *both precede* the original 1980–2014 model training/selection epoch, hence this is **backwards-in-time source transfer** and within-Historical holdout assessment, not prospectively ordered model training/validation or future climate generalization.

## Actual independent holdout results

**Table 1.** Real 1970–1979 BCC Historical original-frozen five-day holdout, three frozen FNO seeds scored separately then arithmetically averaged; Persistence is a single deterministic baseline. Rates in percent. All results below are from the successfully archived original CI CSV, not hand-entered test targets.

| Model | RMSE (K) | Event-day Recall (%) | Event-day FPR (%) | CSI (%) | True event runs entirely omitted (%) |
|---|---:|---:|---:|---:|---:|
| 5-day Persistence | 4.3195 | 21.773 | **1.311** | **12.180** | **62.864** |
| Original frozen FNO 4× | 4.1623 | 20.620 | 5.475 | 4.739 | 73.405 |
| Fit-only scalar corrected FNO 4× | **4.1157** | 19.449 | 4.590 | 5.158 | 73.682 |

Corrected minus original frozen FNO: RMSE **−0.0466 K**, Recall **−1.17 percentage points**, FPR **−0.885 pp**, CSI **+0.419 pp**, and complete event omission **+0.277 pp**. A lower FPR and slightly higher CSI should be reported alongside the worse Recall and entire-event omission; these results do not justify a global claim that correction is helpful or harmful across all operational costs.

**Table 2.** Original source-specific seed heterogeneity. Reporting seeds avoids overstating performance based only on means.

| Seed | Fitted 1960s constant bias (K) | Untouched 1970s RMSE (K) | Corrected 1970s RMSE (K) | Original event Recall (%) | Corrected event Recall (%) |
|---|---:|---:|---:|---:|---:|
| 11 | −0.7402 | 4.2572 | 4.2367 | 32.45 | 22.17 |
| 22 | −0.0536 | 3.9807 | 3.9825 | 21.18 | 20.85 |
| 33 | +0.7043 | 4.2490 | 4.1279 | 8.23 | 15.32 |

The fitted bias changes sign across frozen seeds; seed11's negative correction significantly reduces its event Recall, whereas seed33's positive correction increases its Recall. The source-averaged small RMSE gain and net Recall loss therefore mask **substantial seed-level heterogeneity**. The study has only one independent GCM and ten correlated summers, so it does not support a GCM-population inference or an independent-three-GCM confidence interval.

## What these results add to the manuscript

This is stronger than the earlier fixed +0.5 K and 1.1× postprocessing sensitivity because the adjustment is **estimated from a distinct, real 1960s Historical development window** and assessed on an **unused 1970s Historical evaluation window**, rather than evaluated on the same previously explored future SSP outcomes. It nevertheless tests one particular simple RMSE-optimal global bias correction, not an event-aware calibration, calibrated spread, a causal damping mechanism or future-SSP model generalization.

The original FNO still outperforms Persistence on **temperature RMSE** but has worse **qualified persistent-event Recall, CSI and fully missed event burden** in the actual 1970s Historical source. This corroborates the direction of the earlier RMSE–event discordance using a distinct Historical decade, though **not** an independent GCM or prospective time-forward test. The fit-only scalar correction further lowers RMSE while worsening event Recall and completely omitted event fractions; it reduces FPR and slightly improves CSI. Overall the metrics are competing, and an operational method needs a predeclared cost/utility or constrained optimization design to choose between them.

## Reproducibility and verification

- [Source-native 1960–1979 full daily TAS extraction](../scripts/export_cmip6_v583_bcc_pre1980_contiguous_historical.py).
- [Original Historical frozen FNO 5-day forecast arrays](../scripts/run_cmip6_v584_bcc_real_historical_frozen_fno_lead5.py).
- [Source-separated scalar bias and untouched event holdout](../scripts/evaluate_cmip6_v585_bcc_holdout_bias_correction.py).
- [v5.85 true heldout source CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555746233).
- Original exact Historical cross-version source equivalence remains **81/84 FAILED** in the separate older experiment; the new full Historical data and freeze gates do not retroactively repair that audit.

## Next research experiment

Repeat the real source-native 1960s/1970s separation for AWI and CAMS (respecting their distinct calendars/grids, Historical P95 and checkpoint SHAs), then compare model-level calibration transport **without using one GCM's 1970s heldout labels to tune methods for that same GCM**. Separately, reserve entirely new untouched GCM/region/SSP test conditions to assess extrapolation to future climate shifts. For sustained event forecasting, predeclare joint evaluation of RMSE, Recall, FPR, CSI, event omission and the false-alarm cost rather than selecting the correction solely by the temperature squared-error objective.
