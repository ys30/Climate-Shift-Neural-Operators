# E1 v5.96 — CI-verified real three-GCM Historical hot-run diagnostic results

**Original verified workflow:** [v5.96 SUCCESS #47609665698](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47609665698), artifact `e1-v596-real-three-GCM-original-hot-run-failure-mechanisms-NOT-causal`.

All 84 original source-model/category summaries and 840 yearwise records passed CI, including original frozen forecast SHA256, each seed's unchanged 1960s fit-only offset, and **archived original 1970s hot-run completely-omitted and ≥3-day-interior-retained fractions**. The preceding unit-test error (missing `p95` argument in a test fixture) was fixed in commit [319cdeb](https://github.com/ys30/Climate-Shift-Neural-Operators/commit/319cdeb2eb934458962bdfd67c640fc19c53c619), without changing scientific model/event scoring definitions.

## Original observed >=3-day hot-run classification (area weighted, original seed means)

Each native observed true hot run contributes its cosine(latitude) weight once. Four categories are **mutually exclusive and exhaustive**, at each original 87-target-day summer and native grid pixel. Values in percent of original observed true runs. FNO rows are **arithmetic means across the three fixed frozen seeds**, NOT extra independent GCM samples.

| GCM | Fixed forecast policy | True hot runs with >=3-day retained forecast inside | Qualified nearby forecast (±2-day halo) but not retained | Partial nonqualified interior hot days | No interior forecast hot days and no nearby qualified event | Original fully omitted runs* |
|---|---|---:|---:|---:|---:|---:|
| AWI | Persistence | 18.03 | 34.76 | 7.21 | 39.99 | 59.61 |
| AWI | Original FNO4× | 22.10 | 23.50 | 9.00 | 45.40 | 55.27 |
| AWI | 1960s scalar-adjusted FNO4× | 14.78 | 17.99 | 9.94 | 57.30 | 65.44 |
| BCC | Persistence | 13.30 | 36.46 | 8.69 | 41.55 | 62.86 |
| BCC | Original FNO4× | 14.29 | 11.05 | 5.98 | 68.68 | 73.40 |
| BCC | 1960s scalar-adjusted FNO4× | 13.86 | 10.14 | 6.08 | 69.92 | 73.68 |
| CAMS | Persistence | 4.79 | 38.35 | 7.86 | 49.01 | 71.41 |
| CAMS | Original FNO4× | 4.14 | 18.79 | 4.78 | 72.29 | 80.20 |
| CAMS | 1960s scalar-adjusted FNO4× | 3.46 | 16.82 | 4.39 | 75.33 | 82.58 |

*The independent original fully-omitted statistic means no predicted TAS above the fixed original local monthly P95 **inside** a true hot run. This is deliberately NOT identical to the mutually exclusive fourth category: a run with zero interior high days can still have a >=3-day predicted high event within ±2 days of its endpoints, and then belongs to the second category.*

Percentages are independently rounded to 0.01 pp, so individual rows may differ from 100% by 0.01 pp.

## Implications

1. Original uncorrected AWI FNO identifies observed hot runs better than Persistence on both the interior-three-day-retained fraction (22.10% vs 18.03%) and fully omitted fraction (55.27% vs 59.61%); fitting a 1960s-only scalar subsequently reduces its retained fraction to 14.78% and increases fully omitted to 65.44%. This is a substantial retrospective event-utility cost even though original temperature RMSE is improved.
2. In BCC and CAMS, the uncorrected FNO already misses a greater fraction of observed hot-run interiors than Persistence, and correction generally worsens the fully omitted rate. BCC correction can nonetheless *improve* the event-day CSI relative to **uncorrected** BCC FNO (v5.94), because false-positive prediction declines; **CSI and complete hot-run omission are distinct endpoints**.
3. Among adjusted FNO models, the fourth exclusive class (neither interior exceedance nor nearby >=3-day forecast) accounts for **57.30% / 69.92% / 75.33%** of actual observed hot-run weight across AWI/BCC/CAMS. Therefore a purely *nearby timing shift* or *short interior run* explanation cannot account for all detected failures.
4. The ±2-day-nearby label is **operational**, not evidence of a physically shifted forecast event. The classifier uses true observed hot-run times to identify diagnostic strata; it cannot be used as a forward-deployed policy without unavailable future observations.
5. The experiment uses original unmodified Historical-only train-threshold climatology, frozen original FNO checkpoints, lead-five predictions, native calendars/grids, and retrospective 1970–1979 observations. The model training (1980–2004) and checkpoint selection (2005–2014) occur *after* the 1970s holdout, so the study does **not** establish prospective SSP/climate-shift generalization or causal mechanisms.

## Source-provenance and limits

- Original run [#47609665698](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47609665698).
- Original archived seed-specific run-omission rate and retained-three-day rate were re-evaluated for all original source model/seed paths. The CI refuses mismatches beyond fixed tolerance.
- Source program: `scripts/diagnose_cmip6_v596_three_gcm_original_hot_run_failure_taxonomy.py`.
- Original artifact CSVs: `v596_84_original_hot_run_failure_category_records.csv`, `v596_840_original_yearwise_hot_run_failure_records.csv`.
- The older *different* 84-row cross-version source-equivalence test remains **81/84 exact**, with 3 discrepant rows unresolved. Success of the *new* 84-record taxonomy does NOT resolve that earlier test.
- Robustness intervals from previous experiments (v5.92–v5.94) are exploratory within fixed GCMs; v5.96 run-category proportions are descriptive and do not constitute a population-level significance test.

**Suggested paper contribution:** the multi-GCM gap between improvements to mean temperature error and poor persistence-event retrieval may involve missed high-temperature amplitudes, continuity failures and displaced local events, but the run patterns alone do not identify unique causes. A future genuinely independent SSP experiment, fixed before future outcome access, is required to support a robust climate-shift generalization claim.
