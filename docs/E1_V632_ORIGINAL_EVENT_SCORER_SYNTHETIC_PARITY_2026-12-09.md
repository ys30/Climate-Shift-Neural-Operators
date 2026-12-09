# E1 v6.32 — Direct original v6.19 scoring-function parity on synthetic JJA windows (2026-12-09)

## Verifiable scope

The prior [v6.31 synthetic CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48361571658) **SUCCEEDED**. This stage directly imports the original `per_year_event_scores` and `within_horizon_qualifying_days` from `scripts/evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity.py` and compares their outcomes with the new v6.31 five-day synthetic evaluator.

Implementation: `scripts/audit_cmip6_v632_original_scoring_synthetic_parity.py`. Tests: `tests/test_cmip6_v632_original_scoring_synthetic_parity.py`. [CI run](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368040259).

## Tests submitted

- Nine synthetic original-vs-reference cases: three deterministic seeds × three offset policies (−0.5, 0, +0.5 K). The original month-specific June, July and August thresholds differ, so month-boundary crossing is checked.
- Original v6.19 qualified hot-event days and new v6.31 event days are compared on all 32 possible Boolean five-day exceedance sequences.
- Two partial event runs at neighboring forecast-launch boundaries must not merge into a qualified run.
- For each synthetic comparison: exactly identical FNO and Persistence TP, FP, FN and TN, Recall, Precision and FPR; zero SSP target reads and no new skill claimed.
- The comparison feeds binary exceedance indicators into the v6.31 evaluator, avoiding floating-point subtraction near a strict threshold-equality boundary.

## What success would mean

A successful CI establishes **source-code scoring parity on the synthetic test fixtures only**. It is not a byte-level replay of any authentic v6.26 Historical forecast array or the v6.26 original archived confusion matrices. Such a replay must separately authenticate original source artifacts, thresholds, checkpoints and year-by-year counts. v6.32 does not open Historical temperature chunks, projected SSP TAS, or models.

Prior Historical substantive result remains the lower frozen FNO hot-event Recall versus Persistence over 1970–1979 in both CESM2 and CNRM. This remains retrospective and within-GCM. The separate true prospective SSP study is blocked pending independent provenance/noninspection validation of target temperature data. The older 84-row direct-native cross-version equivalence is still 81/84, not resolved.

## Next stage recommendation

v6.33: original v6.26 or v6.27 archived confusion-matrix byte/hash audit against the new summary validators, reporting exact numerators and denominators and cross-checking no-event edge cases; do not imply this can retroactively reconstruct unknown temperature forecasts.
