# v5.76 — Original-frozen five-day FNO: high-temperature bias, temporal variability, and event misses

**Evidence level:** Original [AWI v5.74 CI #47435134365](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435134365) and [BCC/CAMS v5.75 CI #47435332210](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435332210) independently **SUCCEEDED**, preserving original Historical-only checkpoints and 24 one-step source replay gates in each GCM. Their downloaded original daily diagnostic CSV outputs were inspected. An [additional independent 3-GCM synthesis CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v576-three-gcm-five-day-daily-mechanism-audit.yml) has been submitted and should be checked separately before claiming its joint artifact is CI-verified. **Original v5.65–v5.68 strict 84-row source equivalence is still 81/84 (FAILED).**

## Study design and unit of replication

Three GCMs (AWI, BCC, CAMS); each has four **correlated** year × SSP conditions (2040, 2050 × SSP245, SSP585); three frozen original FNO seeds for 1× and 4× and one same-origin Persistence per condition. All forecast **native daily mean TAS** with a **true five-day lead**, and are verified on the same **87 common target days, June 6–August 31**. FNO intermediate recursive states contain no future truth (no teacher forcing). Event-day detection requires ≥3 consecutive daily exceedances of original training-only local monthly P95; daily hot-day miss rate is an explicitly distinct metric.

Averaging first across FNO seeds and then across four year×SSP cases produces GCM-level descriptive means; the **independent source count is three GCMs**, not 12 conditions, 84 seed/arm records or many spatial cells.

## Observed metrics, direct from successful source-backed CSV artifacts

**Table 1.** Forecast temperature bias on *truly* above-P95 native days, unweighted mean of per-cell temporal standard-deviation ratios averaged over native pixels/cases, and retrospective three-day event-day Recall.

| GCM | Model | Temperature bias on true P95-hot days (K) | Forecast/reference native pixel temporal SD | Three-day event Recall (%) |
|---|---|---:|---:|---:|
| AWI | Persistence | −2.020 | 1.054 | 42.017 |
| AWI | FNO 4× | −1.716 | 0.893 | 44.519 |
| BCC | Persistence | −2.081 | 1.024 | 51.909 |
| BCC | FNO 4× | −2.605 | 0.796 | 37.053 |
| CAMS | Persistence | −2.566 | 1.018 | 30.677 |
| CAMS | FNO 4× | −2.801 | 0.795 | 23.700 |

**Table 2.** Native daily P95 classification diagnostics and temperature RMSE. *Daily hot-day misses are not the same statistic as three-day-qualified event-day misses.*

| GCM | Model | Daily hot-day misses among reference P95-hot days (%) | Daily false-hot classification among nonhot days (%) | RMSE (K) |
|---|---|---:|---:|---:|
| AWI | Persistence | 56.97 | 17.97 | 3.245 |
| AWI | FNO 4× | 55.23 | 24.00 | 3.310 |
| BCC | Persistence | 48.82 | 15.03 | 4.217 |
| BCC | FNO 4× | 63.03 | 14.02 | 3.956 |
| CAMS | Persistence | 67.24 | 12.77 | 3.439 |
| CAMS | FNO 4× | 75.19 | 10.64 | 3.214 |

**Table 3.** Additional five-day FNO 1× diagnostics, included to avoid exclusive focus on the 4× model.

| GCM | FNO 1× true-hot-day bias (K) | FNO 1× forecast/reference temporal SD | FNO 1× true-hot-day miss (%) | FNO 1× event-day Recall (%) |
|---|---:|---:|---:|---:|
| AWI | −1.992 | 0.788 | 59.61 | 40.18 |
| BCC | −3.207 | 0.679 | 72.97 | 27.22 |
| CAMS | −4.044 | 0.580 | 93.78 | 4.90 |

## Scientific interpretation: plausible but not identified mechanisms

All three FNO 4× sources have lower forecast/reference temporal standard deviation ratios than Persistence. In **BCC and CAMS**, the FNO 4× also has more negative temperature error **conditioned on truly hot days**, plus larger daily P95 hot-day miss fractions. These features are **consistent with** greater damping of temporal temperature variability and errors around the event-defining threshold contributing to worse persistent-event Recall, even as average RMSE improves. This is an association across three GCMs and does **not** prove that damping causes missed events or quantify each mechanism's attributable share.

In **AWI**, the FNO 4× has a *less negative* true-hot-day bias than Persistence (−1.716 versus −2.020 K) and slightly fewer daily hot-day misses, but substantially more false-hot classifications (24.00% versus 17.97%) and a worse five-day RMSE. This supports the earlier observation that AWI's five-day Recall improvement has an increased false-alarm cost, not a general superiority over Persistence.

All three GCMs' FNO 1× displays more severe temporal damping than 4×, particularly CAMS (mean SD ratio 0.580). In CAMS, FNO 1× has very low five-day event-day Recall (4.90%) and a high daily true-hot-day miss fraction (93.78%). This should be reported as an exploratory source-specific frozen-model observation, not a robust across-model generalization.

## What remains unproven, and a meaningful next experiment

We have not isolated a causal mechanism, quantified spectral attenuation by scale, measured spatial displacements, or determined whether individual event-run duration is shortened. A stronger next experiment should archive **the same 87-day original recursive FNO forecast arrays** and quantify the observed run-length distribution, event onset/termination mismatches, per-cell threshold distance, and temperature-variance changes under matched lead, ideally with a predeclared event-aware correction tested on held-out years rather than tuning to evaluated future SSP conditions. Do not relabel the original strict source-equivalence check as passed (still **81/84 FAILED**).

### Exact source/CI references

- [AWI original-frozen five-day daily diagnostics](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435134365) · artifact **15896690585**
- [BCC and CAMS original-frozen five-day daily diagnostics](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435332210) · artifacts BCC **15896555852**, CAMS **15894728441**
- [Source-hashed three-GCM v5.76 synthesis](../scripts/synthesize_cmip6_v576_three_gcm_daily_error_diagnostics.py)
- [Independent v5.76 joint CI](../.github/workflows/e1-cmip6-v576-three-gcm-five-day-daily-mechanism-audit.yml)
