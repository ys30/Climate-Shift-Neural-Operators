# E1 v6.07 — Source-replayed three-day Historical Persistence alignment

## Confirmed v6.06 result

The original [v6.06 Historical Kelvin pilot #47746913324](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47746913324) **succeeded**. The four actual 1980-07-15 / 2005-07-15 data slices, one per GCM-era pair, were 100% finite and all values lay in the broad predeclared 150–350 K bound. These represent **four sample days only**, not full Historical data-quality certification.

| GCM | 1980-07-15 mean K | 2005-07-15 mean K | Native source grid |
|---|---:|---:|---|
| CESM2 r10i1p1f1 gn | 280.2512 | 280.9421 | 192×288 |
| CNRM-CM6-1 r1i1p1f2 gr | 279.4457 | 280.6568 | 128×256 |

v6.06 artifact ID 16028896342 contains source raw compressed Historical TAS chunk SHA256 for all four dates, plus source parent JSON SHA256s. Future SSP temperature reads = 0.

## v6.07 objective and bounds

For each predeclared Historical seed date 1980-07-15 and 2005-07-15, reopen exactly the **same SHA256-authenticated original Historical TAS chunk** and extract its native day t, day t+1, and day t+2, all from the same chunk. The two neighboring days are not fitted examples; they only test whether the native Kelvin daily lead semantics and a one-step Persistence computation operate as expected. CESM2 uses its noleap calendar, CNRM its Gregorian calendar.

Calculate grid-cell-wide 1-day Persistence RMSE for t to t+1 and t+1 to t+2; paired two-step RMSE, 1-day MAE, daily native means, exact shape and finite-range checks. Reject a three-day window crossing the original chunk boundary, any nonfinite sample or any data change relative to v6.06 source SHA256. Do not pad, interpolate, impute or clip any temperature.

**Restrictions:** Only already-vetted Historical TAS chunks from CESM2/CNRM may be requested. The code refuses all SSP target TAS paths. The run fits no FNO, temperature correction or training-only P95. A Persistence error computed from four three-day windows is an input-alignment smoke test, **not** an estimate of independent prospective forecast performance.

Implementation: `scripts/audit_cmip6_v607_historical_three_day_alignment_pilot.py`, `tests/test_cmip6_v607_historical_three_day_alignment_pilot.py`, and `.github/workflows/e1-cmip6-v607-historical-3day-persistence-pilot.yml`.

**Final source-verified result:** initial CI [#47755197701](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47755197701) failed because CESM2's 2005 pilot 3-day window crosses an original Zarr compressed chunk boundary. Production code now opens only the required adjacent *Historical* chunk, records its own SHA256, and preserves the original v6.06 first-chunk SHA256 identity. Final [successful CI #47760681954](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47760681954), artifact ID **16033972880**; original cross-stage source archives remain locked.

| GCM | Historical start | Persistence t→t+1 RMSE K | t+1→t+2 RMSE K | Pooled two-step RMSE K | Crossed native Zarr chunk edge |
|---|---|---:|---:|---:|---|
| CESM2 | 1980-07-15 | 1.928878 | 1.951491 | 1.940218 | No |
| CESM2 | 2005-07-15 | 1.969968 | 1.950937 | 1.960476 | **Yes** |
| CNRM-CM6-1 | 1980-07-15 | 2.853871 | 2.663516 | 2.760335 | No |
| CNRM-CM6-1 | 2005-07-15 | 2.437906 | 2.028680 | 2.242647 | No |

Exactly **5 original Historical binary TAS chunks** were opened (four original v6.06 SHA-verified + one adjacent CESM2 chunk). All four three-day windows are complete, finite, in 150–350 K, and have an explicitly one-native-day forecasting lead. Future SSP TAS chunks opened: **zero**. No original or new FNO model training.

This is an engineering proof that native calendar/cross-chunk day alignment and Persistence scoring operate consistently on four tiny selected windows. Comparing absolute RMSE of CESM2 versus CNRM, or training versus validation eras, is **not** a performance or climate-shift conclusion because n=2 dates per source, and selected global grid conditions/regions differ.

After a successful pilot, a nonredundant next gate is a **predeclared multi-season Historical training-data QC sample** with complete source SHA, native calendar and temporal holdout separation; only then should new native-grid FNO training be proposed. The manuscript's earlier Historical retrospective effects and old SSP 81/84 strict replay status remain unchanged.
