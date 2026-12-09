# E1 v6.41 — Authenticated twelve-arm Historical seed × epoch event-recall replay (2026-12-09)

## Immutable inputs

Original [v6.39 trained checkpoints and source manifests](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48383106380) and [v6.40 actual twelve-arm five-day Historical scoring](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48384057086) have both **succeeded**. The original v6.40 JSON artifact ID is **16325636809**. The new v6.41 action [run #48385091637](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385091637) downloads the actual v6.40 source artifact and does not repeat training or read TAS arrays.

## Exact replay and failure gates

The source analysis `scripts/audit_cmip6_v641_multiseed_historical_fiveday.py` checks the original v6.40 freeze status, zero 1970s/SSP future data access, 0 K fixed offset, previously inspected 2005–2014 cohort, exactly **12 unique GCM × seed × epoch configurations** and **120 source-year rows**. It checks source checkpoint SHA fingerprints for all arms and recomputes pooled TP/FP/FN/TN, Recall, Precision and FPR from original year-level confusion counts; it does not average annual percentages. For each source-GCM/year, it demands the **same complete Persistence TP/FP/FN/TN and same observed-event denominator** across all six FNO arms; this is essential for matched comparisons.

The outputs, once CI passes, are:
- `v641_replayed_12_arm_metrics.csv`: model-specific source means, frozen Persistence rates, FNO-minus-Persistence Recall points, and counts of individual summers with lower/higher Recall.
- `v641_within_seed_epoch_budget_contrasts.csv`: six directly paired 6-epoch minus 2-epoch FNO Recall, FPR and relative-gap differences.
- `v641_GCM_epoch_seed_ranges.csv`: for each GCM and epoch budget, three-seed minimum, maximum and mean FNO-minus-Persistence Recall point differences, and number of seeds above/below Persistence.
- `v641_original_12arm_Historical_seed_budget_replay.json`: raw v6.40 archived SHA256 and all reconstructed metrics.

The workflow prints authentic values into CI logs only **after** all original-source consistency gates pass. It also publishes the tables as an archive artifact. The original v6.41 source replay CI has now passed; verified numerical results are recorded below.

## Verified numerical results (CI run #48385091637 SUCCESS)

The original v6.40 source SHA256 was **`4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d`**. The workflow independently recomputed all 120 archived year-level confusion matrices and passed its source/denominator integrity checks. The result below is **2005–2014 Historical**, not the separate 1970s source.

**GCM-specific frozen Persistence:** CESM2 Recall **60.3722%**, FPR **8.1587%**; CNRM-CM6-1 Recall **54.4934%**, FPR **6.5630%**.

| GCM | Seed | Epochs | FNO Recall % | Persistence Recall % | Difference pp | FNO FPR % | Persistence FPR % | Years FNO lower / 10 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CESM2 | 11 | 2 | 46.8584 | 60.3722 | −13.5138 | 6.2576 | 8.1587 | 10 |
| CESM2 | 11 | 6 | 45.5139 | 60.3722 | −14.8583 | 4.7517 | 8.1587 | 10 |
| CESM2 | 23 | 2 | 42.2506 | 60.3722 | −18.1216 | 4.6143 | 8.1587 | 10 |
| CESM2 | 23 | 6 | 39.2125 | 60.3722 | −21.1597 | 4.0384 | 8.1587 | 10 |
| CESM2 | 37 | 2 | 40.3189 | 60.3722 | −20.0533 | 5.8273 | 8.1587 | 10 |
| CESM2 | 37 | 6 | 47.9037 | 60.3722 | −12.4685 | 6.5625 | 8.1587 | 10 |
| CNRM-CM6-1 | 11 | 2 | 37.9385 | 54.4934 | −16.5549 | 3.9316 | 6.5630 | 10 |
| CNRM-CM6-1 | 11 | 6 | 41.2207 | 54.4934 | −13.2727 | 3.6792 | 6.5630 | 10 |
| CNRM-CM6-1 | 23 | 2 | 38.2629 | 54.4934 | −16.2305 | 4.0738 | 6.5630 | 10 |
| CNRM-CM6-1 | 23 | 6 | 38.5568 | 54.4934 | −15.9366 | 3.4768 | 6.5630 | 10 |
| CNRM-CM6-1 | 37 | 2 | 34.4579 | 54.4934 | −20.0355 | 4.1711 | 6.5630 | 10 |
| CNRM-CM6-1 | 37 | 6 | 38.9280 | 54.4934 | −15.5655 | 4.0672 | 6.5630 | 10 |

**All 12/12 configurations have lower pooled FNO Recall and lower pooled FNO FPR than matched Persistence.** Every one of the 120 source-year/arm comparisons has lower FNO Recall, though these are highly dependent observations and **not 120 independent studies**. Increasing epochs from 2 to 6 does **not** uniformly increase Recall; the direction is seed/GCM dependent. In CESM2 seed 11 and seed 23 the FNO Recall falls with additional epochs, whereas CESM2 seed 37 and all three CNRM seeds show higher Recall at six epochs. These are descriptive training sensitivity observations without new bootstrap CIs or cross-GCM inference.

[Passed run #48385091637](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385091637), with the source-verification replay and exported CSV/JSON artifact. Original v6.40 source archive: [run #48384057086](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48384057086).

## Interpretation

This is a sensitivity analysis of **new v6.39 models** (three seeds × two fixed epoch budgets), trained on 1980–2004 Historical and evaluated in **already inspected 2005–2014 Historical**, under the original 1980–2004 train-only monthly P95 event rule. It is **not** a repeat of the original v6.26 seed11 two-epoch 1970s Historical test: the GCM names are shared, but the years and separately fitted checkpoints differ. A robust Recall sign in this new cohort would be evidence of within-source training-run robustness **in the particular exposed Historical protocol**, not independent 2060s climate-shift generalization or universality of FNO weakness. The results must not be pooled with v6.27 original 1970s bootstrap CIs.

The original AWI/BCC/CAMS older source equivalence remains **81/84**, uncorrected; the v6.29 prospective SSP source-access gate remains **blocked**.

## Next science decision

Upon v6.41 CI success, report the actual twelve numeric Recall differences and six epoch contrasts, then assess whether differences are dominated by source GCM, seed, or training budget. Do not optimize or reselect seed/epoch on these already inspected target labels. Follow up with a separately predeclared calendar-time robust experiment if new independent source data become available.
