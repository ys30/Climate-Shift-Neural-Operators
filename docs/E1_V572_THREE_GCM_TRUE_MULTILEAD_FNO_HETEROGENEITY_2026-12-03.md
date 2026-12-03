# v5.72 — Cross-GCM heterogeneity in true 1-, 3-, and 5-day frozen FNO forecasts

**Evidence status.** The independently completed [AWI 4-case run #47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386) and [BCC/CAMS paired run #47179835521](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47179835521) each succeeded with original frozen source and one-step archive replay checks. All three source artifacts were inspected separately. The newly created **independent joint aggregation workflow [#47222570086](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47222570086) was queued at initial drafting; do not claim its own validation passed until its job finishes**. The separate original v5.65↔v5.68 strict 84-record equivalence remains **81/84 FAILED**.

## Design and independent replication

Each GCM (AWI-CM-1-1-MR, BCC-CSM2-MR, CAMS-CSM1-0) uses its own Historical-only frozen original FNO2d (1×/4×, seeds 11/22/33), original one-day native TAS source and target, 2040/2050×SSP245/585 correlated evaluation conditions, and a strict shared **June 6–August 31 = 87 day** target window. For each target, an h-day forecast is initialized from source TAS exactly h days earlier and is recursively propagated without teacher forcing. Same-horizon Persistence repeats that origin-day field. **A three-day contiguous threshold-exceedance event duration does not imply a 3-day forecast lead**. Event-days use the original Historical monthly cell-local P95 and cosine-latitude area weighting. Scores below are mean of four case scores per GCM, with 3 FNO seeds averaged within each case.

There are **3 independent GCM source models**, **12 correlated scenario-year conditions**, **3 FNO seeds per model weight/condition**, and **252 original GCM×case×horizon×model/seed records** (84 per GCM). Pixel-days, seeds and year/SSP scenarios do not increase independent GCM replication. These are descriptive effects; no cross-GCM confidence interval or claim of statistical significance is made.

## Full direct-native source results

**Table 1.** Original frozen FNO4× versus same-horizon Persistence, Recall (%), FPR (%), and RMSE (K).

| GCM | Lead h | Persistence Recall | FNO 4× Recall | ΔRecall (pp) | Persistence FPR | FNO 4× FPR | ΔFPR (pp) | Persistence RMSE | FNO 4× RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| AWI | 1 | 83.070 | 76.426 | −6.644 | 4.288 | 5.812 | +1.523 | 1.720 | 1.578 |
| AWI | 3 | 54.704 | 52.441 | −2.264 | 11.375 | 14.569 | +3.194 | 3.040 | 2.908 |
| AWI | 5 | 42.017 | 44.519 | **+2.502** | 14.075 | 20.602 | **+6.526** | 3.245 | 3.310 |
| BCC | 1 | 85.827 | 69.836 | −15.991 | 3.388 | 4.632 | +1.244 | 2.242 | 2.012 |
| BCC | 3 | 61.826 | 44.862 | −16.964 | 8.819 | 9.073 | +0.254 | 3.836 | 3.470 |
| BCC | 5 | 51.909 | 37.053 | **−14.856** | 10.615 | 10.870 | +0.255 | 4.217 | 3.956 |
| CAMS | 1 | 79.093 | 60.235 | −18.858 | 2.463 | 2.874 | +0.411 | 1.984 | 1.770 |
| CAMS | 3 | 44.373 | 32.072 | −12.300 | 6.627 | 6.147 | −0.480 | 3.107 | 2.855 |
| CAMS | 5 | 30.677 | 23.700 | **−6.976** | 8.042 | 8.328 | +0.286 | 3.439 | 3.214 |

**Main scientific result:** A five-day FNO4× Recall crossover occurs in **AWI only**, not BCC or CAMS. The AWI improvement (+2.50 pp) is accompanied by a much larger FPR increase (+6.53 pp) and modest RMSE worsening (+0.065 K). BCC and CAMS FNO4× have lower five-day Recall than Persistence (−14.86 and −6.98 pp respectively), even though FNO4× has **lower RMSE** in both of those sources (−0.262 K and −0.225 K, respectively). This decoupling of average temperature error and event detection provides a scientifically relevant cross-source example.

## Five-day per-condition reproducibility check

**Table 2.** Five-day FNO4× minus Persistence Recall difference in percentage points, per correlated future condition.

| GCM | 2040 SSP245 | 2040 SSP585 | 2050 SSP245 | 2050 SSP585 |
|---|---:|---:|---:|---:|
| AWI | +5.215 | +3.415 | +0.367 | +1.012 |
| BCC | −10.315 | −17.273 | −17.331 | −14.505 |
| CAMS | −3.727 | −0.798 | −12.871 | −10.509 |

All four AWI conditions show the direction of a five-day Recall crossover, and **none** of the eight BCC/CAMS conditions does. Because conditions within a GCM are correlated this is **descriptive within-GCM consistency, not 4/4 independent replications**.

## Implications for paper framing

- **Supportable:** “Across three independent CMIP6 GCM sources, the direction and magnitude of the model-by-forecast-horizon persistent-event Recall difference varied substantially. Only AWI exhibited a five-day FNO4× Recall crossover, accompanied by higher false-positive rate and worse RMSE; BCC and CAMS retained Persistence Recall advantages despite often smaller FNO RMSE.”
- **Not supportable:** “FNO beats Persistence at five days,” “four independent AWI confirmations,” “a higher Recall implies overall superiority,” “3-day sustained events are issued three days ahead,” “three-GCM significant mean crossover,” “new warming-sensitivity result”, or “original source equivalence is 84/84”.
- **General scientific insight:** RMSE, three-day-qualified Recall, and FPR assess different aspects of model behavior and do not necessarily rank models the same way across different climate-system sources or lead times.
- **Limitations:** only three GCM model members and one geographic region, temperatures are simulated daily-mean TAS, Historical P95 event thresholds, only three fixed seeds, autoregressive rollout can accumulate numerical and model error, future daily targets used for retrospective evaluation rather than operational forecasting.

## Exact sources and joint replay

- AWI original [#47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386), artifact 15761197486.
- BCC and CAMS [#47179835521](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47179835521), artifacts BCC 15772325526 and CAMS 15774154760.
- [Independent source-preserving aggregation script](../scripts/synthesize_cmip6_v572_three_gcm_multilead_fno.py), designed to require all 252 rows, 24 archived FNO one-step validation checks per GCM, all original exporter run IDs, no teacher forcing and the **FAILED original 81/84** flag.
- [New independent three-GCM joint CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47222570086).
