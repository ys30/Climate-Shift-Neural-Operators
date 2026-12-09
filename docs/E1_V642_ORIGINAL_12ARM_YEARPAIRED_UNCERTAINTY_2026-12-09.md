# E1 v6.42 — Authenticated year-paired uncertainty for the twelve 2005–2014 Historical arms (2026-12-09)

## Actual historical data already verified

The original source-locked training, five-day event inference and source-count replay passed:
- [v6.39 twelve FNO training arms](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48383106380) SUCCESS.
- [v6.40 actual 120 source-year five-day outcomes](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48384057086) SUCCESS.
- [v6.41 120-row confusion replay, original SHA256](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385091637) SUCCESS. Original v6.40 JSON SHA256 `4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d`.

All 12 predeclared arm FNO Recall contrasts are negative, in every arm across all ten 2005–2014 years, against identical-source same-origin Persistence. The arm-specific Recall deficits range from **−21.1597 to −12.4685 percentage points** in CESM2 and **−20.0355 to −13.2727 points** in CNRM-CM6-1, as source audited in v6.41. FNO false-positive rates were also lower in all arms. This is *not* the earlier 1970s Historical analysis.

## New v6.42 uncertainty experiment (CI result pending)

Code: `scripts/analyze_cmip6_v642_yearpaired_multiseed_uncertainty.py`; strict failure tests: `tests/test_cmip6_v642_yearpaired_multiseed_uncertainty.py`; [v6.42 CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385531488).

- First call the **full original v6.41 source replay**, which authenticates every one of the 120 original source-year rows, matched Persistence/truth across arms and the original source SHA256.
- Within each GCM, draw **10,000 bootstrap samples of ten complete calendar-year indices** with replacement (fixed random seed `20261209 + GCM index`); **use the exact same resampled indices across all six arms** in that GCM. The resulting estimates are paired by year, model, and seed/epoch configuration.
- Recalculate pooled original confusion numerators/denominators *inside each resample*, not averages of ten annual rate estimates. The resulting bootstrap Recall-difference series are checked against original v6.41 point estimates.
- Export **12 per-arm 95% year-block CIs**, **6 fixed-seed six-minus-two epoch difference CIs**, and **4 within-three-fixed-seed-range descriptive resampling intervals**.
- Fixed-seed range distributions are **not** inferential intervals over an imagined seed population. Model seeds (11,23,37) are three fixed configurations, and no resampling of seed identity is performed.
- The year resampling approach assumes exchangeable whole summers and does **not** correct potential between-year serial correlation, multiple comparisons, or GCM-population uncertainty.

When CI succeeds, archived results will include `S3_12arm_Recall_yearpaired_CI.csv`, `S4_six_vs_two_epoch_yearpaired_CI.csv`, `S5_three_fixed_seed_range_yearpaired_CI.csv`, and an exact source SHA manifest in JSON. No numerical confidence bounds are claimed until independently read from the successful CI artifact/log.

## Manuscript separation

The main Historical-first candidate continues to center the original v6.26/v6.27 **1970–1979** result, evaluated on the original v6.13 two-epoch single-seed model. The v6.39–v6.42 2005–2014 result instead uses **12 newly trained models**. Different cohorts/checkpoints **must not be pooled**. The new training sensitivity will be a **separately labelled Supplementary Results** subsection in the Historical-first draft after validating v6.42's original-archive bootstrap outputs.

The 2005–2014 Historical validation had already been exposed during model development; neither these intervals nor previously inspected 1970s tests constitute new untouched blind prospective SSP assessment. Zero new SSP target temperature bytes were read. The legacy AWI/BCC/CAMS source cross-version equivalence still fails 81/84 and is excluded from these results.

## Next empirical step

Confirm v6.42 CI and read its 12 numerical intervals and six epoch-change intervals before writing manuscript estimates; audit year-serial correlation sensitivity and within-model lead-dependent event behavior as an optional **separate** next experiment if data permit.
