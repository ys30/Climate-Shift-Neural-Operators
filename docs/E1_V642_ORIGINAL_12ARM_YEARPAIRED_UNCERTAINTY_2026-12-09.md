# E1 v6.42 — Authenticated year-paired uncertainty for the twelve 2005–2014 Historical arms (2026-12-09)

## Actual historical data already verified

The original source-locked training, five-day event inference and source-count replay passed:
- [v6.39 twelve FNO training arms](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48383106380) SUCCESS.
- [v6.40 actual 120 source-year five-day outcomes](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48384057086) SUCCESS.
- [v6.41 120-row confusion replay, original SHA256](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385091637) SUCCESS. Original v6.40 JSON SHA256 `4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d`.

All 12 predeclared arm FNO Recall contrasts are negative, in every arm across all ten 2005–2014 years, against identical-source same-origin Persistence. The arm-specific Recall deficits range from **−21.1597 to −12.4685 percentage points** in CESM2 and **−20.0355 to −13.2727 points** in CNRM-CM6-1, as source audited in v6.41. FNO false-positive rates were also lower in all arms. This is *not* the earlier 1970s Historical analysis.

## Verified CI result and actual year-paired uncertainty (9 December 2026)

The [v6.42 source-authenticated bootstrap CI #48385531488](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385531488) **SUCCEEDED**. All 12 arm-level 10,000-resample paired-year 95% intervals were below zero. These are descriptive intervals conditional on the ten previously exposed Historical summers, not forward-chronological or inter-GCM population inference.

| Source | Seed | Epochs | FNO − Persistence Recall pp | 95% paired-year bootstrap CI pp |
|---|---:|---:|---:|---|
| CESM2 | 11 | 2 | −13.5138 | [−15.9796, −11.2790] |
| CESM2 | 11 | 6 | −14.8583 | [−16.0595, −13.8632] |
| CESM2 | 23 | 2 | −18.1216 | [−19.7626, −16.5911] |
| CESM2 | 23 | 6 | −21.1597 | [−23.5259, −18.8583] |
| CESM2 | 37 | 2 | −20.0533 | [−21.6214, −18.5584] |
| CESM2 | 37 | 6 | −12.4685 | [−14.3934, −10.6358] |
| CNRM-CM6-1 | 11 | 2 | −16.5549 | [−17.8329, −15.0305] |
| CNRM-CM6-1 | 11 | 6 | −13.2727 | [−15.3879, −11.2368] |
| CNRM-CM6-1 | 23 | 2 | −16.2305 | [−17.4161, −14.8443] |
| CNRM-CM6-1 | 23 | 6 | −15.9366 | [−18.2792, −13.5912] |
| CNRM-CM6-1 | 37 | 2 | −20.0355 | [−21.9391, −18.3103] |
| CNRM-CM6-1 | 37 | 6 | −15.5655 | [−17.6101, −13.7259] |

Within same seed, the difference in FNO-minus-Persistence Recall gap when adding four training epochs (6 − 2):

| Source | Seed | Change pp | 95% year-paired CI pp |
|---|---:|---:|---|
| CESM2 | 11 | −1.3445 | [−3.0354, +0.6451] |
| CESM2 | 23 | −3.0381 | [−5.2743, −0.4233] |
| CESM2 | 37 | +7.5848 | [+5.8698, +9.1839] |
| CNRM-CM6-1 | 11 | +3.2822 | [+1.8864, +4.5707] |
| CNRM-CM6-1 | 23 | +0.2939 | [−1.4643, +1.9750] |
| CNRM-CM6-1 | 37 | +4.4700 | [+2.5138, +6.2174] |

**Interpretation:** All twelve configurations had lower event Recall than same-origin Persistence, but the effect of greater epoch budget differs by GCM and seed. Year-block resampling keeps all seed/epoch contrasts paired within GCM; it does **not** randomly resample seed identity or account for interannual correlation. The Historical-first working manuscript now includes these separately labelled v6.42 Supplementary Tables S3–S4, while keeping the original 1970s v6.26/v6.27 results primary. Original v6.40 JSON SHA256: `4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d`.

## New v6.42 uncertainty experiment (completed; source-verified)

Code: `scripts/analyze_cmip6_v642_yearpaired_multiseed_uncertainty.py`; strict failure tests: `tests/test_cmip6_v642_yearpaired_multiseed_uncertainty.py`; [v6.42 CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385531488).

- First call the **full original v6.41 source replay**, which authenticates every one of the 120 original source-year rows, matched Persistence/truth across arms and the original source SHA256.
- Within each GCM, draw **10,000 bootstrap samples of ten complete calendar-year indices** with replacement (fixed random seed `20261209 + GCM index`); **use the exact same resampled indices across all six arms** in that GCM. The resulting estimates are paired by year, model, and seed/epoch configuration.
- Recalculate pooled original confusion numerators/denominators *inside each resample*, not averages of ten annual rate estimates. The resulting bootstrap Recall-difference series are checked against original v6.41 point estimates.
- Export **12 per-arm 95% year-block CIs**, **6 fixed-seed six-minus-two epoch difference CIs**, and **4 within-three-fixed-seed-range descriptive resampling intervals**.
- Fixed-seed range distributions are **not** inferential intervals over an imagined seed population. Model seeds (11,23,37) are three fixed configurations, and no resampling of seed identity is performed.
- The year resampling approach assumes exchangeable whole summers and does **not** correct potential between-year serial correlation, multiple comparisons, or GCM-population uncertainty.

When CI succeeds, archived results will include `S3_12arm_Recall_yearpaired_CI.csv`, `S4_six_vs_two_epoch_yearpaired_CI.csv`, `S5_three_fixed_seed_range_yearpaired_CI.csv`, and an exact source SHA manifest in JSON. The confidence intervals above were read from the completed successful CI logs; original artifact and precise source hashes are retained.

## Manuscript separation

The main Historical-first candidate continues to center the original v6.26/v6.27 **1970–1979** result, evaluated on the original v6.13 two-epoch single-seed model. The v6.39–v6.42 2005–2014 result instead uses **12 newly trained models**. Different cohorts/checkpoints **must not be pooled**. The new training sensitivity will be a **separately labelled Supplementary Results** subsection in the Historical-first draft after validating v6.42's original-archive bootstrap outputs.

The 2005–2014 Historical validation had already been exposed during model development; neither these intervals nor previously inspected 1970s tests constitute new untouched blind prospective SSP assessment. Zero new SSP target temperature bytes were read. The legacy AWI/BCC/CAMS source cross-version equivalence still fails 81/84 and is excluded from these results.

## Next empirical step

Confirm v6.42 CI and read its 12 numerical intervals and six epoch-change intervals before writing manuscript estimates; audit year-serial correlation sensitivity and within-model lead-dependent event behavior as an optional **separate** next experiment if data permit.
