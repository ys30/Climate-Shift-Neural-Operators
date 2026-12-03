# E1 v5.68 — CI-verified same-condition Persistence versus FNO baseline

**New experiment check:** [completed GitHub Actions #47036284405](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405) · [artifact #15684699105](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405/artifacts/15684699105) · [auditable Python script](../scripts/analyze_cmip6_v568_zero_offset_persistence_baseline.py).

**Source:** independently completed 372-row [native direct-source fixed-grid experiment #46774366850](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850). **Strict historical v5.65↔v5.68 equivalence remains FAILED, 81/84**. Do not represent these results as confirmed 84/84 source-equivalent.

## Matched comparison, without pseudo-replication

For each of 3 GCMs (AWI, BCC, CAMS) and 4 *correlated* year×SSP conditions (2040/2050 × SSP245/SSP585), compare:

- **Persistence:** the one native original 0 K prediction for that same GCM, target and historical P95 event mask.
- **FNO 1× and 4×:** the mean of exactly three native frozen seeds at **0 K** only, sharing that condition and source grid.
- **Metrics:** cosine(latitude)-area-weighted qualifying ≥3-day event-day Recall, FP/(FP+TN) FPR and Precision; no forecast-offset selection and no temperature forecast correction.

The artifact reports 12 original Persistence source records, 24 zero-offset FNO 3-seed condition means, 24 FNO-minus-Persistence matched contrasts and 9 GCM×model descriptive mean rows. **Only 3 independent GCM members** exist, with correlated year–scenario, training seeds and cells. Differences below are mean paired source-condition differences in *percentage points*, not inferential estimates.

## Baseline results — 0 K unshifted operating point

| GCM | Model | Event-day Recall (%) | FPR (%) | Precision (%) |
|---|---|---:|---:|---:|
| AWI | Persistence | **83.007** | **4.092** | **84.382** |
| AWI | FNO 1× | 72.610 | 5.263 | 78.757 |
| AWI | FNO 4× | 76.303 | 5.538 | 78.753 |
| BCC | Persistence | **85.771** | 3.222 | **86.785** |
| BCC | FNO 1× | 62.181 | **3.082** | 83.041 |
| BCC | FNO 4× | 69.798 | 4.450 | 79.668 |
| CAMS | Persistence | **79.113** | 2.348 | 80.777 |
| CAMS | FNO 1× | 45.055 | **1.374** | **80.969** |
| CAMS | FNO 4× | 60.240 | 2.740 | 73.715 |

**FNO minus Persistence:**

| GCM | FNO 1× ΔRecall (pp) | FNO 1× ΔFPR (pp) | FNO 4× ΔRecall (pp) | FNO 4× ΔFPR (pp) |
|---|---:|---:|---:|---:|
| AWI | −10.398 | +1.171 | **−6.705** | +1.447 |
| BCC | −23.590 | −0.140 | **−15.973** | +1.228 |
| CAMS | −34.058 | −0.973 | **−18.873** | +0.393 |

Every FNO-vs-Persistence three-seed condition-mean **Recall** contrast is negative (**24/24 paired condition×weight contrasts**). The effect is not uniformly negative or positive for FPR. Persistence has higher Recall than both frozen FNO weights in all 12 repeated GCM×year×SSP conditions.

The 4× FNO improves Recall relative to the 1× FNO by +3.693, +7.617 and +15.185 pp across AWI, BCC and CAMS but **does not catch up to Persistence**. In AWI, FNO 4× has both lower Recall and higher FPR than Persistence in all four repeated conditions; in BCC and CAMS there are occasional condition-level differences, but GCM-average FNO 4× has lower Recall and higher FPR.

## Interpretation and limitations

This is a **material baseline finding** and should not be hidden behind the within-FNO comparison. A long-persistence atmospheric variable can give a naive but strong event-detection reference when the outcome itself requires consecutive above-percentile days. Before attributing the gap specifically to the architecture, inspect the original Persistence construction and lead-time alignment, whether models share genuinely comparable forecast information, and the original FNO RMSE/bias distribution. The current diagnostic does not establish these causal mechanisms.

**No claim** is made that neural operators universally underperform persistence, that a specific FNO architectural mechanism causes the gap, or that these daily-mean TAS simulated climate results translate to observed operational alerts. A lower FPR may come with far lower event Recall. Keep absolute classification metrics alongside relative changes.

## New manuscript Results paragraph

> Relative to the original same-condition Persistence baseline, both Historical-frozen FNO weighting configurations exhibited lower three-day qualified event-day Recall in all 12 correlated GCM–year–SSP conditions. Across AWI, BCC and CAMS, Persistence achieved descriptive mean Recall of 83.01%, 85.77% and 79.11%, compared with 76.30%, 69.80% and 60.24% for the 4× extreme-tail-weighted FNO. The respective FNO 4×−Persistence Recall differences were −6.70, −15.97 and −18.87 percentage points; FPR differences were +1.45, +1.23 and +0.39 points. Thus, increased high-tail weighting substantially narrowed the detection deficit relative to standard FNO training but did not outperform Persistence. These values are descriptive within-GCM condition means and should be interpreted separately from the unresolved 81/84 strict source-equivalence gate.

## Traceable data

- [GitHub Actions #47036284405 — completed](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405)
- [Archived CSV tables, individual 24 matched contrasts and pinned-source SHA provenance](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405/artifacts/15684699105)
- [Reproduction script](../scripts/analyze_cmip6_v568_zero_offset_persistence_baseline.py) · [workflow](../.github/workflows/e1-cmip6-v568-zero-offset-persistence-baseline.yml)

**No confidence intervals, p-values, threshold fitting, or additional trained GCMs are claimed.**
