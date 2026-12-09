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

The workflow prints authentic values into CI logs only **after** all original-source consistency gates pass. It also publishes the tables as an archive artifact. No numerical result or pass should be claimed before that run succeeds.

## Interpretation

This is a sensitivity analysis of **new v6.39 models** (three seeds × two fixed epoch budgets), trained on 1980–2004 Historical and evaluated in **already inspected 2005–2014 Historical**, under the original 1980–2004 train-only monthly P95 event rule. It is **not** a repeat of the original v6.26 seed11 two-epoch 1970s Historical test: the GCM names are shared, but the years and separately fitted checkpoints differ. A robust Recall sign in this new cohort would be evidence of within-source training-run robustness **in the particular exposed Historical protocol**, not independent 2060s climate-shift generalization or universality of FNO weakness. The results must not be pooled with v6.27 original 1970s bootstrap CIs.

The original AWI/BCC/CAMS older source equivalence remains **81/84**, uncorrected; the v6.29 prospective SSP source-access gate remains **blocked**.

## Next science decision

Upon v6.41 CI success, report the actual twelve numeric Recall differences and six epoch contrasts, then assess whether differences are dominated by source GCM, seed, or training budget. Do not optimize or reselect seed/epoch on these already inspected target labels. Follow up with a separately predeclared calendar-time robust experiment if new independent source data become available.
