# E1 v6.24 — Original frozen FNO early Historical 1960s-only fixed-offset event exploration

## Prerequisites independently verified

[v6.23 source-locked four-period split #47948998022](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47948998022) **SUCCESS**, original archived artifact **16118600886**. Source-authenticated native Historical 1960–1979 TAS fields were quality-checked in [v6.22 #47940017940](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47940017940). The 1960s candidate calibration block and 1970s reserved *internal early-Historical assessment* block are fixed, separate from original FNO train years 1980–2004 and previously inspected 2005–2014 Historical validation. Earlier 2005–2014 event curves were post hoc and cannot be the source of a prospective calibration/validation inference.

## Precisely scoped v6.24 real Historical data experiment

- Load **only** the original 1960–1969 daily Historical source temperature chunks in this run, 10 complete summers for each of CESM2 r10i1p1f1 gn and CNRM-CM6-1 r1i1p1f2 gr. Re-authenticate per original compressed chunk SHA256 against the completed v6.22 audit for each GCM/year, plus original v6.23 split SHA and archived v6.03/v6.04 source metadata.
- Load exactly the original two immutable v6.13 FNO checkpoint SHA256s, **trained 1980–2004 only**. The original 1980–2004 JJA **monthly coarse-grid-cell P95 arrays** are *reused unchanged from archived successful v6.17*; verify each June, July and August SHA256. Do **not** refit P95 on 1960s or 1970s temperatures.
- Replay **87 independent forecast starts per 1960s summer**, each with a five-day recursively predicted horizon, no teacher forcing; persistence uses the same original start/target dates. A threshold exceedance is **strictly greater than** the original training-era monthly coarse-grid P95. A qualified event requires >=3 consecutive exceeding target days **within the same five-day horizon**, no cross-launch joining.
- Compare **the same five predeclared forecast-only temperature shifts** `[-1.0, -0.5, 0, +0.5, +1.0] K`; apply the scalar shift only after recursion to original frozen FNO predictions, never to Persistence, truth, P95 or recursive intermediate states. Source-pin FNO/Persistence TP/FP/FN/TN and per-year descriptive 1–5-day RMSE.
- Expected 2 GCMs × 10 Historical 1960s summers × 5 offsets = **100 original calibration/exploration operating-point records**, with no fitted or selected offset. The reserved 1970–1979 original temperature arrays and FNO forecasts **must not** be accessed, evaluated, shown or selected during v6.24.
- **Zero SSP245/SSP585 TAS value reads** and **zero new FNO training**. This is early-period Historical extrapolation from a later-trained model, not future climate generalization, not prospective blinded skill, not a native-resolution heatwave assessment.
- After verifying source results, a *separate* experiment may define a calibration decision rule using **1960s only**, freeze the rule and selected parameter, **then** test it exactly once on the reserved 1970s cohort. The prior v6.19 2005–2014 five-offset inspection means the entire research sequence is exploratory; such a 1970s internal assessment is not a genuinely independent preregistered model development study.

## Implementation

- `scripts/evaluate_cmip6_v624_1960s_only_frozen_FNO_fixed_offsets.py`
- `tests/test_cmip6_v624_1960s_only_frozen_FNO_fixed_offsets.py`
- `.github/workflows/e1-cmip6-v624-1960s-frozen-FNO-offsets.yml`

[Original v6.24 CI #48112015067](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112015067) was **queued** at document creation. Report no 1960s event Recall/Precision/FPR or calibration result unless its real original source-authenticated artifact succeeds and is inspected.
