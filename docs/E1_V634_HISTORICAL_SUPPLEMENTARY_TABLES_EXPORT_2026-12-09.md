# E1 v6.34 — Original Historical Supplementary Results export (2026-12-09)

## Scope and current status

This phase turns archived source-authenticated **1970–1979 Historical** event confusion and 10,000 year-paired bootstrap intervals into manuscript-ready CSV and Markdown tables. It does **not** make a new climate forecast or read future SSP TAS.

The [v6.33 original archive statistical replay](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368279528) was still **queued** when v6.34 was prepared; accordingly v6.34 independently re-runs its source SHA and deterministic statistical audit rather than treating an unfinished CI as verified. Run v6.34: see [Actions workflow](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v634-historical-supplementary-tables.yml). A successful workflow means manuscript **tables faithfully reproduce the archived Historical JSON**, not that future SSP generalization was tested.

## Submitted files

- `scripts/prepare_cmip6_v634_original_historical_supplementary.py` validates both original v6.26 and v6.27 archived result JSON bytes through the v6.33 auditor, demands full original fixed operating-policy/20-year cohort alignment, then exports:
  - `S1_1970s_Historical_event_rates_source_verified.csv`: six GCM × metric summaries including Recall, Precision, FPR, 95% same-year bootstrap intervals and yearly sign agreement.
  - `S2_1970s_Historical_each_year_original_confusion.csv`: twenty source-year FNO and Persistence TP/FP/FN/TN numerators, denominators and calculated rates.
  - `supplementary_source_manifest.json`: original input SHA256, original source statistical replay status, repeat count and explicit no-SSP flags.
  - `SUPPLEMENTARY_RESULTS_HISTORICAL_1970S.md`: manuscript-format table plus interpretation cautions.
- `tests/test_cmip6_v634_original_historical_supplementary.py` verifies six rows, twenty annual rows, FNO Recall direction, source modification rejection and no accidental overwrites (using synthetic source fixtures).
- `.github/workflows/e1-cmip6-v634-historical-supplementary-tables.yml` downloads only the archived **original** v6.26 and v6.27 results, then independently replays and publishes the tables as an artifact.

## Pre-existing source-verified substantive findings

| Model | FNO − Persistence Recall (percentage points) | 95% within-GCM paired-year bootstrap interval |
|---|---:|---:|
| CESM2 | −11.5262 | [−13.9307, −7.8388] |
| CNRM-CM6-1 | −13.7061 | [−15.5961, −11.1831] |

The original retrospective assessment covers ten 1970s summers per GCM, original source-frozen v6.13 FNO models with the 1960s-only chosen **0 K** offset, and same-origin Persistence. Each summer has 87 overlapping five-day forecast launches on an 8×8 pooled coarse grid, scoring strict Historical training-month P95 exceedance with three consecutive qualified hot days.

These intervals are within-GCM retrospective descriptive summaries; ten years may exhibit serial dependence, windows/grid cells are not independent samples, and no cross-GCM population inference or prospective 2060s SSP result is warranted. The 1970s source was already inspected for quality control. The prior unrelated strict 84-record source equivalence remains **81/84**, unresolved.

## Next gate

1. Confirm v6.33 and v6.34 CI statuses and artifacts, inspect file hashes and row counts, fix failures without weakening source guards.
2. Integrate verified Supplementary Results into the manuscript only after both original statistical audits pass.
3. Continue requiring genuinely independently assessed 2060s SSP245/SSP585 TAS source provenance before any projected target inference.

**Progress distinction:** Historical statistical reproducibility is being prepared for publication; genuinely independent future climate-shift forecast validation remains blocked.
