# E1 v6.17 — Frozen Historical JJA five-day P95 hot-event audit

## Verified starting evidence

Source-pinned original [v6.16 #47897578933](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47897578933) **SUCCESS**, artifact **16092634611**. Two frozen v6.13 coarse-grid FNO2d checkpoints were trained only on Historical 1980–2004 summers. Across Historical 2005–2014, the v6.15 original recursive one-to-five-day forecast results improved on equal-grid Persistence RMSE in all ten years for each GCM and lead; v6.16 assessed year-paired uncertainty with Holm correction. Neither this prior work nor v6.17 establishes unseen SSP climate-shift performance.

## Preregistered exact v6.17 source and threshold contract

- Two GCM members: CESM2 r10i1p1f1 gn native **192×288** downsampled by **8×8 means to 24×36**, and CNRM-CM6-1 r1i1p1f2 gr native **128×256** downsampled to **16×32**.
- Original daily **Historical 1980–2004 JJA** data are the **only** input to fit *monthly, source-GCM-specific, coarse-grid-cell-specific* temperature **P95**: the empirical 0.95 quantile separately across 25 summers for June, July, and August. Use only 92 days June 1–August 31 per year; exclude the September 1 endpoint used earlier for the last one-day forecast pair. Require exact SHA256 match to v6.11 original Historical source chunks before processing each year.
- Original daily **Historical 2005–2014 JJA** data are validation-only, not used to choose offsets, thresholds, model, checkpoints, training epochs, normalization, or event run length. Previously examined validation years are explicitly **not a blind holdout**.
- Two original frozen v6.13 FNO checkpoints are authenticated against v6.13/v6.14 manifests. Reconstruct v6.15 frozen recursive lead1–5 trajectories from exactly **87 common June 1–August 26 initializations** each validation year; confirm each of the original v6.15 per-lead/year RMSE results is reproduced within fixed numerical tolerance. **No retraining or teacher forcing.**
- For **each origin separately**, compare the five target-day temperatures (lead1–5) against its matching future-calendar-month training-only P95. **Strictly greater than P95** constitutes an exceedance. A qualifying 3+-day hot event comprises **three or more consecutive exceeding forecast target days within that origin's five-day horizon**. Count qualifying **event-days** (not unique climatological heatwave events), never join runs across forecast origins or calendar years.
- Compare *both FNO and fixed-origin Persistence* to the identical verified Historical target temperature, same grid/threshold/calendar date. Report per-GCM/year confusion TP, FP, FN, TN plus precision, recall and FPR, using explicit nulls rather than invented 0/0 values where no positives or predictions occur. A grid-cell/forecast-launch score is **unweighted**; without native latitude area weights, do not describe as area-weighted or native heatwave risk.
- 2 GCM × 10 validation summers = **20 source-verified yearly event analyses**; training-only monthly source threshold arrays and SHA256s are archived. Five-day forecast horizons may overlap in actual dates, so this is an exploratory technical event-fidelity diagnostic; do **not** treat each launch or pixel as an independent year.
- Historical-only source files must match immutable v6.03, v6.04, v6.11, v6.13, v6.14, v6.15 and v6.16 artifact SHA manifest gates. **Zero SSP245/SSP585 future TAS chunks**, no P95 calibration using SSP values, no cross-model adaptive parameter choice.

## Scientific limitations

P95 is defined on the **coarse average-pooled Kelvin field**, not original native-grid extreme temperature. The event definition requires all qualifying days to fall within **a five-day forecast window**, a stricter/shorter observation than climatological heatwave event episodes that may extend outside the window. Predictions for adjacent starts are dependent. Without untouched external years and independent GCM members, confidence intervals and causal claims must not be overstated. The earlier v6.16 RMSE results do **not** imply an event-detection improvement; v6.17 must evaluate this explicitly.

Implementation:
- `scripts/evaluate_cmip6_v617_frozen_Historical_JJA_monthly_P95_events.py`
- `tests/test_cmip6_v617_frozen_Historical_JJA_monthly_P95_events.py`
- `.github/workflows/e1-cmip6-v617-frozen-Historical-train-P95-events.yml`

The original v6.17 run is not yet source-verified at protocol creation. Do not claim a TP, FPR, recall or outcome until CI has succeeded and original artifact was checked.

## CI execution status (2026-12-07)

The v6.17 source, unit tests and workflow files are committed (see workflow commit [b6b28e3](https://github.com/ys30/Climate-Shift-Neural-Operators/commit/b6b28e326349daec0882b511a2a7c38184807df5)). The workflow file is present on the default branch, with both `workflow_dispatch` and `push` triggers. However, GitHub's Actions run listing did **not** show a v6.17 run after the commit. A separate generic [Unit tests run #47900458339](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47900458339) at the test-commit SHA ended in **startup_failure with no job entries**; it did not execute the v6.17 event unit tests or Historical data reading. The cause of this platform-level startup failure is not established. **v6.17 event results remain unverified**; no event precision, recall or heatwave detection improvement can be claimed.

Direct manual dispatch path (when GitHub Actions allows execution): [v6.17 GitHub Actions workflow](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v617-frozen-Historical-train-P95-events.yml) → **Run workflow**, branch `main`. Re-run it without changing the predeclared P95/event protocol; then inspect the immutable source-verified JSON artifact before reporting any result.
