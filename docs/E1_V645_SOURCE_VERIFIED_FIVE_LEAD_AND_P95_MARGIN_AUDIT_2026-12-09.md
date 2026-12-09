# E1 v6.45 — Verified five-lead event Recall and P95 margin stratification (2026-12-09)

**Status:** v6.44 original source-based lead-level forecast #48386880675 **SUCCESS**; v6.45 original 600-row statistical audit #48387602325 **SUCCESS**. The [Historical-first working manuscript](../manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md) has been updated with distinct 2005–2014 Supplementary Results, keeping the original **1970–1979** primary findings unchanged.

## Audit implementation and artifacts

- `scripts/audit_cmip6_v645_lead_event_margin.py`, `tests/test_cmip6_v645_lead_event_margin.py`, `.github/workflows/e1-cmip6-v645-lead-margin-yearpaired.yml`.
- Input: original [v6.44 600-row JSON, artifact #16323654995](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48386880675). v6.44 had already fully reconciled every five-lead annual event confusion and aggregate RMSE with original v6.40.
- New audit checks 600 unique (GCM,seed,epochs,year,lead) identities; identical original Persistence/truth and event-margin strata across all six arms within the same GCM/year/lead; every TP/FP/FN/TN total; **all four margin bins sum to truth event positive**, and their model-specific misses sum to FN.
- 10,000 paired whole-calendar-year resamples per GCM; **shared resample indices across seed/epoch arms and leads**. Recompute Recall from pooled count totals. Report only descriptive 95% intervals; ten summers and overlapping forecast launches are not a climate-model population.
- Outputs on [v6.45 run #48387602325](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48387602325): 60 arm-lead CI rows `S9_12arm_5lead_event_recall_yearpaired_CI.csv`, 48 GCM-arm-P95 margin miss fractions `S10_12arm_P95_margin_miss_rates.csv`, 600 yearly lead RMSE–Recall comparisons `S11_600_source_annual_lead_RMSE_Recall_discordance.csv` and full JSON including source SHA.

## Main numerical findings

**All 60 GCM × seed × epoch × lead Recall contrasts were negative; all 60 year-paired descriptive CI upper bounds were below zero.** The source-specific range of FNO-minus-Persistence Recall difference, percentage points, across six fixed arm configurations:

| Forecast lead | CESM2 range (pp) | CNRM-CM6-1 range (pp) |
|---|---|---|
| 1 | −26.32 to −17.21 | −26.04 to −18.41 |
| 2 | −21.11 to −12.56 | −20.28 to −13.85 |
| 3 | −17.99 to −9.64 | −17.09 to −11.08 |
| 4 | −19.97 to −11.26 | −18.47 to −11.82 |
| 5 | −22.36 to −13.41 | −20.43 to −12.74 |

The absolute Recall deficit was greatest at **lead 1** in the pooled-across-six-arms description in both GCMs; it narrowed through lead 3, then widened again. This means the observed event Recall gap is **not simply monotonic degradation with recursive horizon**. Same event-day/cell outcomes across seeds are dependent: these are not six independent GCM replicas.

**Truth-positive qualified event-day miss fractions by observed margin above training-only monthly-local P95**, expressed as ranges across fixed models:

| P95 margin | CESM2 FNO miss fraction | CNRM-CM6-1 FNO miss fraction |
|---|---|---|
| [0, 0.5) K | 53.95–65.66% | 60.05–68.81% |
| [0.5, 1) K | 44.42–55.55% | 55.37–62.20% |
| [1, 2) K | 50.38–59.12% | 54.14–59.44% |
| [2, ∞) K | 62.05–65.79% | 61.57–68.84% |

An event-day with **observed** TAS ≥P95+2 K can still be an **FNO event mask false negative** because the ≥3 consecutive-day condition fails due to adjacent forecasts. Therefore these observations do **not** alone show that single-day forecast temperatures on the missed days lie below threshold. To separate *single-point miss* from *adjacent-day run break*, an additional analysis of jointly forecast exceedance masks is needed. There is no causal inference about smoothing, model bias mechanism or universal FNO behavior.

## Provenance and limitation boundary

Original train-only P95 and 12 v6.39 checkpoint hashes were verified against successful archived data; no model retraining occurred in v6.44–v6.45. v6.44 reopened only original source-authenticated **2005–2014 Historical** TAS. v6.45 used only v6.44 archived outputs. Neither touched 1970s assessment TAS or future SSP targets. The lead-level results are **exploratory, already inspected Historical diagnostic data**, and **cannot be pooled with original v6.27 1970s paired-year intervals**. The older AWI/BCC/CAMS 81/84 provenance discrepancy remains unresolved.

**Recommended next technical test:** split event false negatives into (a) local same-day forecast below-P95 and (b) same-day above-P95 but missing the required run qualification, then quantify adjacent forecast interruptions. This requires original predicted fields, not only the 600 count rows, and must retain source hashes and independent temporal-origin masks.
