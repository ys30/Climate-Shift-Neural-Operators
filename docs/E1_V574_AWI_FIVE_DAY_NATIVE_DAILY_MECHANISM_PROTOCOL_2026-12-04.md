# v5.74 — AWI lead-5 daily temperature-error and persistent event-mechanism pilot

**Source-experimental design recorded 2026-12-04. Status:** [Original source-backed CI run #47435134365](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435134365) is queued at initial documentation; numeric mechanism observations must not be cited until its full dataset and provenance artifact pass source verification. This is **one GCM**, not a three-GCM event-mechanism finding. Original v5.65↔v5.68 strict 84-row source equivalence remains **FAILED (81/84)**.

## Why the new analysis is needed

Independent [v5.72 three-source multilead synthesis #47222570086](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47222570086) and [v5.73 RMSE–event fidelity diagnostics #47225706398](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47225706398) passed CI. At the same 87 target days across 1/3/5 lead times, 32 of 36 correlated GCM×year/SSP×lead conditions showed **lower FNO4× RMSE but worse persistent-event Recall** than Persistence. This is a descriptive metric discordance, not a causal explanation.

To test concrete candidate mechanisms, restore original frozen AWI Historical-only 1×/4× FNO checkpoints, native TAS and monthly Historical P95, and re-create independent **lead-5** predictions for all four AWI 2040/2050×SSP245/585 cases without teacher forcing. As a hard source integrity gate, all **24 one-step checkpoint replay checks** must agree with the source-archived original predictions within the previously specified 0.001 K tolerance. No SSP refitting or new threshold selection is permitted.

## Test-time data and exact diagnostics

For each of 87 target days **June 6–August 31**, the model receives native simulated TAS exactly **five days earlier** as origin. Recursive FNO predictions never use the intermediate true temperatures. Reference simulated temperatures are used only after generation for retrospective validation.

The new executable [`scripts/analyze_cmip6_v574_awi_daily_error_mechanisms.py`](../scripts/analyze_cmip6_v574_awi_daily_error_mechanisms.py) records 28 score/diagnostic rows (four future conditions × one Persistence + six frozen FNO models). For both true and predicted 87-day TAS fields, calculate:

1. **Signed temperature bias conditional on true daily P95 exceedance**: mean `forecast − truth` on source days above original Historical cell-month local P95. This probes tail-temperature under/overprediction more specifically than overall RMSE.
2. **Signed bias on true days within ±1 K of P95**, with a fixed, predeclared 1 K band. This probes threshold-adjacent errors, including crossing sensitivity. Not chosen by future data.
3. **Daily true-hot miss fraction** among true daily-P95 exceedance area-days, and **false-hot fraction** among true non-exceedance area-days. These are *daily* threshold classifications, not the 3-day-qualified event Recall/FPR; report separately.
4. **Average per-cell temporal temperature standard deviation ratio** (forecast/reference) over exactly the 87 days. This is a descriptive indicator of temporal variability damping or amplification, not proof of causal damping.
5. **Three-day-qualified event-day Recall/FPR**, computed retrospectively from the same 87-target-day masks, alongside original temperature RMSE, MAE and bias; original area-weighted TP/FP/FN/TN metrics must agree with the daily classification diagnostic.
6. **Source SHA256 for each original future condition and all Historical-frozen model checkpoints**, fixed time horizon, and full source-case/seed inventory. The artifact must explicitly declare `causal_mechanism_established=false`.

The experiment *does not* yet export all daily recursive forecast tensors for subsequent recalculation, nor does it isolate spatial displacement, episode run-length failure, climate signal change or a mechanistic counterfactual. A one-GCM association between e.g. forecast variance damping and event misses would still require additional validation in BCC and CAMS.

## Acceptance gates and scientific scope

- Original source reader parity: native 91-day source fields with 90 adjacent equality checks; four AWI source cases; exactly 87 common targets.
- Historical SHA-verified frozen checkpoints are restored. 24 one-day FNO replay checks must all pass original 1mK tolerance.
- Six original FNO arms + Persistence per future case; no teacher forcing in five recursive FNO steps.
- Precisely **28 row-level diagnostics** and **3 AWI model-level descriptive means**.
- Explicit independent GCM replication **n=1** for this mechanism pilot; four correlated year/SSP samples do not increase n.
- No conclusions on the sign or size of P95-adjacent bias, event-conditioned signed error or temporal-spread ratio **before** real CI output.
- Do not conflate daily P95 classifications with three-day-qualified extreme-event days.
- Strict older source-equivalence audit remains **81/84 failed**, regardless of this independent workflow's outcome.

## Supporting evidence

- [Source-native original AWI/BCC/CAMS 1/3/5-day paper extension](E1_V572_THREE_GCM_TRUE_MULTILEAD_FNO_HETEROGENEITY_2026-12-03.md).
- [v5.73 RMSE versus persistent-event fidelity](E1_V573_THREE_GCM_RMSE_EVENT_RECALL_DISCORDANCE_2026-12-03.md).
- [v5.74 daily error diagnostic source](../scripts/analyze_cmip6_v574_awi_daily_error_mechanisms.py).
- [v5.74 independent source-CI workflow](../.github/workflows/e1-cmip6-v574-awi-five-day-daily-error-mechanism.yml).
