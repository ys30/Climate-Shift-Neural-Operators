# E1 v5.70 — Four-condition AWI frozen-FNO recursive experiment

**Status updated 2026-12-03:** [source-backed Actions run #47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386) has **SUCCEEDED**, its artifact **15761197486** was inspected, and the full 84-record input and 9-row source means were verified. The complete numeric findings and evidence limits are now documented in the [v5.70 CI-verified results](E1_V570_CI_VERIFIED_AWI_FOUR_CONDITION_RECURSIVE_RESULTS_2026-12-03.md). Four conditions remain **one independent GCM**, and the historical 81/84 strict replay issue is unchanged.

## Design

This experiment expands the previous **AWI 2040 SSP245 single-case** successful pilot to all four original AWI conditions: **2040/2050 × SSP245/SSP585**. It retains exactly the original frozen Historical-only FNO model checkpoints, two weights (1×, 4×), seeds (11, 22, 33), and native daily-mean TAS. At each of 87 common evaluation target days, each lead (h\in\{1,3,5\}) starts with the actual source-day TAS at time t−h. Persistence forwards that field unchanged. FNO performs h recursive one-day model steps **using only its own forecast as each subsequent input, without teacher forcing**. Each forecast is judged against the identical observed/simulated CMIP6 target at t.

The 87-day verification window (June 6–August 31) permits a valid common set of target dates across all lead times. Persistent extreme events are **retrospectively** defined as days belonging to at least a 3-day contiguous run above the original cell-month Historical P95; the run duration is **not** the same as the forecast lead.

The full condition-level export should include **84 rows**: 4 conditions × 3 leads × (6 FNO weight/seed arms + 1 Persistence), along with 9 AWI-level descriptive means (3 leads × 3 model choices) and 6 weight–Persistence contrasts. Four repeated conditions do **not** constitute four independent GCM members. Independent GCM count remains **1** for this expanded experiment, pending BCC and CAMS rollout.

## Failure-closed quality assurance

- Original AWI 18 frozen Historical-trained SHA-verified checkpoints and derived original Historical training data are restored (or independently regenerated and SHA-checked if an earlier Artifact expired).
- Archived AWI original native 91-day forecasts from [source exporter #46744129282](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46744129282) must include all four scenarios and all six FNO weight/seed arms.
- Persistence lag identity `X[1:] == Y[:-1]` must hold exactly for each source condition.
- Each original one-day FNO frozen-model reproduction is compared with archived forecasts, for **24** condition/weight/seed comparisons, with the already-predeclared maximum absolute difference tolerance of 0.001 K. Preserve max actual difference and checkpoint SHA in provenance.
- All target days are common to the three leads; source input originates exactly h days earlier, with **zero teacher forcing after origin**.
- Scores report Recall, FPR, Precision, RMSE, MAE and signed bias; do not report only higher Recall without its potential false-alarm cost.
- No Historical threshold refitting, no SSP training, no per-condition lead-specific model tuning, no new confidence intervals from correlated days/pixels.
- **Original 84-row v5.65↔v5.68 strict source equivalence remains 81/84, FAILED.** A distinct successful v5.70 rollout would not reverse that historical audit.

## Claim boundaries

Until all four source conditions have passed and the original per-seed 87-day metrics verified, the only supported multistep FNO finding remains the earlier **single AWI 2040 SSP245** pilot. Even after this expanded AWI run succeeds, it is one independent GCM member and cannot establish three-GCM FNO behavior. The correct next scientific step after validation is to implement the same frozen-checkpoint protocol for BCC and CAMS and compare model-by-lead behavior across **three distinct GCMs**.

## Execution files

- [Four-condition AWI recursive source experiment](../scripts/run_cmip6_v570_awi_all_four_recursive_fno.py)
- [Original-checkpoint and source-backed CI workflow](../.github/workflows/e1-cmip6-v570-awi-four-case-recursive-fno.yml)
- [Earlier one-condition pilot and verified numeric outcomes](E1_V569_CI_VERIFIED_MULTILEAD_PERSISTENCE_AND_AWI_FNO_PILOT_2026-12-03.md)
