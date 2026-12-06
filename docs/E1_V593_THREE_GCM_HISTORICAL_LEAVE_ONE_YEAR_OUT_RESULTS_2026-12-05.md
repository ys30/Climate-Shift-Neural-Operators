# E1 v5.93 — Three-GCM 1970s leave-one-year-out robustness

**Verified GitHub Actions:** [success #47606583733](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47606583733).
**Original source:** v5.92 full original 1970–1979 yearwise frozen-model contingency, [success #47604077600](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600).

For each GCM and frozen FNO contrast with Persistence, exclude the **same** one calendar year from every source-year and seed-specific row, score the remaining **nine** summers, without re-estimating the 1960s-only scalar bias, renormalizing source climatology or selecting checkpoints. Ten exclusions per GCM; 3 models × 2 FNO policies × 4 metrics × 10 excluded years = 240 contrasts. This is a sensitivity audit, **not** a formal bootstrap or statistical independence test.

## Source-verified corrected FNO minus Persistence: minimum–maximum across the ten single-year omissions

| GCM | RMSE K (negative = lower) | qualified ≥3-day hot-event recall, percentage points | qualified CSI, percentage points |
|---|---:|---:|---:|
| AWI | −0.07698 to −0.03627 | −7.493 to −4.362 | −6.018 to −4.453 |
| BCC | −0.24300 to −0.15751 | −5.243 to −0.140 | −8.236 to −4.562 |
| CAMS | −0.29475 to −0.22452 | −2.429 to −0.771 | −1.396 to −0.393 |

All ten omissions for each GCM retain the same sign on these three contrasts: **corrected FNO has lower temperature RMSE and lower qualified hot-event recall and CSI than Persistence** in this selected Historical holdout comparison. No claim that these ten highly overlapping nine-year reanalyses are independent replications or that these intervals have 95% coverage.

**Interpretation together with v5.92:** leave-one-year-out direction stability does not imply paired-year bootstrap confidence intervals exclude zero; the v5.92 CAMS CSI and recall ranges, BCC recall and AWI RMSE ranges cross zero. Preserve both qualified statements.

Original training years 1980–2004 and checkpoint selection years 2005–2014 come **after** both 1960s scalar fitting and 1970s holdout scoring. Neither 1970s retrospective validation nor its sensitivity tests demonstrate prospective climate-shift or independent SSP generalization.

## Next: mechanism isolation

v5.94 will compare *the same original frozen FNO seed* before versus after the 1960s scalar offset on exactly matched 1970s years. This separates the incremental correction effect from the overall FNO-versus-Persistence difference. Its CI is [#47606634224](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47606634224), queued when this report was prepared. No v5.94 results or claims until successful CI audit.
