# E1 v5.79 source-success outcomes and v5.80 independent three-GCM audit

**Evidence status:** Original-frozen [AWI #47489761647](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489761647) and [BCC/CAMS #47489776217](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489776217) source jobs have **all SUCCEEDED**. Artifacts AWI **15920392913**, BCC **15920535165**, CAMS **15920500289** were downloaded, and their five-row GCM-level descriptive CSVs inspected. The separate [v5.80 joint source-locked audit](../.github/workflows/e1-cmip6-v580-three-gcm-fixed-intervention-joint-audit.yml) was created but must not be reported as independently passed before CI verifies it. Historical cross-version strict source equivalence **81/84 remains FAILED**.

## Scientific question and constraints

Can a pre-specified *non-fitted* temperature increase or Historical-train-mean-centered anomaly amplification alter the trade-off between five-day FNO4× persistent extreme-event Recall, FPR and average temperature RMSE?

All three original GCMs, four correlated year×SSP conditions per GCM, original frozen FNO4× (three original seeds, no teacher forcing), matching one-source Persistence and the same native 87 summer target dates. Each FNO result is transformed *only after* all five original frozen inference steps by one of four predeclared adjustments:

- Untouched original.
- Fixed temperature shift **+0.5 K**.
- Fixed **1.1×** amplification about the immutable original Historical-only training mean.
- Both fixed adjustments simultaneously.

Neither fixed parameter was selected or fitted using future SSP truth. This is a **diagnostic fixed intervention sensitivity, not calibrated forecast skill or a causal mediation estimate**. In particular, the Historical-mean-centered 1.1× change is **not a pure variance change**, because it can move the forecast mean as well.

## Source-backed true lead-5 FNO 4× outcomes

**Table 1.** Four future condition means, first averaging three frozen FNO seeds within each condition; rates in percent, RMSE in Kelvin.

| GCM | Fixed output processing | Event-day Recall (%) | FPR (%) | RMSE (K) |
|---|---|---:|---:|---:|
| AWI | Persistence (unchanged) | 42.02 | 14.08 | 3.245 |
| AWI | FNO4× untouched | 44.52 | 20.60 | 3.310 |
| AWI | FNO4× +0.5 K | 53.42 | 26.94 | 3.407 |
| AWI | FNO4× Historical amplitude 1.1× | 70.27 | 39.26 | 3.833 |
| AWI | FNO4× both fixed changes | 76.94 | 46.18 | 4.079 |
| BCC | Persistence (unchanged) | 51.91 | 10.61 | 4.217 |
| BCC | FNO4× untouched | 37.05 | 10.87 | 3.956 |
| BCC | FNO4× +0.5 K | 45.73 | 15.43 | 3.938 |
| BCC | FNO4× Historical amplitude 1.1× | 58.91 | 25.20 | 4.186 |
| BCC | FNO4× both fixed changes | 65.93 | 31.31 | 4.304 |
| CAMS | Persistence (unchanged) | 30.68 | 8.04 | 3.439 |
| CAMS | FNO4× untouched | 23.70 | 8.33 | 3.214 |
| CAMS | FNO4× +0.5 K | 32.30 | 12.53 | 3.275 |
| CAMS | FNO4× Historical amplitude 1.1× | 47.09 | 21.33 | 3.505 |
| CAMS | FNO4× both fixed changes | 56.83 | 28.71 | 3.709 |

**Important interpretation:** All three GCMs have higher FNO4× Recall after either positive shift or Historical-centered amplitude adjustment, but the same changes raise FPR. The +0.5 K shift raises Recall by **+8.90, +8.68 and +8.60 percentage points** in AWI, BCC and CAMS, respectively, and increases FPR by **+6.34, +4.56 and +4.20 points**. In BCC, the small shift also slightly lowers RMSE **3.956→3.938 K**, but this improvement cannot cancel out the larger FPR. In AWI/CAMS the shift worsens RMSE. With 1.1× Historical-centered anomaly amplification, Recall rises more but FPR rises substantially, and RMSE worsens in all three GCMs relative to the original FNO4×.

The combined shift+amplitude arm has the highest Recall **and the highest FPR and RMSE of the four FNO adjustments** in each GCM; reporting only its Recall would misleadingly indicate improved skill.

## Source experimental integrity and limits

The original CI jobs reloaded original immutable Historical-only checkpoints, compared 12 one-step FNO4× archived forecasts per GCM within 0.001 K, used the unaltered original five-step recursive model before output transformation and fixed Historical-only means without selecting any future SSP model/threshold/calibration. The separate source-verified [v5.78 event-run study](E1_V578_THREE_GCM_CI_SOURCE_VERIFIED_EVENT_RUN_LENGTH_AND_P95_2026-12-04.md) and [v5.76 day-level error analysis](E1_V576_THREE_GCM_FIVE_DAY_P95_BIAS_AND_TEMPORAL_VARIANCE_2026-12-04.md) explain why event omission/threshold crossings are worth investigating.

These are three independent GCM models but only four correlated future condition replicates per GCM and three training seeds per original frozen arm. No p-value or GCM-population confidence interval is asserted. Intervention strength (0.5 K, 1.1×) is fixed, not optimized nor causally decomposed; amplification about the training mean may alter both bias and variability. **The old 81/84 source-equivalence issue is unresolved**, despite this independent source experiment passing.

## Next experiment

A defensible forecasting *correction* must estimate parameters using **Historical-only or separately designated validation years**, freeze them before accessing SSP test truths, then evaluate untouched holdout GCMs or years. Jointly evaluate RMSE, Recall, FPR, CSI, full event omission, and retained three-day event streaks; avoid selecting an intervention from the same 2040/2050 SSP evidence used for final reported skill. Fixed sensitivity here is evidence of score responsiveness, not intervention efficacy.

## Reproduction

- [Original AWI v5.79 CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489761647)
- [Original BCC/CAMS v5.79 CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489776217)
- [Exact fixed-sensitivity script](../scripts/run_cmip6_v579_fixed_postprocess_sensitivity.py)
- [v5.80 independent original-artifact synthesis](../scripts/synthesize_cmip6_v580_three_gcm_fixed_sensitivity.py)
- [v5.80 independent source CI](../.github/workflows/e1-cmip6-v580-three-gcm-fixed-intervention-joint-audit.yml)
