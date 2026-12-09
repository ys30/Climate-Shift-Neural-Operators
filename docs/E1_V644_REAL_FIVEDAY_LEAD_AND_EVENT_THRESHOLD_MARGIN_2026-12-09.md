# E1 v6.44 — Real five-day lead-resolved event omissions and threshold-margin diagnostics (2026-12-09)

## Scientific question and completed implementation

The successfully source-audited v6.43 experiment showed **lower pooled five-lead RMSE yet lower persistent-hot-event Recall** for all twelve CESM2/CNRM-CM6-1 seed × epoch arms on already-inspected Historical summers. The mechanism remained untested because its year-level original v6.40 JSON stored only RMSE **aggregated across all five leads**. v6.44 reopens **only SHA256-verified Historical 2005–2014 source TAS**, restores the twelve actual original v6.39 checkpoint files, and computes lead-resolved diagnostics without training, retuning or future SSP data.

Scripts: `scripts/evaluate_cmip6_v644_lead_event_miss_threshold.py`, tests `tests/test_cmip6_v644_lead_event_miss_threshold.py`, GitHub [v6.44 original historical lead-level workflow](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48386880675).

## Exact frozen study and all source guards

- **2 GCMs × 3 seeds × 2 epoch budgets × 10 Historical summers × 5 forecast leads = 600** source-identified lead rows.
- Two source GCMs: CESM2 and CNRM-CM6-1. Original training 1980–2004 Historical JJA. Evaluation only **2005–2014 Historical JJA**, previously inspected and not blind. **No 1970s or SSP future TAS is opened.**
- Both models forecast from the identical launch-day state; FNO recursively propagates its own output for leads 1–5, while Persistence copies that launch-day state for all five steps. Exactly **87 five-day launches/year**, never stitching event runs across launch origins.
- Event target is **a forecast-day/cell belonging to a strict > train-only monthly local P95 run lasting ≥3 consecutive days within one five-day launch**. Do **not** replace this target by isolated P95 exceedances. Every month's original v6.17 threshold array is validated against its original SHA256 fingerprint.
- For each lead/year/arm, record FNO and Persistence **TP, FP, FN, TN** and matching denominator, lead-specific RMSE and mean signed temperature error (prediction-minus-reference).
- For each **truth-positive qualified event day** compute its **temperature margin above the P95 threshold**, using the fixed bins **[0,0.5), [0.5,1), [1,2), [2,∞) K**. Count FNO and Persistence misses separately within each bin. Because the event definition involves three-day continuity, a truth-positive day can be missed even when a predictor's *own forecast temperature on that one day* exceeds P95. **This is descriptive stratification, not a demonstrated causal threshold mechanism.**
- Source authenticates v6.03/04 metadata chain, all original Historical year-chunk hashes against v6.11 and v6.40, v6.17 monthly threshold SHA values and all twelve v6.39 checkpoint hashes and provenance contracts.
- **Strongest gate:** independently reconstitute all original **120 v6.40 source GCM × seed × epoch × year confusion matrices and aggregated five-lead RMSE values** by summing the five newly scored lead rows. Each mismatch causes CI failure; no altered model, event rule or denominator is accepted.
- Output: `v644_source_verified_600_lead_event_miss_threshold.json` and `v644_per_year_arm_lead_event_miss_margin.csv`. The workflow logs will print GCM × lead (aggregated across six arm settings) Recall contrasts **only if all historical source and annual reconciliation checks pass**.

## Critical interpretive limits

The same launch/target can be represented in overlapping windows and across six models, so the 600 lead-level rows are **not 600 independent climate experiments**, and raw day/cell counts cannot supply valid independent uncertainty bounds. The **2005–2014 Historical** cohort was previously inspected, so this is an exploratory follow-up to the original 1970s Historical-primary study, **not** a new untouched holdout.

Lead-resolved diagnostics can establish **where in the recursive horizon** RMSE/Recall divergence occurs. The P95 margin analysis can describe **which observed event days** are more often missed. Neither automatically establishes a model smoothing mechanism: future causality analysis would need temporal variance/spectral controls, explicit regression or controlled perturbation and prospectively frozen evaluation. Performance relative to Persistence also remains a multiple-metric operating-point comparison rather than a universal architecture ranking.

**CI status:** this file records the submitted executable workflow, not a numerical result. Check run [#48386880675](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48386880675) and only cite values after it succeeds. If it fails, fix source-level assumptions instead of weakening source SHA or reconciliation requirements.

## Following scientific gate

After v6.44 succeeds: (i) audit all 600 original source rows, (ii) compute per-lead/threshold-margin summaries with **year-paired uncertainty and arm-dependence safeguards**, then (iii) append clearly separated Supplementary Results to the paper only when the new lead-specific evidence is validated.
