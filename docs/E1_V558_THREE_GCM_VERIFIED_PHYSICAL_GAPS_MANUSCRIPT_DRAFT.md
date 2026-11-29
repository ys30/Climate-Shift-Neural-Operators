# E1 v5.58 — Three independent GCM physically measured within-event temporal cold gaps

## Provenance and verification state

Primary source-frozen independent members, with successful complete original-metric and SHA-gated workflows:

- AWI-CM-1-1-MR: [v5.53 success #46217927662](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46217927662); archived 28 original model/seed rows artifact ID 15292083032.
- BCC-CSM2-MR: [v5.54 success #46220082678](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46220082678); archived artifact ID 15294247583.
- CAMS-CSM1-0: [v5.55 success #46230631995](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46230631995); archived artifact ID 15298100373.

**Joint v5.56 secondary independent source-archive audit**: [restarted run #46231234508](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46231234508). Its success must be verified before marking the consolidated auditable table complete. Unlike the three individual original-frozen native runs, this joint audit runs on already-generated source artifacts rather than reproducing model predictions. The first v5.56 attempt #46230797781 failed at pytest import collection owing to missing local package installation; workflow has been repaired to `pip install -e '.[test]'` and re-triggered.

All temperatures below are **simulated GCM-native daily-mean TAS**; pixel-local historical monthly P95 hot episodes require >=3 consecutive days within original 91-day held-out 2040/2050 summer target windows, SSP245/585. Each GCM retained 18 original Historical-only frozen checkpoints and strictly reproduced its prior matching and three-day event-day metrics; no SSP fitting, new threshold selection, model checkpoint reselection or modification to daily forecast trajectories.

## Native per-GCM-year-SSP physical temporal interruption results

All contrasts are **FNO1× minus Persistence**, percentage points, not ratios or independent event counts. Each cell's FNO value averages original three historical neural random seeds within its own GCM; four years/scenarios within a GCM are correlated repeated evaluation conditions.

| GCM | Year / scenario | Actual strict qualifying forecast run split excess (pp) | Within-true-hot-episode predicted-cold gap excess (pp) | ±1-day relaxed candidate multi-link contrast (pp) |
|---|---|---:|---:|---:|
| AWI | 2040 / SSP245 | +2.218 | +6.557 | −2.183 |
| AWI | 2040 / SSP585 | +1.994 | +7.791 | −2.400 |
| AWI | 2050 / SSP245 | +3.183 | +7.926 | −3.314 |
| AWI | 2050 / SSP585 | +2.844 | +6.949 | −1.651 |
| BCC | 2040 / SSP245 | +8.121 | +15.998 | +4.344 |
| BCC | 2040 / SSP585 | +7.231 | +14.998 | +3.110 |
| BCC | 2050 / SSP245 | +3.040 | +10.593 | −6.542 |
| BCC | 2050 / SSP585 | +3.192 | +12.968 | −1.053 |
| CAMS | 2040 / SSP245 | +2.818 | +12.884 | −5.025 |
| CAMS | 2040 / SSP585 | +0.912 | +6.610 | −3.311 |
| CAMS | 2050 / SSP245 | +0.982 | +9.243 | −4.127 |
| CAMS | 2050 / SSP585 | +1.846 | +12.824 | −5.751 |

**Verified from three successful per-GCM source-locked logs**: actual strict qualifying forecast-run split difference positive in **12/12** repeated GCM-year-SSP conditions; within-true-event predicted-cold gap difference positive in **12/12**. Candidate graph multiplicity under ±1-day matching is NOT a physical split: it is negative in **10/12** and positive in **2/12** of those same repeated conditions (the two positive are BCC 2040), even though strict physical split and internal forecast-cold gaps are positive in all 12.

For a descriptive *within-GCM* four-case mean only:
- AWI physical strict split +2.560 pp, within-episode cold gap +7.306 pp, relaxed matching candidate multilink −2.387 pp.
- BCC physical strict split +5.396 pp, within-episode cold gap +13.639 pp, relaxed candidate multilink −0.035 pp.
- CAMS physical strict split +1.640 pp, within-episode cold gap +10.390 pp, relaxed candidate multilink −4.553 pp.

These four-condition means are **NOT** across independent statistical replicates. For independent GCM-level analysis there are only **three** members. Do not derive p-values, confidence intervals or GCM population-level estimates from the 12 correlated comparisons, 84 original model/seed source rows, days or pixels.

## Revised Results (manuscript candidate)

> We assessed whether the matching-policy sensitivity of apparent sustained-hot-event fragmentation reflected actual interruptions in daily simulated temperature forecasts. From the unchanged native-grid daily-mean temperature predictions, we separately measured (i) the fraction of observed qualifying hot episodes intersecting at least two distinct qualifying forecast-hot runs at strictly overlapping dates, and (ii) the fraction of observed hot episodes containing at least one forecast-cold interruption between the first and last forecast-hot days within the reference episode. Across 2040 and 2050 and two SSP pathways, both measures were higher for standard FNO than persistence in all 12 correlated model–year–scenario evaluations across three independently simulated CMIP6 model members. The four-case descriptive mean strict forecast-run split excess was 2.56, 5.40 and 1.64 percentage points for AWI, BCC and CAMS, respectively; corresponding within-episode forecast-cold interruption differences were 7.31, 13.64 and 10.39 percentage points. When the matching graph admitted ±1-day candidate shifts, the candidate multi-link contrast became negative in 10 of 12 conditions, demonstrating that this relaxed metric measures an altered episode-linking convention rather than a physical change in the forecast time series. These descriptive comparisons suggest a temporal-continuity limitation in the evaluated standard FNO forecasts that cannot be dismissed as solely an artifact of one-to-one event assignment.

## Discussion and boundaries

The physical within-episode cold-gap metric captures hot/cold temporal interruptions in a true hot episode, including forecast hot runs shorter than the nominal three-day event-qualification threshold; it differs from the stricter fraction of true episodes intersecting at least two separately qualifying forecast-hot episodes. Both are measured on unchanged local-P95 daily masks and do not depend on greedy vs exact matching assignment. A relaxed ±1-day candidate-link count is a different operational graph statistic and cannot be described as equivalent physical fragmentation.

These three original native-grid datasets and 54 frozen training checkpoints are descriptive across the three independent climate members, not representative samples supporting population inference. The finding does not establish a causal architecture mechanism (e.g., that a Fourier neural operator universally causes broken heatwaves), forecast validity against observed weather, tasmax prediction skill, spatially contiguous heatwave tracking, or human exposure outcomes. The work was exploratory and not preregistered.

If the pending v5.56 secondary provenance audit identifies any mismatch, revisit this interpretation and preserve original source archives rather than weakening source validation.
