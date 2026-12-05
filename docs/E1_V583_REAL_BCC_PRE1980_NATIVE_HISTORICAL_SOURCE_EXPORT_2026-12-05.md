# v5.83 — Real original BCC Historical daily source extraction (1960–1979)

**Status:** The original independent [v5.81 SSP-source leave-one-GCM-out CI #47494929077](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494929077) and [v5.82 synthetic continuous Historical calendar preflight #47495862245](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47495862245) both passed. The [v5.83 real BCC historical data export workflow](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47549861519) has now been started. It must **not be described as a verified downloaded dataset or a calibrated result** until source data, provenance artifact and CI conclusion have been examined. No model correction is performed in this stage.

## v5.83 first actual-source CI failure and precise corrective action

The initial real-source [run #47549861519](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47549861519) **FAILED** at the first 1960–1969 native-calendar coverage check, **before any model evaluation**. The original v5.1 source artifact download and all synthetic preflight tests succeeded, but the date-range check returned `correction_fit missing/duplicated native daily Historical source days`. The original implementation demanded exact equality of CF numeric timestamps to an assumed midnight date; some CMIP6 native daily averages can carry a non-midnight source timestamp. Therefore this failure alone **does not show that 1960–1969 are missing**.

Commit `bb3507e2` now decodes all candidate native CF timestamps to their own noleap calendar dates; it still requires **every one of the 3,650 prescribed dates exactly once**, day-to-day numerical CF differences of exactly 1, and original 23×23 grid/Kelvin/source identity. For any future failure it includes the actual source first/last dates, first mismatched requested/actual day, and first non-unit day gap. This is a **strict source-date interpretation fix, not relaxed sample coverage**. The corrected new [run #47555089655](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555089655) is pending confirmation. No successful real data archive or calibration output is claimed without its verified result.

## Why a real export is necessary

Original frozen AWI/BCC/CAMS Historical models were fitted using sparse native daily samples from 1980–2004 and selected using sparse 2005–2014 validation samples. Their training source NPZs do not contain the consecutive five-day inputs/targets needed for independent historical hot-event evaluation. SSP 2040/2050 outcome labels have also already been examined, and cannot be rebranded as untouched future test data.

## v5.83 BCC actual-source pilot

The new exporter [`scripts/export_cmip6_v583_bcc_pre1980_contiguous_historical.py`](../scripts/export_cmip6_v583_bcc_pre1980_contiguous_historical.py) reads **only the original BCC-CSM2-MR r1i1p1f1/gn historical daily `tas` Kelvin Zarr store** listed in the pinned [v4.9 BCC source catalog](../experiments/cmip6_v49_bcc_candidate_catalog.json). The Historical identity and regional 23×23 native western-US grid are independently compared with the previously successful v5.1 Historical training source artifact (CI #45868844059). The script does not touch SSP stores, refit weights or produce predictions.

Two non-overlapping original native noleap daily arrays will be generated and audited:

| Dataset | Native years | Daily target count | Proposed use |
|---|---|---:|---|
| Correction-development Historical | 1960–1969 | 3,650 | Fit correction rule **only if full source and calibration plan pass** |
| Independent within-Historical assessment | 1970–1979 | 3,650 | Evaluate a rule frozen before reading this block |
| Original frozen model training | 1980–2004 | Sparse, unchanged | Never use for the new fitted correction |
| Original checkpoint selection | 2005–2014 | Sparse, unchanged | Never use for an independent calibration test |

The exporter enforces exact native CF numeric day differences of 1, source calendar 365_day/noleap, no missing/duplicate native dates, original grid geometry, finite plausible temperatures, full 3D fields with shape `[3650,23,23]`, source metadata SHA256 and immutable output. The two saved NPZ files and source provenance JSON are independently passed into the v5.82 exact-date and non-overlap verifier. A CI success constitutes **verified raw source export only**, not proof of any correction effect.

## Limitations and next steps

- Both decades **precede the 1980–2014 original frozen training and checkpoint-selection years**. Backwards-in-time Historical calibration is not prospective chronological validation; its distribution may differ substantially from the subsequent climate period.
- A complete 1960–1979 data source would support contiguous true 1/3/5-day recursive forecasts, but a candidate correction must be fitted exclusively on 1960–1969 and locked before its 1970–1979 evaluation. Ideally a **new climate source/time block never previously examined** should then be used for out-of-source generalization.
- Existing v5.79 2040/2050 SSP results are exploratory and cannot become a newly untouched test simply because a different Historical block is used for fitting.
- Independent **three-GCM** Historical calibrations require equally robust original source exports and source integrity checks for AWI and CAMS, not merely passing this one BCC pilot.
- Do not assert a formal causal mediation mechanism without an isolated manipulation and independent replication.
- Historical original frozen strict cross-version source equivalence **81/84 remains FAILED**.

## Implementation and CI

- [Real BCC noleap Historical exporter](../scripts/export_cmip6_v583_bcc_pre1980_contiguous_historical.py)
- [Original source and 7,300-day CI](../.github/workflows/e1-cmip6-v583-bcc-real-pre1980-historical-native-export.yml)
- [v5.82 independent native-calendar data preflight](../scripts/audit_cmip6_v582_independent_historical_daily_windows.py)
