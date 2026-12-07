# E1 v6.23 — Source-locked early Historical calibration/assessment partitions

## Verified prerequisite

[v6.22 original native Historical QC #47940017940](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47940017940) **SUCCESS**, original artifact **16114757301**, was independently read. Two original GCMs, CESM2 and CNRM-CM6-1, have **40/40** source-authenticated complete native Historical summer cohorts for 1960–1979, each with 93 daily fields, 92 within-summer next-day Persistence pairs, finite grid temperatures, native calendar, original compressed Zarr source fingerprints. Original temperature across all audited pre1980 summers ranged **193.535–319.524 K** for CESM2 and **190.522–315.756 K** for CNRM. The *unweighted mean of 20 per-summer* native persistence RMSE was **2.294 K** and **2.553 K**, respectively. Quality control used **25 unique compressed original Historical chunks** across both GCMs. The existing [v6.21 source calendar #47935829104](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47935829104) also succeeded.

**No FNO was trained, inferred, recalibrated or selected using these earlier Historical temperatures in v6.22. No SSP TAS values were read.** These facts establish original native quality, not event forecast skill or calibration transferability.

## Frozen v6.23 year split and source-only gate

- Reserve **Historical 1960–1969** (10 JJA summers per GCM) as candidate retrospective **calibration/exploration** cohort.
- Reserve **Historical 1970–1979** (10 JJA summers per GCM) for a later *internal early-Historical assessment*, distinct from the years used to choose offsets.
- **Historical 1980–2004** remains the previously completed 25-year FNO training period, with training-only June/July/August P95 thresholds. **Historical 2005–2014** remains previously inspected descriptive validation and is barred from selecting new offsets.
- Require exactly **40 GCM × year source cohort records**, each original native summer QC complete and its source chunk SHA recorded, exact v6.21 calendar source manifest SHA matched by archived v6.22, all four partitions pairwise disjoint, no missing/duplicate year or GCM.
- In v6.23, **no original TAS is re-opened**, no frozen FNO model inferred, no forecast offsets selected or calibrated, no P95 refitted and no future SSP245/SSP585 TAS opened. Output source-pinned partition manifest plus *descriptive original native summer Persistence RMSE* by partition only; this does **not** evaluate FNO or select calibration.
- **Chronological caveat:** both candidate calibration (1960s) and internal assessment (1970s) **predate 1980–2004 model training**. This is an *early-Historical extrapolation/transfer experiment*, not prospective deployment, not a clean blind future test, and does not guarantee distributional representativeness of future climate.
- Source QC in v6.22 has already inspected basic early-year temperature min/max and daily Persistence scores; reserve 1970–1979 from any *offset optimization*, but do not call it literally untouched data.

Implementation: `scripts/audit_cmip6_v623_pre1980_fixed_calibration_assessment_split.py`, `tests/test_cmip6_v623_pre1980_fixed_calibration_assessment_split.py`, `.github/workflows/e1-cmip6-v623-pre1980-cohort-freeze.yml`.

[Original v6.23 Actions #47948998022](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47948998022) was **queued** at protocol authoring. No calibration fitted, no candidate assessment FNO outcomes claimed before real later workflows run.
