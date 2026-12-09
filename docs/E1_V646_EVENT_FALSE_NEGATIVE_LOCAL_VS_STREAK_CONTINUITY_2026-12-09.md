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

## Verified actual results (completed source-locked v6.46 CI)

The original [v6.46 600 lead/source inference run #48388303538](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48388303538) and independent [source-count replay and calendar-year paired bootstrap #48388731798](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48388731798) both **SUCCEEDED**. The original 600-lead source artifact is #16328185130, `e1-v646-original-600-Historical-FN-below-vs-short-run-NO-SSP`.

Exactly **12/12 configurations** reproduced the original source FN counts and partitioned all misses, including the P95 margin sub-bins. Between **91.41%–92.52%** of CESM2 event FNs and **92.73%–93.52%** of CNRM-CM6-1 FNs were *same-day forecast TAS at or below P95*. Conversely, only **7.48%–8.59%** of CESM2 FNs and **6.48%–7.27%** of CNRM-CM6-1 FNs were *same-day forecast TAS strictly above P95, but predicted hot streak length 1 or 2*.

Example source-checkpoint breakdown:

| GCM, seed, epochs | Original FNO FN | Same-day TAS ≤ P95 | Same-day TAS > P95 but 1–2 day streak | Run-break fraction |
|---|---:|---:|---:|---:|
| CESM2, 11, 2 | 131,417 | 121,025 | 10,392 | 7.9077% |
| CESM2, 11, 6 | 134,742 | 124,667 | 10,075 | 7.4773% |
| CNRM-CM6-1, 11, 2 | 65,046 | 60,832 | 4,214 | 6.4785% |
| CNRM-CM6-1, 11, 6 | 61,606 | 57,524 | 4,082 | 6.6260% |

The independent source replay also exported `S12_12arm_FN_decomposition.csv`, `S13_60armlead_FN_decomposition.csv`, `S14_48armmargin_FN_decomposition.csv` and an original-source SHA-fingerprinted summary JSON with 10,000 year-paired descriptive bootstrap intervals. The Historical-first manuscript now includes an explicit v6.46 Supplementary Results subsection, while retaining the original 1970s study as the primary cohort.

**Scientific correction:** Preliminary concern that FNO missed many hot-event days primarily because its *forecast exceeded P95 on the missed day but the predicted run was too short* is **not supported as the dominant mechanism** in this experiment. The proximal reason is mostly the forecast temperature being at/below P95 at the missed day. This does **not** establish that the network is generally too cold or smoother; predicted warming relative to P95 and signed bias conditional on truth-positive days need direct independent assessment.

## Science and uncertainty

This is *not* an independent 1970s replication, an uninspected calendar holdout, a prospective 2060s SSP test, or an experiment that changes model parameters. All 2005–2014 Historical target data have been previously inspected. Overlapping launch windows, spatial units and shared model years cannot be treated as independent samples. Six FNO configurations per GCM are fixed arms, not six independently sampled GCMs. Disjoint miss classification may help diagnose whether an event fails by **single-day forecast level** or by **forecast streak continuity conditional on single-day exceedance**; it does not establish which causes all differences in downstream risk or forecasting utility. No pretest claims on the proportions of A/B are permissible until original CI completes.

## Next after source CI

Audit and summarize A/FN, B/FN, run1/B and run2/B by GCM/lead/seed/epoch and observed event-P95 margin, with calendar-year paired uncertainty and persistent-source hashing. Only after that pass, add cautiously worded Supplementary Results to the Historical-first manuscript while preserving distinct original 1970s results.
