# E1 v5.70 — Four-condition AWI frozen-FNO 1/3/5-day recursive forecasts: CI-verified results

**Status: SOURCE-BACKED SUCCESS; AWI ONLY (one independent GCM).** Verified GitHub Actions [#47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386), artifact **15761197486**, original export #46744129282. Contains 84 matched condition × horizon × arm records (4 conditions × 3 leads × [Persistence + 2 weights × 3 seeds]), six model-vs-Persistence contrast rows and a SHA-anchored provenance manifest. The original strict v5.65↔v5.68 audit is **81/84 FAILED**, unchanged.

## Methods

All models predict 87 common native summer daily-mean TAS targets (June 6–August 31) across AWI 2040/2050 × SSP245/SSP585. Persistence uses source TAS `h` days before each target; the original Historical-frozen FNO2d is recursively applied `h` times to the identical source-day field, without teacher forcing, for leads `h∈{1,3,5}`. Event-day Recall/FPR use the original Historical monthly local P95 and a qualifying duration of three consecutive hot forecast target days, distinct from lead time. Original one-step predictions were compared with archived tensors for all 24 condition × weight × seed combinations: max difference `3.0517578125e-05 K`, less than predeclared `0.001 K` tolerance. The Historical-only cohort was re-exported from original code because its 7-day artifact expired; source/checkpoint reproducibility was verified. No future fitting.

## Summary over four correlated AWI year × SSP conditions

**Means are arithmetic averages of the four condition-level rates, first averaged across three FNO seeds per condition.** These are not four independent climate-model replications.

| Lead | Model | Recall (%) | FPR (%) | RMSE (K) |
|---:|---|---:|---:|---:|
| 1 | Persistence | 83.070 | 4.288 | 1.720 |
| 1 | FNO 1× | 72.748 | 5.520 | 1.573 |
| 1 | FNO 4× | 76.426 | 5.812 | 1.578 |
| 3 | Persistence | 54.704 | 11.375 | 3.040 |
| 3 | FNO 1× | 47.508 | 13.643 | 2.851 |
| 3 | FNO 4× | 52.441 | 14.569 | 2.908 |
| 5 | Persistence | 42.017 | 14.075 | 3.245 |
| 5 | FNO 1× | 40.182 | 19.501 | 3.217 |
| 5 | FNO 4× | 44.519 | 20.602 | 3.310 |

| Lead | Comparison | ΔRecall (pp) | ΔFPR (pp) | ΔRMSE (K) |
|---:|---|---:|---:|---:|
| 1 | FNO 1× − Persistence | −10.322 | +1.231 | −0.147 |
| 1 | FNO 4× − Persistence | −6.644 | +1.523 | −0.142 |
| 3 | FNO 1× − Persistence | −7.196 | +2.268 | −0.189 |
| 3 | FNO 4× − Persistence | −2.264 | +3.194 | −0.132 |
| 5 | FNO 1× − Persistence | −1.835 | +5.425 | −0.029 |
| 5 | FNO 4× − Persistence | **+2.502** | **+6.526** | **+0.065** |

**Critical interpretation:** On AWI, the 4× arm crosses above Persistence in **Recall** at lead 5 but still incurs substantially **higher FPR**, while RMSE is slightly worse. FNO 1× does not exceed Persistence Recall at any studied horizon in the four-condition mean.

## Condition-level v5.70 4× minus Persistence contrasts

All entries represent difference of per-seed-averaged FNO 4× and the matched persistence scores on each identical 87-day target cohort. RMSE differences in K.

| Condition | Lead 1 ΔRecall (pp) | Lead 3 ΔRecall (pp) | Lead 5 ΔRecall (pp) | Lead 5 ΔFPR (pp) | Lead 5 ΔRMSE (K) |
|---|---:|---:|---:|---:|---:|
| 2040 SSP245 | −5.778 | −0.576 | **+5.215** | +7.052 | +0.125 |
| 2040 SSP585 | −7.565 | −3.498 | **+3.415** | +5.906 | +0.090 |
| 2050 SSP245 | −7.538 | −2.258 | **+0.367** | +5.999 | +0.062 |
| 2050 SSP585 | −5.694 | −2.723 | **+1.012** | +7.148 | −0.017 |

For **every** year×SSP condition, FNO 4× Recall is below Persistence at one and three days and above it at five days; the 5-day FPR increase is **positive in all four conditions**. The latter is a decisive warning not to frame a 5-day Recall crossover as overall skill superiority or an operational advantage. RMSE differences vary by condition.

## Scientific boundaries and next experiment

- **Independent GCM count = 1** for the recursive FNO result, despite four correlated conditions and three training seeds. Treat consistency across these conditions as descriptive.
- The v5.70 data use 87 target days and may not be compared numerically as though identical to the original 91-day v5.68 one-step Tables 1–2.
- True multi-day recursive forecasts differ from retrospectively qualifying a three-day heat event using a sequence of one-day predictions. Both metrics are clearly labeled.
- This is regional **simulated CMIP6 daily-mean TAS**, not observations, daily maximum temperatures, or an operational warning policy.
- Historical original strict 84-row source equivalence remains **81/84 (FAILED)**; an independent successful v5.70 AWI rollout does not resolve it.
- **Next:** reproduce precisely the same four conditions with the original BCC and CAMS Historical-only frozen checkpoints and their native data, preserving each source's original normalization, calendar and grid. Aggregate by three genuinely independent GCM members, report Recall/FPR/RMSE jointly, and avoid pseudoreplicate-based statistical significance.

## Evidence

- [Complete source-backed run](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386)
- [Exact CSV and manifest artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386/artifacts/15761197486)
- [Four-condition AWI executable](../scripts/run_cmip6_v570_awi_all_four_recursive_fno.py)
- [Predeclared experiment design](E1_V570_AWI_FOUR_CONDITION_RECURSIVE_EXPERIMENT.md)
