# E1 v5.52 — Verified magnitude-aware manuscript Results after v5.51

**Evidence provenance:** [successful v5.49 matching-policy audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46209148067) and [successful v5.51 magnitude and five-figure manuscript job](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46214806508) ([figures and 36 source pairs + nine GCM-policy summaries](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46214806508/artifacts/15290937945)). All source simulated daily mean TAS episodes use each GCM's original Historical monthly local P95, 91-day native forecast target windows, frozen original 54 checkpoints, no SSP fit.

## Verified GCM-level 4-case descriptive means

In each cell, values are the mean of **4 correlated year×SSP contrasts within the same GCM**, not independently sampled prediction trials. Recall, fragmentation: percentage points (pp). Duration: days of *difference between conditional signed biases*, computed only for original same-pixel matched uncensored interior episodes.

| GCM | Matching | Persistence − FNO1× episode Recall (pp) | FNO4× − 1× Recall (pp) | FNO1× − Persistence fragmentation (pp) | FNO1× − Persistence matched duration bias (d) |
|---|---|---:|---:|---:|---:|
| AWI | greedy_0 | 19.816 | 3.738 | 2.560 | −0.135 |
| AWI | optimal_0 | 19.769 | 3.723 | 2.560 | −0.134 |
| AWI | optimal_shift1 | 19.675 | 3.732 | −2.387 | −0.132 |
| BCC | greedy_0 | 35.178 | 9.212 | 5.396 | −1.051 |
| BCC | optimal_0 | 35.142 | 9.240 | 5.396 | −1.050 |
| BCC | optimal_shift1 | 34.845 | 9.244 | −0.035 | −1.047 |
| CAMS | greedy_0 | 45.137 | 16.490 | 1.640 | −1.064 |
| CAMS | optimal_0 | 45.113 | 16.487 | 1.640 | −1.063 |
| CAMS | optimal_shift1 | 44.939 | 16.585 | −4.553 | −1.061 |

The **CAMS > BCC > AWI** ordering in persistence-minus-FNO1× episode Recall advantage is descriptive for these selected 3 GCM members and 4 correlated conditions, not a GCM population-ranking inference. Different regional native grid domains, trained frozen checkpoints and source distributions may contribute; no causal attribution of cross-GCM effect magnitudes is supported.

## Proposed Results: episode matching policy and effect magnitudes

> To quantify the magnitude of sustained-hot-episode detection differences, we summarized four correlated year–scenario evaluations separately for each of three independently simulated CMIP6 model members. Under the original strict greedy matching convention, persistence exceeded standard FNO episode Recall by 19.82, 35.18 and 45.14 percentage points in AWI, BCC and CAMS, respectively (descriptive means of the four conditions per model). Matching-policy sensitivity showed that these advantages remained substantial under exact one-to-one maximum-cardinality matching (19.77, 35.14 and 45.11 points) and with ±1-day relaxed candidate matching (19.68, 34.85 and 44.94 points). Increasing the FNO historical hot-tail loss weight from 1× to 4× improved episode Recall by 3.74, 9.21 and 16.49 percentage points under strict greedy matching. The relatively more negative matched, uncensored episode-duration bias for standard FNO versus persistence was −0.135, −1.051 and −1.064 days, respectively; this quantity is a difference between conditional signed duration errors and is not the duration error for entirely missed episodes. By contrast, fragmentation excess under strict matching (2.56, 5.40 and 1.64 points) reversed sign at the GCM-summary level with ±1-day candidate relaxation (−2.39, −0.04 and −4.55 points), highlighting sensitivity of this matching-dependent measure to how forecast and reference runs are linked.

## Figure plan, from verified artifact

- `fig_v551_recall_gap.png` — Persistence-minus-FNO1× episode Recall in pp, by GCM and matching policy.
- `fig_v551_tailweight_gain.png` — FNO4× training gain in pp.
- `fig_v551_fragmentation.png` — strict and relaxed candidate fragmentation in pp, with definition caveat.
- `fig_v551_duration_gap.png` — difference in conditional signed matched-duration error, days.
- `fig_v551_duration_tailweight.png` — FNO4×-minus-1× conditional matched-duration bias, days.

A point is a descriptive GCM-level mean over 4 correlated evaluations. A bar represents their **minimum and maximum, NOT a confidence interval**. The manuscript must cite the original 36-row case-by-policy table and not derive p-values from 36 correlated case-policy combinations, native pixels or repeated optimization seeds.

## Cautions and actionable next test

The result is **not** proof of causal fragmentation by the neural operator. In `optimal_shift1`, predicted intervals are not physically changed, but ±1-day candidate links are admitted, which changes the operational definition of candidate fragmentation. Distinguish **actual event segmentation** from **match-graph candidate multiplicity**, report only the original strict-overlap fragmentation as a physical run diagnostic, and label relaxed-matching fragmentation differently.

Recommended next scientific step: **v5.53 physical run fragmentation vs candidate multiplicity audit**. Derive an invariant temporal-segmentation measure from unchanged forecast and observed episode runs and separately calculate matching-dependent candidate-edge multiplicity, then verify their difference under 0-day and ±1-day rules. It requires original per-pixel episode series; do not reconstruct event segmentation from the 36-row summaries.

### Reproducibility constraints
- GCM independence n=3, 12 correlated GCM–year–SSP cells, 36 policy-case evaluations and 84 original row-level predictions.
- All outputs post hoc exploratory, unregistered. The original thresholds, model weights and source date positions are immutable.
- Native simulated daily-mean TAS same-pixel >=3-day episodes, not observed weather, tasmax extremes or spatially connected heatwave objects.
- Conditional duration bias excludes 91-day window-censored and completely unmatched episode pairs.
