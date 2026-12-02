# E1 v5.68 — CI-reproduced direct-native 372-row fixed-offset sensitivity

**Status:** independently executed in GitHub Actions; **EXPLORATORY DIRECT-NATIVE, NOT ORIGINAL v5.65 EQUIVALENT**. Source-vs-original strict zero-offset gate remains **81/84**, not PASS. There is no independently calibrated Historical threshold.

## Immutable source and execution provenance

- Successful [direct-native 372-row GitHub Actions run #46774366850](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850), artifact **15555207262**, containing:
  - `v568_372_direct_native_exploratory_NOT_84ROW_EQUIVALENT.csv`: exactly **372** records.
  - `v568_three_GCM_direct_native_descriptive_means.csv`: **30** GCM×FNO-weight×offset mean rows.
  - `original_equivalence_diagnostics/v568_full_84row_direct_vs_reconstructed_differences.csv`: exactly **84** comparison rows.
  - The reproducibility manifest and discrepancy summary.
- Pinned original source exports: AWI **46744129282**, BCC **46737630758**, CAMS **46744129159**; each generated source-native TAS forecast tensors and archive SHA manifests using original Historical-frozen checkpoints.
- Reconstructed source comparator v5.65: successful run **46237399588**.
- The [reproducible execution workflow](../.github/workflows/e1-cmip6-v568-direct-native-exploratory.yml) calls [fixed-grid analysis code](../scripts/run_cmip6_v568_direct_native_exploratory.py), not a scenario-fitted model.

## Results

The metric is cosine(latitude)-area-weighted qualified **three-consecutive-day event-day Recall** and **FP/(FP+TN) FPR** on each original **91-target-day** native summer window. Historical-training month-local TAS P95 is fixed. An exploratory offset Δ is added to the **forecast TAS**, not to observed truth or the Historical reference threshold. No future label is used to choose any offset.

Each summary mean pools **three frozen FNO seeds × four correlated year–SSP conditions** per GCM (12 records, **not 12 independent climate models**). Exactly **three independent GCM members** are represented. Rates are means of individual source/seed rates, rather than micro-aggregated TP/FP ratios.

### Fixed-grid descriptive mean rates

Percentages below are directly transcribed from the completed GitHub Actions artifact, rounded only for display.

| GCM | Arm | Δ=−1 K Recall | Δ=−1 K FPR | Δ=0 K Recall | Δ=0 K FPR | Δ=+1 K Recall | Δ=+1 K FPR |
|---|---|---:|---:|---:|---:|---:|---:|
| AWI | FNO 1× | 38.384% | 0.899% | 72.610% | 5.263% | 93.379% | 20.422% |
| AWI | FNO 4× | 41.463% | 1.010% | 76.303% | 5.538% | 94.552% | 20.877% |
| BCC | FNO 1× | 23.986% | 0.370% | 62.181% | 3.082% | 87.741% | 15.826% |
| BCC | FNO 4× | 31.140% | 0.622% | 69.798% | 4.450% | 90.638% | 18.096% |
| CAMS | FNO 1× | 15.024% | 0.143% | 45.055% | 1.374% | 79.993% | 9.339% |
| CAMS | FNO 4× | 24.765% | 0.386% | 60.240% | 2.740% | 87.990% | 13.107% |

Intermediate offsets Δ=−0.5 and +0.5 K are retained in the source CSV. Across all evaluated source/seed combinations, increasing forecast TAS offsets monotonically increases the predicted event-day mask and the resulting Recall/FPR (validated as a necessary mathematical invariant); this is not an optimization result.

### FNO 4× minus 1× trade-off at Δ=0 K

| GCM | Recall gain (percentage points) | FPR increase (percentage points) |
|---|---:|---:|
| AWI | +3.693 | +0.276 |
| BCC | +7.617 | +1.368 |
| CAMS | +15.185 | +1.366 |

Thus the direction of the original v5.65 finding remains supported in direct-native forecasts: greater extreme-tail weighting improves event detection, with additional false positives. The offset grid also illustrates that **absolute predicted temperature bias / offset changes can move an operating point much more than increasing extreme-tail training weight**, and can produce rapidly rising false alarms. These are descriptive model-to-model results, not an operationally optimized alarm system or real-world heat exposure predictions.

## Mandatory source discrepancy statement

Against the original v5.65 reconstructed seed confusion counts, **81 of the 84 direct-native zero-offset comparison rows meet the original strict limits**; the three failures are all AWI frozen FNO seeds:

1. 2040 SSP245, 4× seed 11: direct-minus-reconstructed TP **−1.67363033**, FP **−0.83681516** area units.
2. 2040 SSP585, 1× seed 33: TP **0**, FP **−0.89376900**.
3. 2050 SSP245, 1× seed 33: TP **0**, FP **−3.34726066**.

The observational/reference positive-event areas agree to roundoff. Read-only [one-float32-ULP P95 threshold counterfactual forensics](E1_V568_AWI_ONE_ULP_P95_BOUNDARY_FORENSICS_2026-12-01.md) precisely reproduce the differences, but do not demonstrate that the original v5.46 source prediction had different numeric values; original source tensors were not archived at that stage. **Do not re-label this as 84/84 verified or modify the strict comparator tolerance.**

## Draft manuscript Results paragraph

> Across three independent CMIP6 GCM members, we evaluated a prespecified five-point forecast-temperature perturbation grid (−1 to +1 K) on the original native 91-day summer TAS forecast windows. For the 4× high-tail-weighted frozen FNO at zero perturbation, mean three-day qualified event-day Recall/FPR were 76.30%/5.54% (AWI), 69.80%/4.45% (BCC), and 60.24%/2.74% (CAMS). At +1 K, the corresponding rates rose to 94.55%/20.88%, 90.64%/18.10%, and 87.99%/13.11%, respectively; at −1 K, they fell to 41.46%/1.01%, 31.14%/0.62%, and 24.77%/0.39%. Increased high-tail weighting (4× versus 1×) at zero perturbation improved Recall by 3.69, 7.62, and 15.19 percentage points, at additional false-positive-rate costs of 0.28, 1.37, and 1.37 points, respectively. These are descriptive means over four correlated year–SSP conditions and three seeds within each GCM, without statistical inference from pseudo-independent pixels or scenarios. The direct-native exploratory results were reproduced in GitHub Actions but remain methodologically separate from the strict v5.65 reconstructed-source-equivalence check (81/84 matching rows).

## Interpretation limits and future work

- **No leakage-free Historical calibration** has been performed. Do not select the offset yielding the best Recall/FPR on future SSP labels and call it calibrated or deployed.
- Only three independent GCM members; the within-GCM year/SSP and seed observations are correlated.
- Simulated native daily-mean TAS, not observed weather, `tasmax`, tracked heatwave objects, or epidemiological impacts.
- The five offsets are sensitivity perturbations, **not actual climate warming increments**, and they do not by themselves measure generalization to 1-K warming.
- Follow-up: generate figures from the frozen 372-row CSV, expand the direct-native discussion, and trace v5.46 per-seed equality-border provenance. Strict 84-row original equivalence must remain a distinct, unsatisfied evidence gate.
