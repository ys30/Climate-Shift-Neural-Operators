# E1 v5.96 — Frozen FNO hot-run error mechanism protocol (retrospective)

**Status:** execution and original metric replay pending at protocol submission. CI workflow: [v5.96](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v596-three-gcm-hot-run-failure-taxonomy.yml).

## Scientific motivation

Prior CI-verified v5.92–v5.95 Historical work showed that three GCMs' corrected FNO models reduce ordinary lead-five daily mean TAS RMSE but can lose qualified event-day Recall/CSI versus native Persistence; v5.95 also showed Recall losses among real hot-event targets >2 K above original training-only P95, ruling out a *purely narrow-threshold-margin* explanation. The next descriptive question is how much of an observed >=3-day hot run is predicted at overlapping versus nearby days.

## Original source isolation

- AWI, BCC and CAMS; exactly 10 original contiguous Historical summer sequences for each GCM, 1970–1979, 87 daily target dates (June 6 through August 31), original native grid.
- The fixed historical 1980–2004 original monthly-local **daily mean TAS P95** threshold; original FNO4× seeds 11/22/33 and native Persistence; one scalar offset per original FNO seed, fitted strictly on 1960–1969 Historical. All original NPZ SHA checks are mandatory.
- These are **backwards-in-time** Historical tests relative to original 1980–2004 neural training and 2005–2014 checkpoint selection—not future SSP validation.

## Exclusive operational categories

For each true continuous >=3-day observed hot run at each original native pixel and year, classify into exactly one category, in priority order:

1. **interior_3day_retained**: forecast crosses original training-only P95 on at least three consecutive days *inside the original observed run*.
2. **qualified_forecast_nearby_or_boundary_shift**: no fully retained 3-day forecast segment inside the observed run, but at least one day belonging to a forecast >=3-day qualified hot run occurs inside a fixed ±2-day halo of the observed run. This may reflect approximate displacement or boundary fragmentation, not necessarily a true forecast timing shift.
3. **partial_unqualified_interior_exceedance**: no qualified forecast run near the original run under the above rule, but at least one forecast above-P95 day occurs inside the observed run, with no retained 3-day overlap.
4. **no_interior_exceedance**: no predicted above-threshold days inside or qualifying forecasts in the ±2-day halo.

**Important:** Category 4 is not identical to the older 'fully omitted' statistic: the latter means zero predicted above-P95 days **inside** the original observed run, regardless of predicted hot days nearby. The code tracks the original omission and retention numerators independently.

For each original observed run, add its native latitude cosine weight exactly once, and also track original true-run duration in days. No run can cross a calendar-year summer boundary. No event time matching beyond a fixed two-day halo; the event definition is **three-day consecutive duration**, not a three-day forecast horizon (the forecast lead is five days).

## Strict audit/outputs

- Require 3 actual GCMs × 7 original model/seed paths × 4 exclusive categories = 84 aggregate records; with 10 individual summers there must be 840 yearwise records.
- For each of the 21 original model/seed paths, category-weight totals must exactly partition the observed true runs.
- Import the 7 individual original v5.85/v5.88/v5.90 source-authenticated Historical evaluation CSV records per GCM. Recompute and compare the original **weighted true-run fully omitted fraction** and **weighted interior 3-day retention fraction** against the archived metrics to a fixed 2e-5 absolute tolerance. Failure blocks the CI artifact.
- Maintain SHA evidence for original frozen predictions and original 7-record source CSV. No model refits, threshold selection, SSP future targets, causal attribution, or population-level p-values.
- After CI success, report fractions and discuss model-specific differences; before success, do not invent values for fragmentation/near-shift contributions.

## Analysis limitations

This four-way categorization is an **operational decomposition** into predicted exceedance patterns, not a causal identification of why a Neural Operator misses events. Because forecast timing and amplitude are entangled by the same fixed P95 rule, a 'nearby' class cannot by itself establish that an event was predicted at an incorrect physical time. The 1970s data have already been inspected, so this test cannot be represented as prospective preregistration.

The unresolved original cross-version **81/84** replay is separate from this 1970s frozen source check and remains unresolved until the three discrepant older-source rows are explained.
