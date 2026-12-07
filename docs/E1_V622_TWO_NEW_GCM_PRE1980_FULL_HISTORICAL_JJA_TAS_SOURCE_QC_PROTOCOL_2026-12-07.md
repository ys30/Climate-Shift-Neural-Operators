# E1 v6.22 — Native original pre-1980 Historical TAS JJA source QC

## Motivation and existing verified results

The source-only [v6.21 calendar gate #47935829104](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47935829104) **SUCCEEDED** and verified all **40/40 two-GCM × 1960–1979 JJA native calendar years** covered, with 92 JJA days and a September 1 one-day terminal endpoint per summer. CESM2 native calendar is noleap; CNRM-CM6-1 is Gregorian. This was *metadata only*: **zero original Historical TAS arrays, no source temperature quality, no FNO calibration**. The later original v6.11 complete 1980–2014 JJA source QC also succeeded and serves as an immutable provenance gate. The original v6.20 Historical offset study was source-locked and successful but did not select any forecast offset.

## v6.22 complete real source preflight

- Two original sources, **CESM2 r10i1p1f1 gn** and **CNRM-CM6-1 r1i1p1f2 gr**. Reuse the original v6.03 Historical consolidated Zarr metadata and v6.04 source time-coordinate inventories, the complete v6.11 1980–2014 source QC and v6.21 1960–1979 calendar evidence. Require the original SHA256 chain from v6.21 and SHA256 of original `.zmetadata` before reading any temperature chunk.
- Read **only Historical 1960–1979**, one original June 1 through September 1 inclusive data block per GCM/year (**93 complete native daily Kelvin grids**). Require calendar day index exact equality to v6.21, source grid/time metadata consistency, complete and bounded compressed native Zarr `tas` chunks, and strict per-URL SHA repeatability whenever chunks are refetched in different summer years.
- Process one summer at a time, retain only compressed source SHA256 fingerprints across years (do **not** cache all decoded multiyear large native grids), and cap original unique source compressed blocks at **64**.
- For every GCM/year, calculate the source quality and descriptive **92 next-day Persistence comparisons** from 93 real native fields using the identical source kernel as v6.09/v6.11. Explicitly reject any nonfinite original native temperature or coarse Kelvin temperature range outside **150–350 K**. Record the source min/max, native grid, per-day 92 Persistence RMSE values, pooled summer RMSE/MAE, and a full original compressed chunk-index/SHA manifest.
- Require all **40 complete source cohorts**, exactly **20 original Historical 1960–1979 summers per GCM**. No source from 1980–2014 is opened in this workflow, except already archived *JSON metadata manifests* used for provenance. **Zero future SSP245/SSP585 TAS arrays**.
- **No P95 recalibration, no offset selection, no FNO inference, no model training, no heat-event runs or future climate skill claim.** This audit establishes the candidate older source data's technical quality only. It does not make the old period a genuine prospective blind holdout, nor establish calibration transferability over changed climate distributions.

## Implementation

- `scripts/audit_cmip6_v622_all_pre1980_historical_jja_temperature_qc.py`
- `tests/test_cmip6_v622_all_pre1980_historical_jja_temperature_qc.py`
- `.github/workflows/e1-cmip6-v622-pre1980-Historical-JJA-source-QC.yml`
- [Original source v6.22 CI #47940017940](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47940017940)

At protocol creation the original v6.22 workflow was **queued**. Do not claim 1960–1979 temperature QC completeness, native source hashes or candidate calibration suitability before GitHub Actions passes and its original artifact is inspected. The scientific next step, **only after source QC passes**, is to preregister a disjoint old-Historical fit/evaluation policy, including a separation *within 1960–1979*; avoid choosing a final offset using previously inspected 2005–2014 results and avoid opening any future SSP target.
