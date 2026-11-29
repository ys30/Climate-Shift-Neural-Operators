# E1 v5.66 — Source-verified 4× hot-tail sensitivity versus false-positive rate tradeoff

## Empirical provenance

All three independent original Historical-only frozen source members were verified without new model fitting or forward passes. [E1 v5.65 successful original TP/FP/FN/TN and true FPR audit #46237399588](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588); [download 84 original weighted confusion seed records, 12 repeated case contrasts and three GCM summary](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588/artifacts/15299838602).

Original independent source runs:
- AWI: original 2/3/5-day event area archive v5.34 #46109631398; matching/per-seed 3-day Recall and Precision v5.46 #46176510328; Historical-only grid latitude and native geometry v5.45 source #45857281051.
- BCC: original v5.35 #46117110466; matching v5.47 #46179190363; Historical grid v5.51 source #45868844059.
- CAMS: original v5.36 #46117486346; matching v5.48 #46208969647; Historical grid v5.16 source #45900398047.

Each source archive's original Historical-only 18 checkpoint SHA inventory is cross-checked against its companion. All 84 original Persistence/FNO1×/FNO4× model/seed combinations are reconstructed for 2040/2050×SSP245/SSP585, and every original source archive's FNO **three-seed mean predicted qualifying event-day area** is independently reproduced. Each source grid's native latitude and longitude dimensions are reloaded from the original Historical-only NPZ before computing the denominator. This is not an inference from source Precision alone.

## Exact target and denominators

The reference consists of the original source-run-qualified ≥3 consecutive-day **daily-mean TAS** historical-monthly-local-P95 event-day mask in each native climate-model grid cell, evaluated over the original 91-day summer target period. Weights are cos(latitude), not unit-weighted pixel counts. The same grid and native summer day targets are used for each original forecast in that model/scenario.

Let `P` denote observed area-weighted qualifying reference-event days, `T = 91 × original number of native longitude cells × sum cos(original native latitude)`, and `N = T−P` denote non-event reference-day area weight. For each frozen arm+seed:

- `TP = P × archived event-day Recall`.
- `predicted positive area = TP / archived event-day Precision` (source positivity gates reject undefined scores).
- `FP = predicted positive area − TP`; `FN = P − TP`; `TN = N − FP`.
- `TPR = TP/P`; **`FPR = FP/(FP+TN) = FP/N`**.
- `False discovery rate = 1−Precision = FP/(TP+FP)` is a different statistic. An apparent Precision change must not be substituted for FPR.
- The independently archived 3-day source predicted area weight must equal the mean reconstructed predicted positive area across the original three FNO seeds for 1× and 4×; the Persistence baseline must match directly.

Thus the actual original source **weighted TN and N** are identified, without rerunning any climate FNO forecasts.

## Verified 4× versus 1× original event-day results

Signed contrasts are **FNO4×−FNO1×**, percentage points, descriptive within-GCM mean across four correlated year×SSP conditions. Each GCM is an independent source model member; cases and seeds are not independent climate models.

| GCM | Three-day event-day Recall Δ | Three-day event-day Precision Δ | True false-positive rate Δ | Forecast qualified event-day prevalence Δ |
|---|---:|---:|---:|---:|
| AWI | +3.695 | −0.002 | **+0.275** | +0.979 |
| BCC | +7.617 | −3.373 | **+1.368** | +2.642 |
| CAMS | +15.185 | −7.255 | **+1.366** | +2.902 |

**Direction counts across 12 correlated GCM×year×SSP cases:** Recall positive 12/12; **FPR positive 12/12**; qualified predicted event-day prevalence positive 12/12; Precision negative 11/12 and positive 1/12. The FPR values are **absolute percentage-point** changes and not relative percentage increases. AWI mean Precision loss is near zero, but FPR nevertheless rises, illustrating that Precision and FPR have different event-day denominators.

## Recommended Results paragraph (manuscript)

> Finally, we tested whether greater Historical hot-tail loss weighting increased false-positive detection alongside improved sustained-hot-event sensitivity. For each of three independent CMIP6 members, we reconstructed the original frozen model's area-weighted three-day qualifying event-day confusion matrix using archived per-seed Recall and Precision, independently archived observed and predicted event-day area weights, and the original native-grid Historical latitude geometry. Each reconstruction reproduced the independent original predicted-event-day totals. Relative to the 1× setting, 4× weighting increased event-day Recall and the false-positive rate in **all 12 correlated GCM–year–scenario evaluations**. The descriptive mean Recall increases were 3.70, 7.62 and 15.19 percentage points in AWI, BCC and CAMS, respectively, accompanied by **false-positive rate increases of 0.275, 1.368 and 1.366 percentage points**. Event-day Precision decreased in 11 of the 12 repeated conditions (four-case means −0.002, −3.37 and −7.26 percentage points, respectively), while the fraction of all forecast days identified as qualifying hot-event days increased in every condition. Together with the previously verified gains in within-reference-hot-episode coverage and reductions in internal forecast-cold interruptions, these results show a detection–false-alarm tradeoff rather than uniformly improved hot-event forecasting. The 12 source-verified comparisons comprise four correlated year–SSP conditions for each of only three independently simulated GCM members; no independent-trial statistical inference is implied.

## Discussion: scope, significance and mechanisms

This source audit establishes a descriptive FPR increase under the original frozen simulated climate model event-day definitions, **not** higher observed false-alarm probabilities in operational weather forecasts or a causal mechanism intrinsic to all Fourier neural operators. The event definition is single native-pixel daily-mean TAS, local Historical-only monthly P95 and at least three consecutive days; qualifying event-day FPR differs from an FPR defined on **all individual days** of raw daily >P95 exceedances, tasmax heatwave alerts, spatially tracked regional hot spells or health-impact thresholds.

The reconstructed counts are **latitude-weighted areas (not integer independent Bernoulli trials)**; do not compute population-level p-values or binomial intervals as though the 91×pixels or 84 original arm/seed records are independent model replications. FPR rising in 12 repeated conditions is a consistency observation over *n=3 independent GCMs*, not 12 independent models.

These results sharpen the manuscript's distinct findings:
1. Compared with Persistence, frozen standard FNO1× has lower sustained-hot-event Recall, greater within-true-event cold interruptions and lower hot-day coverage under the evaluated shifted climate simulations.
2. Historical hot-tail weighting to 4× increases event-day Recall and reference-hot-day coverage and lowers some internal forecast-cold gaps, but strict forecast episode splitting does not consistently improve (6/12 directions).
3. Higher weighting **also increases event-day FPR in 12/12 correlated conditions**. The data support a sensitivity/false-alarm tradeoff, not a universal hot-event forecast improvement.
4. Candidate-edge fragmentation under ±1-day matching is an event-graph statistic and remains separate from physical run fragmentation, event-day Recall and the FPR defined above.

## Forward research direction

Before journal submission, perform a physically motivated *threshold or calibration sensitivity* at unchanged original forecast trajectories to assess whether the detected FPR cost can be moderated at fixed or comparable event-day Recall. Such calibration must be fitted **only on Historical/held-out calibration data**, not optimized on the future SSP evaluation cells. It is a distinct experiment; this document does not present calibration results.
