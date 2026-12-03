# v5.73 — RMSE versus persistent-event fidelity: matched GCM/lead diagnostic

**Status:** Original source archives for AWI, BCC and CAMS were downloaded from individually **successful** frozen-model recursive CI jobs, and the 252 source records have been analyzed descriptively. A fresh standalone [v5.73 diagnostic CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47225706398) was initiated; do not represent the separate new CI as successful before verification. Original cross-version **81/84 strict source equivalence remains FAILED**.

## Question

Does a lower RMSE imply better ability to identify days belonging to persistent (> Historical cell/month P95 for ≥3 consecutive days) simulated heat events? The answer in these fixed original 87-day target comparisons is **no**. These results do not establish a *causal explanation* for the discrepancy; that would require a genuine daily-error and threshold-distance decomposition based on archived recursive forecast **tensors**, not just stored confusion counts and aggregate errors.

## Source and matching design

Original frozen Historical-only recursive predictions from [AWI #47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386) and [BCC/CAMS #47179835521](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47179835521). All methods forecast the same **87 target days June 6–August 31**, with true leads 1, 3 and 5 native days. The two compared arms are FNO 4× (three archived frozen training seeds averaged **within** each GCM×year×SSP×lead) and same-condition Persistence (one). 

There are 36 **matched GCM–year–SSP–lead contrasts**, organized under **only three independent GCMs**; years/SSPs within a GCM are correlated. Counts below are **descriptive case inventory**, not independent confirmations or binomial hypothesis tests.

## Main discordance result

A matched condition is considered discordant when **FNO 4× RMSE is strictly lower than Persistence RMSE, but its three-day-qualified event Recall is also strictly lower**.

| Independent GCM source | Lead 1 | Lead 3 | Lead 5 | Total discordant correlated comparisons |
|---|---:|---:|---:|---:|
| AWI | 4/4 | 4/4 | 0/4 | **8/12** |
| BCC | 4/4 | 4/4 | 4/4 | **12/12** |
| CAMS | 4/4 | 4/4 | 4/4 | **12/12** |
| All sources | 12/12 | 12/12 | 8/12 | **32/36** |

At lead 5 only AWI displayed a higher FNO 4× Recall (+2.502 pp mean) accompanied by **more false positives** (+6.526 pp FPR) and slightly worse mean RMSE (+0.065 K). In BCC/CAMS, mean lead-5 FNO 4× RMSE improves by −0.262/−0.225 K but Recall worsens by −14.856/−6.976 pp, respectively. This is clear descriptive evidence that the metrics do not necessarily rank models the same way.

## Event-area diagnostics using original weighted confusion counts

To investigate a **possible contributor** (not proven cause), reconstruct both true and forecast-qualified event area rates from the original cosine-latitude-weighted TP/FP/FN/TN:

\[
r_{\rm pred/ref}=\frac{TP+FP}{TP+FN},\qquad
\mathrm{CSI}=\frac{TP}{TP+FP+FN}.
\]

These are computed separately within each seed/condition, then averaged descriptively, and cannot be replaced with a ratio calculated from already averaged Recall/FPR.

| GCM | Lead | Persistence mean predicted/reference event area ratio | FNO 4× mean ratio | FNO 4× − Persistence predicted event-area rate (pp) | FNO 4× − Persistence CSI (pp) |
|---|---:|---:|---:|---:|---:|
| AWI | 1 | 0.984 | 0.972 | −0.25 | −8.76 |
| AWI | 3 | 0.955 | 1.050 | +1.98 | −4.63 |
| AWI | 5 | 0.929 | **1.196** | **+5.59** | −2.77 |
| BCC | 1 | 0.989 | 0.877 | −2.33 | −16.62 |
| BCC | 3 | 0.953 | 0.805 | −3.29 | −13.67 |
| BCC | 5 | 0.925 | **0.801** | −2.86 | −11.74 |
| CAMS | 1 | 0.979 | 0.818 | −1.78 | −17.04 |
| CAMS | 3 | 0.950 | 0.779 | −1.80 | −7.61 |
| CAMS | 5 | 0.920 | **0.859** | −0.49 | −4.56 |

**Interpretation:** At lead 5, AWI FNO 4× labels more area-days as persistent events than the corresponding underlying true event area (mean predicted/reference ratio ~1.20), while BCC/CAMS label fewer (~0.80/0.86). This is consistent with AWI's higher Recall plus much higher FPR, and BCC/CAMS' missed event-day detection. Yet CSI (intersection-over-union of event-day area) becomes worse for FNO 4× in **all three GCMs** at lead 5; an AWI Recall crossover therefore should not be described as stronger overall event segmentation.

**Not yet established:** Whether the predicted-event area imbalance arises from (i) mean temperature bias near P95, (ii) forecast variance/damping, (iii) spatial displacement, (iv) persistence/temporal autocorrelation or (v) error compounding in autoregressive rollout. Confusion sums and scalar RMSE alone do not identify those mechanisms. The next stage requires storing **original source-specific full 87-day recursive prediction arrays** with immutable hashes and computing event-conditioned residuals, quantiles, run-length distributions and threshold-distance distributions. All explanations should remain hypotheses until these tests are completed.

## Reproducible audit

- [Python v5.73 source-only diagnostic](../scripts/analyze_cmip6_v573_rmse_event_fidelity_discordance.py) uses the original three 84-row GCM artifacts, verifies original seed, model, year, SSP, horizon, original exporter ID and historical equivalence failure, recomputes Recall/FPR directly from weighted confusion areas, and exports 36 paired conditions, nine GCM-lead means, and a JSON source provenance manifest.
- [Independent v5.73 Actions workflow](../.github/workflows/e1-cmip6-v573-rmse-event-fidelity-discordance.yml) refuses partial GCM input, source substitution, invalid confusion areas or a silently altered 32/36 descriptive signature.
- Independent GCM count **n=3**. No population p-value, pseudo-independent bootstrap over pixels, or 84/84 source-equivalence assertion is warranted.
