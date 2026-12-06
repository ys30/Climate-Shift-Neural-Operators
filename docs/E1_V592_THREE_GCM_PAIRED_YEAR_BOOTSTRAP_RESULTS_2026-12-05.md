# E1 v5.92 — Real three-GCM Historical holdout paired-year uncertainty

**Evidence:** successful original-source metric replay and 2,000 paired-year bootstrap, [CI run 47604077600](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600), artifact `e1-v592-three-GCM-real-Historical-1970s-10year-paired-bootstrap-NOT-prospective`.

## Design and independent source evidence

Original AWI, BCC and CAMS frozen FNO4× forecasts at lead five days. Native daily mean TAS (K), fixed 1980–2004 Historical training-only monthly-local P95. 1960–1969 source is used solely to fit one seed-specific scalar additive correction; 1970–1979 is held out and scored only once, ten disjoint year-level summer blocks, 87 target days each. These dates are **earlier than original 1980–2004 training and 2005–2014 checkpoint selection**. This is NOT prospective, future SSP generalization, a climate-change causal attribution, or a test of random GCM population.

The v5.92 program independently recomputed all original 1970s source-year SSE, event TP, FP, FN and TN from all three SHA-verified native frozen forecast tensor archives and **reconciled** their 10-year aggregate metrics against successful original v5.85/v5.88/v5.90 calculations. Original seed set (11, 22, 33) remains fixed, and summer-year blocks—not correlated daily targets, pixels, or seeds—are resampled. Each original GCM receives 2,000 seeded ten-year within-model paired bootstrap replicates. The contrasts are **FNO method minus native Persistence**, not causal effects.

## Original uncorrected and 1960s-bias-corrected five-day results on 1970–1979

| GCM | Model | RMSE (K) ↓ | Qualified >=3-day event Recall (%) ↑ | CSI (%) ↑ |
|---|---|---:|---:|---:|
| AWI | Persistence | 3.4285 | 24.02 | 14.54 |
| AWI | Original frozen FNO4× | 3.4282 | 26.29 | 9.81 |
| AWI | 1960s fit-only scalar-offset FNO4× | **3.3708** | 17.63 | 9.27 |
| BCC | Persistence | 4.3195 | **21.77** | **12.18** |
| BCC | Original frozen FNO4× | 4.1623 | 20.62 | 4.74 |
| BCC | 1960s fit-only scalar-offset FNO4× | **4.1157** | 19.45 | 5.16 |
| CAMS | Persistence | 3.5230 | **7.74** | **4.24** |
| CAMS | Original frozen FNO4× | 3.2692 | 7.33 | 3.65 |
| CAMS | 1960s fit-only scalar-offset FNO4× | **3.2632** | 6.18 | 3.37 |

FNO values are the arithmetic means of original three-seed **model-level metrics**. Persistent-event eligibility is pixel-level at least three contiguous days above each GCM's own training-only local P95; runs are not joined across year boundaries.

## Exploratory 95% paired-year percentile intervals — bias-corrected FNO minus Persistence

| GCM | RMSE delta (K); negative = improvement | Recall delta (pp); positive = improvement | CSI delta (pp); positive = improvement |
|---|---|---|---|
| AWI | −0.05767 [−0.13146, +0.01616] | −6.392 [−9.689, −1.295] | −5.270 [−7.017, −2.570] |
| BCC | −0.20375 [−0.37174, −0.03767] | −2.325 [−8.356, +5.261] | −7.022 [−12.638, −1.586] |
| CAMS | −0.25976 [−0.36263, −0.15649] | −1.557 [−3.681, +0.388] | −0.876 [−2.131, +0.210] |

Intervals conditional on original ten year blocks and models, obtained by resampling **year IDs in paired form** within each GCM; every selected year contributes all source and predicted target fields. Interannual persistence may remain, so percentile intervals are not guaranteed frequentist coverage intervals. No population p-values or broad GCM generalization are inferred. AWI and BCC have below-zero CSI-difference intervals; CAMS's interval crosses zero. AWI's RMSE difference interval crosses zero; BCC and CAMS are below zero. Only AWI shows a below-zero event recall-difference interval; BCC and CAMS cross zero. **Cross-zero is not evidence of equivalence.**

## Research interpretation

Average predictive error and extreme-event detection do not necessarily track one another. Scalar bias adjustment consistently lowers ten-year RMSE point estimates for three pre-1980 native Historical holdouts but also lowers three duration-qualified hot-event CSI point estimates versus Persistence. The degree of within-GCM ten-year consistency varies (most notably weak CAMS CSI evidence), so the defensible manuscript claim is *an observed predictive objective/event detection mismatch in selected real CMIP6 model members*, **not** a universal Neural Operator limitation or future climate-shift causal finding.

## Evidence limitations and required next checks

1. The three GCMs are purposively examined and have distinct native grids, regional climate climatologies and event prevalence. Avoid pooling pixels, averaging raw RMSE across GCMs as an ensemble summary, or pretending three seeds are independent climate-model members.
2. The 1970s evaluation is before original model training and selection. It is separated from the 1960s scalar-bias fitting cohort, but does not provide prospective forecast evidence.
3. The same Historical data source family and recurring original event design underlie model comparisons. The 2,000-year bootstrap is exploratory, not a prospective registered sample size.
4. Original 84-row earlier cross-version replay remained 81/84; exact full cross-version provenance equivalence remains unresolved.
5. Next: leave-one-year-out sensitivity, event-prevalence stratification, scenario-locked future SSP tests with new GCM members, and eventually a test that is predeclared before future target access.

## Reproducibility

- Script: `scripts/uncertainty_cmip6_v592_three_gcm_paired_year_bootstrap.py`.
- CI: [v5.92 source-pinned run #47604077600](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600).
- Original descriptive synthesis: [v5.91 run #47596210982](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47596210982).
- Artifact files: `v592_1970s_three_GCM_paired_year_24_contrasts.csv`, `v592_original_1970s_yearwise_frozen_forecast_contingency.csv`, `v592_three_GCM_paired_year_exploratory_manifest.json`.
