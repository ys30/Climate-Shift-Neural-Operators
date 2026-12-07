# E1 v6.21 — Source-only Historical 1960–1979 calibration feasibility audit

## Why a new source period is needed

The source-verified [v6.20 CI #47935182295](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47935182295) established original two-GCM frozen FNO event-day Recall/FPR/Precision sensitivity to five **fixed** forecast-temperature offsets; there is no calibrated or selected model offset. The original v6.19 five-point grid does not show an offset that both restores Persistence Recall and maintains Persistence FPR. This is **retrospective Historical evidence**, not a blinded independent test or SSP generalization.

The models were trained on Historical **1980–2004** JJA. Historical **2005–2014** has been repeatedly inspected and is not an eligible new independent calibration-and-test cohort. The next stage should first establish availability of a **disjoint Historical source window** without inspecting its temperature target values.

## Exactly defined candidate source-only v6.21 gate

- Candidate Historical calibration years: **1960–1979**, 20 summers per GCM, before 1980–2004 FNO training. Because this precedes the training period, **possible climatic nonstationarity is explicitly recognized**; calendar feasibility does not imply stability of an operating-point calibration.
- Original GCM members: CESM2 r10i1p1f1 gn and CNRM-CM6-1 r1i1p1f2 gr. Reuse archived v6.03 original Zarr consolidated metadata-only JSON, v6.04 native Historical daily coordinate-only JSON, v6.11 complete 1980–2014 Historical JJA source QC, v6.13 original fixed model results and source-verified v6.20 offset analysis. Require original SHA256 linkages.
- Read **only existing JSON source evidence**, not original compressed Zarr temperature arrays. Verify each member's native calendar, original first/last time coordinate, daily spacing flag, metadata SHA, and original native `tas` time length. Validate that all 20 requested summers have original native day indices from June 1 to September 1, allowing exactly **92 summer dates** and the terminal endpoint for one-to-five-day JJA forecasting.
- Verify all candidate 1960–1979 years are disjoint from 1980–2004 training and previously examined 2005–2014 validation; do not reassign training/validation years. No FNO training, no threshold fitting, no offset selection and **zero Historical or future SSP TAS reads** in v6.21.
- Produce 40 GCM × year metadata-only coverage rows plus immutable source SHA manifest. **Even a successful v6.21 would not prove** that 1960–1979 original compressed TAS chunks can be downloaded or that all cell values are finite and physically plausible; those require separate source-authorized subsequent validation.

Scientific caveat: older Historical calibration relative to a later-trained FNO model could produce a temporal distribution shift. Also, selecting the calibration decade after inspecting 2005–2014 outcomes makes any subsequent claim of prospective, predeclared *blind* skill inappropriate unless tested on a genuinely untouched external validation source.

## Implementation

- `scripts/audit_cmip6_v621_pre1980_historical_calibration_calendar_feasibility.py`
- `tests/test_cmip6_v621_pre1980_historical_calendar_feasibility.py`
- `.github/workflows/e1-cmip6-v621-pre1980-Historical-calibration-calendar.yml`

Original [v6.21 workflow #47935829104](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47935829104) was queued when this protocol was written. Do not claim source calendar eligibility or original TAS coverage until the original CI and output artifact are checked.
