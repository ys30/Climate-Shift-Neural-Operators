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

## CI-verified final source-only result

The original [v6.21 GitHub Actions #47935829104](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47935829104) **SUCCEEDED**; archived artifact **16112816211** was downloaded and independently checked.

- **CESM2:** native **noleap** time calendar, original metadata first date 1850-01-01, original last time entry 2015-01-01; all **20/20 JJA calendar summers from 1960 through 1979** each contain **92 June–August days** and an additional September 1 terminal time endpoint. In 1960 source June 1 / September 1 indices are **40301 / 40393**, and in 1979 **47236 / 47328**.
- **CNRM-CM6-1:** native **Gregorian** calendar, original first date 1850-01-01, last 2014-12-31; all **20/20** requested Historical summers have the same 92-day June–August and September 1 terminal endpoint. In 1960 source indices are **40328 / 40420**, and in 1979 **47267 / 47359**.
- **40/40** GCM-year *calendar* entries were checked; all source candidate years are disjoint from 1980–2004 model training and inspected 2005–2014 validation. **Zero Historical or SSP TAS chunks read, zero calibration offsets or event thresholds fitted, zero new models trained**.

**Critical scope distinction:** This confirms *metadata/calendar feasibility only*. It does NOT verify the original 1960–1979 TAS compressed blocks, original all-cell finite values, calibration transferability, statistical independence of years, or model performance. Calibration using these older Historical summers may be sensitive to temporal climate shifts. A later source-audit should verify original compressed native Historical TAS chunk SHA256 and per-summer finite/grid/calendar quality **before any fitting or choice of an offset**. Independent future climate skill has not been established.
