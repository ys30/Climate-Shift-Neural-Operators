# E1 v5.68 — Offset-dependent benefits and false-alarm costs of 4× extreme-tail weighting

**Status:** additional descriptive analysis of the [successful 372-row direct-native exploratory GitHub Actions run #46774366850](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850); manuscript Discussion / Supplementary Results candidate. **Not historical threshold calibration, not an 84/84 original-source replay PASS.**

## Question

Does the detection benefit of 4× Historical-only extreme-tail training weighting compared with 1× remain constant when we perturb the *forecast TAS* by a prespecified fixed offset? The offset is a numerical forecast perturbation, not actual warming and not an empirically optimized decision threshold.

## Exact descriptive contrasts by source GCM

Each pair below is `mean(FNO 4×) − mean(FNO 1×)`, in **percentage points**. The separate FNO-arm rates were averaged over the three frozen training seeds × the four *correlated* 2040/2050 × SSP245/SSP585 conditions **within each GCM**. Exactly three independent GCM members are represented; correlated scenarios, seed evaluations and event pixels are **not** independent GCM replicates.

| GCM | Forecast TAS offset | Event-day Recall gain (pp) | FPR increase (pp) |
|---|---:|---:|---:|
| AWI | −1.0 K | +3.080 | +0.111 |
| AWI | −0.5 K | +3.589 | +0.154 |
| AWI | 0 K | +3.693 | +0.276 |
| AWI | +0.5 K | +2.498 | +0.356 |
| AWI | +1.0 K | +1.173 | +0.455 |
| BCC | −1.0 K | +7.154 | +0.252 |
| BCC | −0.5 K | +8.402 | +0.548 |
| BCC | 0 K | +7.617 | +1.368 |
| BCC | +0.5 K | +4.986 | +2.208 |
| BCC | +1.0 K | +2.897 | +2.271 |
| CAMS | −1.0 K | +9.741 | +0.243 |
| CAMS | −0.5 K | +13.324 | +0.582 |
| CAMS | 0 K | +15.185 | +1.366 |
| CAMS | +0.5 K | +12.841 | +2.650 |
| CAMS | +1.0 K | +7.997 | +3.768 |

**Reading the table:** across all three GCMs the 4× vs 1× Recall improvement at a +1 K *forecast offset* is smaller than at 0 K, even while the extra 4× false-positive-rate cost is larger. For AWI, Recall gain shrinks from +3.693 to +1.173 pp and FPR cost increases from +0.276 to +0.455 pp. For BCC, +7.617 to +2.897 pp Recall and +1.368 to +2.271 pp FPR. For CAMS, +15.185 to +7.997 pp Recall and +1.366 to +3.768 pp FPR.

This describes **interaction between model training weighting and forecast operating point**, not a causal climate-warming interaction. Near-ceiling event detection at larger positive offsets can limit further Recall improvement, while area-weighted false alarms can continue to accumulate. No statistical intervals or p-values are computed from pseudo-independent GCM/year/SSP/seed/pixel units.

## Proposed manuscript paragraph

> The detection benefit of extreme-tail training weights was sensitive to the fixed forecast-temperature operating point. At zero offset, 4× relative to 1× weighting increased three-day qualified event-day Recall by 3.69, 7.62 and 15.19 percentage points for AWI, BCC and CAMS, accompanied by additional false-positive-rate costs of 0.28, 1.37 and 1.37 points. At a prespecified +1 K additive forecast perturbation, the corresponding Recall gains narrowed to 1.17, 2.90 and 8.00 points, while the additional FPR costs increased to 0.46, 2.27 and 3.77 points. This pattern indicates that model-weight comparisons should be interpreted at their specified operating points, rather than as universal event-detection advantages. All values are descriptive within-GCM means; the offset sweep was not used to select alarm thresholds or estimate a physical 1-K warming response.

## Reproducibility and limitation

- Source of truth: completed [Actions run #46774366850](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850), [artifact #15555207262](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850/artifacts/15555207262), `v568_three_GCM_direct_native_descriptive_means.csv`.
- Compute, for each GCM/offset: `100 × [mean_recall(weight=4) − mean_recall(weight=1)]` and `100 × [mean_FPR(weight=4) − mean_FPR(weight=1)]`; round to 3 decimals only for presentation.
- This is the **direct-native v5.68 exploratory** stream. Its cross-version source equivalence remains **81/84**, with three AWI near-P95 boundary discrepancies. Do not state 84/84 has passed.
- FPR is area-weighted FP/(FP+TN), not one minus Precision. These are simulated native daily-mean TAS ≥3-day qualifying event masks, not real-world `tasmax` impacts, operational alerts, or independent Historical threshold calibration.
