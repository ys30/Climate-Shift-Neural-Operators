# v5.79: Fixed, outcome-unfitted FNO4× postprocessing sensitivity at five-day lead

**Source-status:** Independent frozen-original three-GCM [v5.78 episode audit #47479372091](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47479372091) **SUCCEEDED**. New [AWI v5.79](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489761647) and [BCC/CAMS v5.79](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489776217) were running at first documentation. They should **not be represented as verified scientific numeric results until their CI and source manifests are checked**. Original strict 84-row cross-version equivalence remains **81/84 FAILED**.

## Scientific objective

The original source-native v5.74–v5.78 results show that FNO4× can have lower temperature RMSE yet poorer high-temperature event Recall, especially in BCC/CAMS, accompanied by underprediction of true hot days, reduced temporal fluctuations and omitted true hot events. These are associations. This new experiment intentionally tests a **fixed intervention sensitivity**, NOT calibrated or causal model improvement: do small prespecified corrections to the already-produced FNO4× forecast and inspect joint changes in Recall, FPR, RMSE and full-event omission.

## Frozen test-time design

Original AWI/BCC/CAMS Historical-only training checkpoints, **original model 4×, 3 seeds (11,22,33) per GCM**, four correlated 2040/2050×SSP245/585 source cases and the same 87 June 6–August 31 target dates. The model always receives the **true lead-5 source TAS** and makes the original five-step frozen autoregressive forecast with **no teacher forcing**. The next adjustment applies *after* all five FNO steps, never during rollout.

Let `T_hat` be the original FNO five-day predicted Kelvin field and `mu_hist` the model's immutable **Historical-only original training mean (K)** (AWI `frozen.train_mean`, BCC `frozen.mean`, CAMS `frozen.mu`). Define three non-calibrated interventions, plus the untouched original output:

| Arm | Forecast transformation |
|---|---|
| Untouched | `T_hat` |
| Fixed offset | `T_hat + 0.5 K` |
| Fixed amplitude | `mu_hist + 1.1 × (T_hat − mu_hist)` |
| Both fixed changes | `mu_hist + 1.1 × (T_hat − mu_hist) + 0.5 K` |

The 0.5 K shift and 1.1 amplitude factor are intentionally **fixed before reading future SSP evaluation labels**. Neither shift, amplitude, threshold, historical centering, nor model weights are selected using 2040/2050 SSP truth or outcome information; there is **no fitted per-GCM correction, no test-time target normalization and no tuning to F1/Recall**.

Note that the amplitude transform is globally centered around the Historical training mean, **not a pure variance-only isolation**: it can also alter the forecast mean relative to historical. Therefore, even if event Recall changes, it is inappropriate to attribute that response uniquely to variance damping. This experiment is a **sensitivity diagnostic**, not an isolated mechanism mediation effect.

## Reproducibility and evidence gates

- Restore original source SHA-verified Historical and native future TAS, all original original frozen checkpoints, and enforce one-day source identity before any altered forecast scoring.
- Confirm **12 archived one-day original frozen FNO4× output replay comparisons per GCM** (4 source cases × 3 original seeds), maximum absolute numerical difference ≤0.001 K.
- 4 future cases × (one Persistence + three FNO4× seeds × four fixed arms) = **52 source records per GCM**, with five GCM/model/intervention descriptive means. Three GCMs would provide 156 source records; only **n=3 GCM members** are independent.
- Report all of original Historical P95 ≥3-day event Recall/FPR, RMSE, fraction of qualifying true runs entirely omitted and strict interior ≥3-day retention, with no cherry-picking based on Recall alone.
- Explicitly declare `future_truth_used_for_calibration=false`, `future_predictions_used_to_fit_adjustment=false`, `causal_mediation_proven=false`, `generalized_improvement_proven=false`, and legacy strict source equivalence `81/84 FAILED`.
- No mechanism efficacy claims before the source-specific CI outputs are successfully verified.

## What would be an independent validation?

A defensible calibrated correction study would fit all correction parameters on **Historical-only or predeclared separate validation years/models**, freeze them, then score an **untouched** held-out climate source/year; ideally compare competing Recall/FPR/CSI curves, threshold-near misses, observed variance, episode omission and temperature RMSE. The fixed, outcome-unfitted perturbations here can guide that design but do **not** constitute such calibration or a causal proof.

## Implementation

- [v5.79 fixed-adjustment source experiment](../scripts/run_cmip6_v579_fixed_postprocess_sensitivity.py)
- [Dedicated identity / parameter-control unit tests](../tests/test_cmip6_v579_fixed_postprocess_sensitivity.py)
- [AWI immutable-source CI](../.github/workflows/e1-cmip6-v579-awi-fixed-intervention-sensitivity.yml)
- [BCC/CAMS immutable-source CI](../.github/workflows/e1-cmip6-v579-bcc-cams-fixed-intervention-sensitivity.yml)
