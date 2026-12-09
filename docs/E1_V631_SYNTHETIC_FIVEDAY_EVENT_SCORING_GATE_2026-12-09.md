# E1 v6.31 — Synthetic-only five-day hot-event scoring regression gate (2026-12-09)

## Code and workflow

- `scripts/smoke_cmip6_v631_synthetic_future_event_scoring.py`
- `tests/test_cmip6_v631_synthetic_future_event_scoring.py`
- `.github/workflows/e1-cmip6-v631-synthetic-event-scoring-smoke.yml`
- CI run: [v6.31 GitHub Actions](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48361571658)

This stage tests **algorithmic integrity using tiny synthetic Kelvin arrays only**; it does not authenticate, load or evaluate any 2060s SSP temperature field and does not infer prospective skill.

## What is asserted

1. **Strict exceedance:** a threshold-equal temperature is not counted as a hot day (`temperature > P95`).
2. **Qualified hot runs:** at least three consecutive days above P95, *within the same five-day forecast launch*; two exceedance days at the end of a launch and two at the beginning of another must not be stitched together.
3. **Common ground truth:** FNO and same-origin Persistence are compared to identical synthetic truth arrays with identical threshold vectors and horizon.
4. **Count conservation:** TP+FP+FN+TN equals exactly the count of forecast-days × cells, not calendar years or unique event episodes.
5. **Undefined-rate honesty:** no observed qualified hot events means Recall is `null`, not zero; no predicted hot events means Precision is `null`. FPR remains defined if non-events exist.
6. **Strict input contract:** forecast alignment, shape and finite thresholds/temperatures are required.
7. **Scientific provenance:** CI output explicitly states synthetic-only data, zero actual future SSP TAS reads and zero future generalization findings.

## Important limits and subsequent real-data gate

The regression script is a *standalone reference implementation* for testable event scoring. It is not yet integrated into the authenticated v6.13 checkpoint/data-source replay engine. It does not implement native-calendar month-specific P95 alignment, temporal bootstrap, grid area weights or true complete-event episode omission statistics. Synthetic confusion counts deliberately represent overlapping launch-days and should not be interpreted as independent event or year samples. Before actual 2060s scoring, validate exact equivalence with the frozen v6.19/v6.26 scoring implementation on archived Historical data, check source member/grid calendar continuity and independently attest to future TAS noninspection.

**Scientific progress:** v6.27 shows repeated Historical retrospective FNO Recall deficits in CESM2/CNRM under 1960s-frozen 0 K offsets; v6.30 reconciles two 2060s paired SSP *time-metadata-ready* members with **zero approved prospective targets**. The current v6.31 software tests strengthen the eventual scoring path but create no new forecast evidence.
