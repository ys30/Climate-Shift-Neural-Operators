# E1 v5.64 — Verified hot-tail weighting detection–precision tradeoff and paper-ready Results

## Immutable evidence and provenance

**All empirical source-gated runs successful**:
- E1 v5.56 physical hot-run interruption audit, [run #46231434416](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46231434416).
- E1 v5.59 four verified figures, [run #46232836068](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46232836068).
- E1 v5.61 original frozen FNO4×-versus-1× within-event continuity audit, [run #46235042363](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46235042363).
- E1 v5.63 original event-day Recall/Precision source-matched audit, **[run #46236376206](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46236376206)**, [download exact 12 correlated paired cases and three GCM tables](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46236376206/artifacts/15300031691).

The three independently simulated CMIP6 members are AWI, BCC and CAMS; 2040/2050×SSP245/SSP585, original 91-day summer target daily-mean native-cell TAS forecasts, local Historical monthly P95 events qualified by >=3 days. All original 54 Historical-only frozen checkpoints and 84 matched Persistence/FNO1×/FNO4× seed/arm source records preserve their original SHA and validation provenance. No new SSP training or inference from future scenarios.

## Exact direction and GCM effect sizes

Each numeric entry is FNO4× minus FNO1×, expressed in **percentage points**. The tabulated values are descriptive means across *four correlated* year–SSP evaluations **within each original GCM**, not uncertainty estimates.

| GCM | Original 3-day event-day Recall Δ | Original 3-day event-day Precision Δ | Within-reference-episode hot-day coverage Δ | Within-event cold-gap rate Δ | Strict qualifying hot-run split Δ |
|---|---:|---:|---:|---:|---:|
| AWI | +3.695 | −0.002 | +2.945 | −1.239 | −0.333 |
| BCC | +7.617 | −3.373 | +6.068 | −1.316 | +0.061 |
| CAMS | +15.185 | −7.255 | +12.178 | −1.757 | +0.299 |

All 12 correlated GCM×year×SSP conditions: original 3-day event-day Recall 12 positive/0 negative; event-day Precision 1 positive/11 negative; physical within-reference hot-day coverage 12 positive/0 negative; physical internal forecast-cold gap rate 0 positive/12 negative; strict qualifying run splits 6 positive/6 negative.

**Important:** Original 3-day event-day Recall/Precision use source event qualification masks and are not identical to raw daily hot-day coverage within true episodes. Precision measures correctness **conditional on predicted qualifying event-days**; its decline alone does not directly quantify false alarms among *all* forecast days. The exact false alarm numerator and denominator must be extracted from original event masks before making a quantitative false-alarm-rate claim.

## Manuscript Results — explicitly communicate gain and tradeoff

> To assess potential tradeoffs of increasing the Historical hot-tail loss weight, we paired the original frozen FNO4× and FNO1× model predictions and evaluated three-day qualifying event-day Recall and Precision alongside physical continuity metrics, using the same 12 correlated model–year–SSP conditions across three independent CMIP6 model members. Fourfold hot-tail weighting improved the original three-day event-day Recall in all 12 conditions, with within-model four-condition mean differences of 3.70, 7.62 and 15.19 percentage points for AWI, BCC and CAMS, respectively. These gains coincided with higher reference hot-episode day coverage (2.95, 6.07 and 12.18 percentage points) and lower rates of internal forecast-cold interruptions (−1.24, −1.32 and −1.76 percentage points) in all 12 conditions. However, event-day Precision decreased in 11 of 12 conditions, with descriptive model-level differences of approximately −0.002, −3.37 and −7.26 percentage points, respectively. Strict splitting into multiple independently qualifying forecast-hot runs was not uniformly reduced (six lower and six higher comparisons). Thus, the higher tail-weight setting yielded consistent improvements in selected detection and within-episode continuity endpoints but produced a model-dependent Precision cost and no consistent reduction of every event-segmentation measure.

## Discussion and limitations

The near-zero negative AWI Precision mean (−0.002 percentage points) should not be interpreted as a practically important loss without further case/seed resolution; by contrast, the BCC/CAMS declines are larger in this descriptive sample. Neither this contrast nor its cross-GCM heterogeneity establishes an architecture-intrinsic causal mechanism, observational weather prediction skill, or general model-population effect. The findings are **exploratory**, depend on historical local percentile and daily-mean TAS native-grid-cell event definitions, and do not constitute station-observed tasmax or regionally tracked spatial heatwave objects.

There are **only three independently simulated GCMs**. Repeated SSPs, years, model training seeds, pixels and days cannot be used as independent replicates for confidence intervals, binomial significance tests or p-values. The 12/12 and 11/12 direction counts are descriptive, not inferential.

## Next source-verifiable research step

Extract original day-mask confusion counts (TP, FP, FN, TN) and predicted event-day prevalence for each frozen 1× and 4× arm and each native GCM/year/SSP. Compute both original event-day Precision tradeoff and explicit **false-positive rate among non-event reference days**, alongside positive-class Recall, so that improved hot-day capture is not conflated with overforecasting. Keep the source 91-day fixed target windows, threshold, ≥3-day run qualification, original noleap calendar alignment (BCC), checkpoint SHA and 84 frozen source arms. Do not infer false-alarm rates from Precision alone.
