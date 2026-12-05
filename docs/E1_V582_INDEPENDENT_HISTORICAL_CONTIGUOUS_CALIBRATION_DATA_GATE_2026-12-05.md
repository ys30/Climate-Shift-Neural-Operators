# v5.82 — Independent contiguous Historical data gate before any FNO forecast calibration

**Status as implemented:** Source-gated native-calendar coverage validator and synthetic tests are committed; [v5.82 synthetic-data CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v582-independent-historical-daily-preflight-tests.yml) has been triggered. **No new real Historical source archive has yet been exported and verified by v5.82, and no model calibration result exists.** [v5.81 leave-one-GCM-out SSP-source transfer](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494929077) is a separate task and was queued at last inspection. [v5.80 joint original source audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494034811) has **succeeded**.

## Why the existing Historical validation is not suitable

The original AWI/BCC/CAMS model training uses sparse **1980–2004** Historical daily origin-target samples. Original **2005–2014** Historical validation includes only **two sparse source days per month**, and the same cohort already participated in model checkpoint selection. Therefore it cannot safely be recycled as a **new, independent** held-out assessment of five-day continuous heat-event forecasting, or to tune correction parameters and claim independent validation using the same outcomes.

## Proposed separate testable Historical source blocks

A predeclared **backward-in-time** candidate design reserves:

- **1960–1969** Historical native TAS daily series for model-output correction-parameter fitting only.
- **1970–1979** Historical native TAS daily series for untouched within-Historical validation of that chosen correction rule.
- **1980–2004** original frozen training years, never included in either new block.
- **2005–2014** original checkpoint-selection years, never included in either new block.
- **2040/2050 SSP** source cases previously explored, never used for calibration, parameter selection or additional development decisions.

**Limitations:** 1960–1979 are **earlier than** the 1980–2014 frozen model training/selection period. A calibration procedure fit before model training may face a historical climate-baseline mismatch. A 1970s holdout is **not** prospective chronological evaluation of future warming, and 2040/2050 have already been examined during research development. Even successful separation within Historical would **not** make the existing 2040/2050 cases an untouched final test. New GCM members, later SSP periods, geographic regions or freshly predeclared future cohorts will be required for strong independent future generalization claims.

## Source-native contiguous daily coverage gates

The independently runnable [v5.82 validator](../scripts/audit_cmip6_v582_independent_historical_daily_windows.py) does **not** download source data or train models. It requires future real source exports in two NPZ files per GCM with exact fields:

`native_dates` (full YYYY-MM-DD sequence), `daily_TAS_K` (full native `[day,lat,lon]` Kelvin fields), `latitude_degrees`, `longitude_east_degrees`, `source_id`.

It separately requires a source provenance JSON with original GCM identity, original member/grid, native calendar, immutable catalog SHA256 and verified **Historical daily TAS-only** source-store identity. It refuses:
- any SSP, different GCM, member/grid, wrongly labelled source or missing source provenance;
- missing/duplicated/out-of-order/invalid-native-calendar dates, including leap-day misinterpretation;
- incomplete daily source coverage, non-finite/implausible Kelvin temperatures, wrong grid or inconsistent latitude;
- overlap with original 1980–2004 training and 2005–2014 checkpoint-selection years;
- overwriting an existing audit manifest.

For AWI, the expected source calendar is **proleptic Gregorian**, with **3653 calibration source days** in 1960–1969 and **3652 untouched validation days** in 1970–1979. For BCC and CAMS, the initial native-calendar contract is **noleap/365-day**, with **3650 source days per decade**. The historical native calendar must be verified in original source metadata; if a model's original source calendar differs, the tool must fail rather than silently coerce.

The resulting JSON records file SHA256, native calendar, source identity, target days and the explicit facts that **no forecast was evaluated**, **no correction fit was performed** and **no future SSP outcomes were read**.

## Required next stages before scientific calibration claims

1. Independently export and source-gate the two **full daily Historical native** periods for each GCM. The existing sparse NPZ files are not substitutes. Verify complete source provenance and immutable checkpoint identities.
2. Run original frozen FNO autoregression on the 1960–1969 correction-fit candidate only, with a strictly separated 1970–1979 validation source. Five-day forecasts require a five-day historical lead-in for each evaluation window. Avoid boundary event leakage and document the year/day handling.
3. Predefine a loss/decision objective jointly assessing temperature RMSE, event Recall, FPR, CSI and original continuous-event full omission. Fit correction parameters **only** on the calibration block; freeze them before assessing held-out Historical validation.
4. Test in a *new* untouched independent source GCM/time/region not already explored in earlier SSP selection. Report uncertainty clustered at GCM level, not pseudo-independent pixel-days. No claim of causality absent an isolated design.
5. **Keep the separate older strict 84-record source equivalence check at 81/84 FAILED** until that issue is independently resolved.

## Reproduction

- [Native Gregorian and noleap Historical data gate source](../scripts/audit_cmip6_v582_independent_historical_daily_windows.py)
- [Synthetic calendar/leakage regression tests](../tests/test_cmip6_v582_independent_historical_daily_windows.py)
- [Synthetic-data-only CI](../.github/workflows/e1-cmip6-v582-independent-historical-daily-preflight-tests.yml)
- [v5.81 SSP-source leave-one-GCM-out protocol](E1_V581_LEAVE_ONE_GCM_OUT_FIXED_FNO_POLICY_TRANSFER_2026-12-05.md)
