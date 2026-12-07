# E1 v6.09 — Complete native Historical JJA Persistence: two GCMs × two years

**Purpose:** Upgrade the actual source-audited v6.08 four-season sampled-day evidence to **four full contiguous Historical JJA summers** (1980 and 2005 in CESM2 and CNRM-CM6-1), without opening any future SSP TAS target or training FNO.

The original [v6.08 CI #47760975467](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47760975467) was successful. It verified all sixteen sampled three-day windows, re-matched v6.07's four original July windows to floating precision, read six distinct original Historical Zarr TAS chunks, and confirmed zero future SSP target reads. Those four-season errors are **descriptive single-date pilot values**, not full-season generalization estimates.

## Predeclared v6.09 cohorts and scoring

- Original source GCM and native member unchanged: CESM2 `r10i1p1f1/gn` on 192×288 noleap native grid, CNRM-CM6-1 `r1i1p1f2/gr` on 128×256 Gregorian native grid.
- Separate original Historical **1980** and **2005** summers for each GCM; dates **June 1 through August 31 plus September 1**, yielding **92 contiguous one-native-day Persistence pairs** per GCM/year. Do not concatenate train and validation years or use SSP sources.
- Read only original source Historical TAS Zarr `tas/<chunk>.0.0`, with a hard cap of **16 unique compressed chunks**, authenticated original `.zmetadata` SHA and logged individual chunk SHA. Native dates use the already authenticated original historical coordinate calendar.
- Fail if any observed Historical daily source cell is nonfinite or outside the generous 150–350 K predeclared plausibility range. No clipping, interpolation or imputation.
- Produce per-cohort daily-mean Persistence 92-value RMSE series, pooled day×native-grid RMSE and MAE, source min/max, grid identity and exact source chunk SHA.
- Compare the exactly corresponding July 15–17 original Historical two-step Persistence RMSE to v6.08; both the score and all original required Zarr chunk SHA values must match before accepting the expanded sample.
- **No training, no threshold calibration and no 2060–2069 SSP TAS reads or predictions.** This is a robust data/forecast alignment audit, not prospective future-climate evidence.

**Limits:** Four complete summers provide more continuous native Historical data than four-season snapshots, but this is still only two years out of the full 1980–2014 training/validation span in each of two GCMs. It does not establish stable annual distributions or uncertainty across independent climate models. Absolute RMSE across CESM2 and CNRM grids should not be interpreted as controlled model comparisons.

Implementation: `scripts/audit_cmip6_v609_full_historical_jja_persistence.py`; tests `tests/test_cmip6_v609_full_historical_jja_persistence.py`; workflow `.github/workflows/e1-cmip6-v609-full-jja-historical-persistence.yml`.

[v6.09 CI #47767713860](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47767713860) was queued when this protocol was authored. No v6.09 full-season results should be claimed before successful source-artifact verification.
