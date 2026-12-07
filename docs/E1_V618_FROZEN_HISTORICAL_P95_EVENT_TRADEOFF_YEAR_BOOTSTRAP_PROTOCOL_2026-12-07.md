# E1 v6.18 — Historical P95 event detection tradeoff and year-paired uncertainty

## Verified source evidence: v6.17 succeeded

The original manually-dispatched [v6.17 GitHub Actions run #47904584033](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47904584033) **SUCCEEDED**, source artifact ID **16096523345**. Its original JSON output was inspected. v6.17 used immutable v6.13 FNO checkpoints trained only on 1980–2004 Historical summer, with **month-specific training-only P95 on 8×8 pooled coarse cells**, and 2005–2014 Historical validation. Every one of the 87 common launch dates has a separate five-day forecast. Event days are defined as three or more consecutive days above training-only P95 **within** the five-day horizon; there is no joining between launch windows and no SSP temperature data read.

Original aggregate unweighted event-day confusion across all ten Historical validation summers:

| GCM | Model | TP | FP | FN | TN | Recall | Precision | FPR |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| CESM2 | Frozen FNO | 115879 | 219710 | 131417 | 3291394 | 46.8584% | 34.5300% | 6.2576% |
| CESM2 | Persistence | 149298 | 286461 | 97998 | 3224643 | 60.3722% | 34.2616% | 8.1587% |
| CNRM-CM6-1 | Frozen FNO | 39763 | 83443 | 65046 | 2038948 | 37.9385% | 32.2736% | 3.9316% |
| CNRM-CM6-1 | Persistence | 57114 | 139293 | 47695 | 1983098 | 54.4934% | 29.0794% | 6.5630% |

**Scientific inference:** lower overall frozen FNO RMSE (v6.15–v6.16) does NOT imply superior extreme-day recall. Here frozen FNO had lower Recall AND lower FPR in both GCMs, with a modest Precision improvement. The operating-point tradeoff is visible in source arithmetic; do not turn it into causal evidence of specific forecasting mechanisms, native-grid heatwave skill, or SSP generalization.

## v6.18 retrospective, source-locked statistical plan

- Read **only the archived v6.17 source JSON** and verify exact status, model/threshold freeze, GCM, year, five-day event-window structure, original TP/FP/FN/TN sums and reported metric ratios. Verify every observed qualified event-day total equals TP+FN for **both** models in each GCM/year.
- Fix the two GCM source cohorts and exactly ten 2005–2014 Historical years. Pool year-level confusion within each GCM to compute Recall, Precision and FPR for each frozen model. Report **FNO minus Persistence in percentage points**; a negative Recall or FPR difference does not by itself imply greater net utility.
- Use **10,000 paired calendar-year cluster bootstrap replicates** per GCM (seeds 20261207 and 20261208), resampling the same ten year indices for FNO and Persistence and all three scores. Compute percentile 2.5/97.5% intervals for the pooled-rate differences. Do NOT resample pixels, forecasts or five-day launches as independent units.
- Report per-year directional counts of FNO higher/lower/tied and undefined annual rates. If a bootstrap sample has no denominators for a rate, explicitly error rather than invent precision/recall. Tests and numerical uncertainty are **descriptive and exploratory**, because this plan was initiated AFTER seeing v6.17 event outcomes.
- **No new FNO model training, no new thresholds or calibration, no TAS sources reopened, no SSP245/SSP585 target data.** Do not claim a blind validation or independent GCM population-level inference.

Important limitations: 2005–2014 Historical validation was previously inspected, neighboring years may be correlated, the same forecast target dates appear in overlapping five-day launch windows, and the temperature/P95 field has been area-averaged spatially without geographical area weights. This is an operating-point event-day comparison for a coarse grid, not independent full-event episode identification or native heatwave intensity/duration assessment.

Implementation:
- `scripts/analyze_cmip6_v618_frozen_historical_event_year_uncertainty.py`
- `tests/test_cmip6_v618_frozen_historical_event_year_uncertainty.py`
- `.github/workflows/e1-cmip6-v618-Historical-event-year-uncertainty.yml`

Do not call v6.18 uncertainty intervals CI-verified until its new GitHub Actions run and original output artifact succeed.

## Source-verified final v6.18 outcome

The original [v6.18 CI #47917591533](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47917591533) **SUCCEEDED**, artifact **16103372187**, containing a JSON and CSV with the original source SHA256 and 10,000 paired calendar-year resamples per GCM. The artifact was downloaded and independently read. The result confirms **no new FNO training, no P95 refitting, no Historical TAS reread, and zero future SSP temperature reads**.

| GCM | Metric (FNO − Persistence) | Original pooled difference in percentage points | Paired-year 95% bootstrap CI | Years FNO higher/lower |
|---|---|---:|---:|---:|
| CESM2 | Recall | **−13.5138** | [−15.9527, −11.2267] | 0 / 10 |
| CESM2 | Precision | +0.2684 | [−1.3432, +1.9299] | 4 / 6 |
| CESM2 | FPR | **−1.9011** | [−2.6486, −1.2133] | 0 / 10 |
| CNRM-CM6-1 | Recall | **−16.5549** | [−17.8105, −15.0401] | 0 / 10 |
| CNRM-CM6-1 | Precision | **+3.1942** | [+2.1002, +4.1023] | 10 / 0 |
| CNRM-CM6-1 | FPR | **−2.6315** | [−3.0896, −2.2485] | 0 / 10 |

All changes reflect source-verified Historical validation **under one fixed forecast operating point**. The CESM2 apparent pooled Precision advantage is too uncertain across years to characterize as a robust improvement; its interval crosses zero and six of ten annual differences favor Persistence. For CNRM, the Precision advantage is consistent within the ten observed years. **Recall decreased for FNO in all 10 years in each of the two GCMs**, while FPR likewise decreased across all years.

The retrospective year bootstrap is not a final hypothesis test: these Historical years have been inspected previously; observations have overlapping target dates and possible interyear dependence; P95 is on spatially coarse unweighted grid cells, not native heatwave magnitude or societal impacts. It would be scientifically incorrect to present mean RMSE reductions alone as proof of rare-event fidelity, to present the event results as a prospective blind climate shift test, or to tune future SSP evaluation after looking at future target outcomes.

**Scientific next step:** separately preregister lead-conditioned event calibration using an entirely disjoint original Historical calibration period (not 1980–2004 training and not previously inspected 2005–2014), or first do sensitivity analysis at *fixed predeclared offsets* without claiming calibrated improvements; maintain completely sealed original future SSP TAS arrays until an independent protocol and checkpoints are frozen.
