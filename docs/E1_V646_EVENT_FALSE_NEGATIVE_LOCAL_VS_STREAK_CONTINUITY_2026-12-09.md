# E1 v6.46 — Exact source-verified event FN decomposition: local threshold versus shortened hot streak (2026-12-09)

## Goal

The source-verified v6.45 five-lead exploratory Historical cohort recorded qualified-event false negatives even for observed days ≥2 K above a train-only local monthly P95 threshold. This can reflect at least two logically distinct mechanisms: **(A) forecast temperature is not strictly above its own target-day P95**; or **(B) forecast temperature is strictly above P95 on that day, but the forecast sequence containing it does not reach the required uninterrupted ≥3 days**. An observed day ≥P95+2 K can fall into either class. The decomposition is a descriptive classification of *forecast/event-rule behavior*, **not proof of a causal neural-network smoothing mechanism**.

## Fixed protocol and physical units

- Two GCMs, CESM2 and CNRM-CM6-1, three previously predeclared seeds 11/23/37, two fixed training budgets 2/6 epochs, ten **2005–2014 Historical** summers, five forecast leads, 87 overlapping launch windows per year.
- Original v6.39 checkpoints, v6.17 training-only 1980–2004 local monthly P95 thresholds and source-v6.11 SHA-fingerprinted Historical TAS are all verified against immutable original v6.40 output. **All five lead TP/FP/FN/TN and five-day RMSE recompute the original yearly confusion and aggregate temperature scores.**
- Define truth-qualified mask `T` by strict TAS>P95 and ≥3-day contiguous truth exceedance streak **within** each five-day launch. Define predicted-qualified mask `Q` analogously.
- For each unit where `T=true` and `Q=false`, split exhaustively:
  - **A (local nonexceedance):** forecast TAS ≤ P95 on the same target day.
  - **B (run-break false negative):** forecast TAS > P95 on that target day, but its longest uninterrupted **within-launch** predicted hot streak containing that lead has length **1 or 2**. Compute lengths 1 and 2 separately.
- Every original FNO FN must satisfy `FN == A+B` and `B == B_length1+B_length2`; check separately for each model, source year and lead.
- Reconcile the same split inside each observed-event margin bin **[0,0.5), [0.5,1), [1,2), [2,∞) K**, preventing temperature-bin reclassification artifacts.
- Output **600 GCM × seed × epoch × year × lead rows**, `v646_source_verified_600_lead_FN_decomposition.json` and `v646_600_per_year_arm_lead_FN_partition.csv`.

Source program: `scripts/evaluate_cmip6_v646_event_fn_partition.py`, tests `tests/test_cmip6_v646_event_fn_partition.py`, and [GitHub v6.46 CI run #48388303538](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48388303538).

## Science and uncertainty

This is *not* an independent 1970s replication, an uninspected calendar holdout, a prospective 2060s SSP test, or an experiment that changes model parameters. All 2005–2014 Historical target data have been previously inspected. Overlapping launch windows, spatial units and shared model years cannot be treated as independent samples. Six FNO configurations per GCM are fixed arms, not six independently sampled GCMs. Disjoint miss classification may help diagnose whether an event fails by **single-day forecast level** or by **forecast streak continuity conditional on single-day exceedance**; it does not establish which causes all differences in downstream risk or forecasting utility. No pretest claims on the proportions of A/B are permissible until original CI completes.

## Next after source CI

Audit and summarize A/FN, B/FN, run1/B and run2/B by GCM/lead/seed/epoch and observed event-P95 margin, with calendar-year paired uncertainty and persistent-source hashing. Only after that pass, add cautiously worded Supplementary Results to the Historical-first manuscript while preserving distinct original 1970s results.
