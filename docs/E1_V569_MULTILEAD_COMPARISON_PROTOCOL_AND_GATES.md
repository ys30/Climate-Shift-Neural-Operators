# E1 v5.69 — True 1-, 3-, and 5-day lead-time comparison protocol

**Prerequisite of a valid comparison:** E1 v5.68 has successfully established that frozen FNO and Persistence both originally make *one-step-ahead* forecasts, using day-t native TAS to predict day t+1. Exact source-array checks across 12 native summer windows found 633,600 equal lagged temperature values in CI run [#47037307119](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47037307119). The three-day extreme-event *duration* in earlier research is **not** a three-day forecast lead.

## Aim

Test whether the original one-step frozen FNO's deficit relative to Persistence changes as **true advance forecast horizons** grow from 1 to 3 and 5 native days, using identical initial-information timing and identical verification target dates for each method. Do not reuse previously computed full-summer one-day event rates as purported three-day skill.

## Phase 1: horizon-matched Persistence (implemented)

Source original daily archives, one immutable sequence of 92 native TAS days per GCM/year/SSP case: 1 June through 31 August. Fix all target dates to **6 June–31 August** inclusive (**87 days**), for all leads.

For a target day t and desired lead h, Persistence is `T_hat_P(t|t-h) = T(t-h)`, where `h ∈ {1,3,5}`. The evaluation uses exactly the same target `T(t)` on exactly the same 87 dates at each lead. For h=5, the first source observation is June 1; for h=1, the first source observation is June 5. No intermediate future observations are supplied to a forecast after its origin.

The existing [standalone executable reference code](../scripts/analyze_cmip6_v569_multilead_persistence_reference.py) creates:

- 36 condition-level records (3 GCMs × 4 year/SSP conditions × 3 leads), source hashed;
- 9 GCM-level descriptive summaries of Recall, FPR, MAE, RMSE and bias (three GCMs × three leads);
- independently checked source-tensor one-day lags and a manifest explicitly setting `fno_rollout_completed=false`.

The [source-backed GitHub Actions workflow](../.github/workflows/e1-cmip6-v569-common-target-multilead-persistence.yml) downloads original AWI/BCC/CAMS archives and runs synthetic and source-based tests before publishing numeric findings. **Do not report successful new lead results until this workflow completes.**

For every horizon, event-day truth and prediction masks are derived on the same 87-day *target* evaluation window using original monthly-local Historical P95 and ≥3-day consecutive qualification. This means a target near June 6 or August 31 can be window-censored; it is intentionally consistent across horizons. Do not splice historical values outside the target mask.

## Phase 2: genuine frozen FNO autonomous rollout (not yet run)

For each original source GCM, original 1×/4× model and frozen seed, restore the original Historical-only checkpoint `f_θ` (the archived architecture is FNO2d, width 8, modes_y/modes_x 4, depth 2) and the original frozen Historical normalization. For each target day t and desired horizon h:

1. Set `state_0 = T(t-h)`: original GCM simulated daily-mean TAS available **at the forecast origin only**.
2. Iterate `state_k = inverse_standardize(f_θ(standardize(state_(k-1))))` for `k = 1, …, h`. Use identical original GCM-native mask, grid and frozen weights, no new learning and no future truth injection.
3. Record **only `state_h`** as `T_hat_FNO(t|t-h)`. Internal states `state_1,...,state_(h-1)` must come exclusively from recursive model predictions, not true `T(t-h+1)`, etc.
4. Evaluate against the **same reference `T(t)` and fixed Historical P95** as Persistence for precisely the June 6–August 31 dates.

Do not roll out using a successive sequence of teacher-forced original one-day FNO forecasts: those consume new true inputs each day and do **not** represent h-day advance skill.

For the 1-day phase-2 pilot, independently reproduce the 87-day subset of archived frozen one-step FNO predictions under the exact test-day subset. This checks checkpoint and normalization restoration before any autoregressive extrapolation. The original **81/84 full 91-day strict source equivalence remains failed** and cannot be relabeled as a pass by restricting to 87 days.

### Required phase-2 scientific gates

- Check original immutable checkpoint SHA256 and native TAS file SHA256; no future SSP fitting, no changing the Historical monthly-local P95.
- Check 1-day pilot against frozen 87-day subset, with exact/mismatch diagnostics by GCM/condition/seed; if historical AWI mismatches persist, report separately.
- Check output shape, numerical finiteness, units K, original native grid and source/target calendar correspondence.
- The same 87 target days, identical source day t-h for FNO/Persistence for any fixed horizon and verification against `T(t)`.
- No teacher forcing or future target leakage in intermediate recursive forecast states.
- Keep model contrasts paired by original GCM/year/SSP and descriptive with **n=3 independent GCMs**, never using 12 related scenarios or pixels as independent replication.
- Retain RMSE/MAE/bias and true native event-day Recall, Precision and FPR, plus coverage and episode continuity where supported.
- Add stable artifact export, row-level provenance and independent tests; do not report uncertainty intervals from pseudo-independent cells.

### Known limitations

One-step training does not guarantee recursive multistep stability. The 87-day common window differs from the earlier 91-day benchmark; therefore numbers are **not expected to match the previous 91-day 0 K tables exactly**. This is not an observed real-world heat-alert experiment; it uses simulated CMIP6 daily-mean TAS. Multi-day lead forecasting may entail evaluation boundary censoring and different climate-model temporal autocorrelations. The independent GCM sample is only three.

## How to frame the paper

If both phases complete: *"At a common 87-day verification window, we compared autoregressive frozen FNO and Persistence at fixed 1-, 3- and 5-day lead times, with matched forecast origins and no teacher forcing."*

**Not yet supported:** "*FNO recovers the Persistence deficit at three days*", "*3-day advance heatwave warning performance*", any horizon dependence of FNO before completing its source-backed rollout, or a claim that fixed forecast-temperature perturbations represent physical climate warming.

**Related original evidence:** [One-step parity](E1_V568_PERSISTENCE_FNO_LEAD_TIME_INFORMATION_PARITY_2026-12-02.md); [zero-offset original Persistence/FNO comparison](E1_V568_CI_VERIFIED_PERSISTENCE_FNO_BASELINE_2026-12-02.md); [full working paper](../manuscript/CLIMATE_SHIFT_FNO_FULL_MANUSCRIPT_WORKING_DRAFT_2026-12-02.md). Exact cross-version source equivalence remains **81/84 failed**.
