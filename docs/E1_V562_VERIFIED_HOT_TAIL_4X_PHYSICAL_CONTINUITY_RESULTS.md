# E1 v5.62 — Verified hot-tail-weight FNO physical continuity mechanism: 4× versus 1×

**Empirical status: VERIFIED.** [E1 v5.61 successful run #46235042363](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46235042363), [original source-locked 12-case/3-GCM result files](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46235042363/artifacts/15299288915). Original unchanged source provenance: [v5.56 three-GCM audit #46231434416](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46231434416), 84 original FNO1×/FNO4×/Persistence arm-seed rows, 54 Historical-only checkpoint hashes, no future SSP fitting.

Each signed entry is **FNO4× minus FNO1×**, as a descriptive mean across *four correlated year–SSP comparisons within the named independent GCM*; the third GCM, not individual years, seeds, pixels or days, is the independent model unit.

| GCM | Within-reference-episode forecast-cold interruption fraction Δ (pp) | Reference hot-episode hot-day forecast coverage Δ (pp) | Strict physically qualifying forecast split Δ (pp) | Forecast internal cold gap days per reference episode Δ (days) |
|---|---:|---:|---:|---:|
| AWI | −1.239 | +2.945 | −0.333 | −0.0286 |
| BCC | −1.316 | +6.068 | +0.061 | −0.0985 |
| CAMS | −1.757 | +12.178 | +0.299 | −0.0585 |

**Original 12 correlated GCM×year×SSP conditions:** FNO4×−1× within-event cold-gap rate **negative 12/12**; cold-gap days per reference event **negative 12/12**; within-reference-event hot-day coverage **positive 12/12**; strict qualifying forecast-run splits **negative 6/12, positive 6/12**. Relaxed ±1-day matching candidate multilinks, a graph-only statistic, are **positive in 11/12**, negative in 1/12. Therefore *neither* strict qualifying forecast splits *nor* matching-only candidate multiplicity should be described as uniformly improved by the 4× training weight.

## Candidate paper Results — distinct physical forecast endpoints

> We examined whether the previously observed gain in episode Recall with greater Historical hot-tail loss weighting corresponded to improved native forecast continuity, using unchanged source-verified frozen 1× and 4× FNO predictions. The 4× setting decreased the fraction of reference sustained-hot episodes containing internal forecast-cold interruptions in all 12 correlated model–year–scenario comparisons across AWI, BCC and CAMS. The corresponding descriptive within-model four-condition mean differences were −1.24, −1.32 and −1.76 percentage points. Forecast hot-day coverage within reference episodes increased in all 12 conditions, by 2.95, 6.07 and 12.18 percentage points for the respective GCMs, while internal forecast-cold gap days per reference episode declined. However, the fraction of reference events intersecting multiple separately qualifying predicted hot runs did not improve consistently: changes were negative in six repeated conditions and positive in six. The greater historical hot-tail weighting therefore improved daily hot-day capture and one within-event continuity measure in the evaluated original simulations, but did not consistently reduce every operational form of forecast event segmentation.

## Discussion safeguards

- Physical reference-episode *cold gaps* require a forecast-hot day on each side of an intervening forecast-cold interval within a reference event; fully missed and leading/trailing missed periods can be excluded. Complement with the separately calculated hot-day coverage.
- Event-hot-day coverage is a **within-reference-episode rate**, not precision of all hot forecasts and not observed meteorological skill.
- The strict split measure counts >=2 separately qualifying forecast hot runs each >=3 days that overlap one truth run. It has a different event definition than any internal cold gap.
- Relaxed candidate multiplicity is **only a matching graph statistic**; its sign should not be conflated with unchanged native daily forecast splitting.
- Historical 4× tail loss weighting was varied in the original source frozen models; this comparison does **not** prove the change causally affects future observed heatwave risks, generalize across all neural operators, or imply significance in a climate model population.
- Independent source GCM member count **n=3**; the 12 cells are correlated scenario/year comparisons and the 84 source rows include repeated FNO seeds. Do not use 12/12 as independent-trial statistical significance or derive p-values/CI from repeated correlated cases.

## Next test — precision and false alarm balance (requires additional source data)

A gain in reference hot-day coverage could reflect more hot forecasts in general. To distinguish useful detection from overforecasting, derive **event-day precision, hot-event false-alarm fraction and predicted hot-day prevalence**, preferably from original source day-level forecasts/verified v5.34–5.36 archives; compare frozen 4× against 1× by independently simulated GCM and repeated year×SSP. Original event-day precision exists in per-GCM v5.46–v5.48 sources, but must be combined with this source audit without inventing source data or treating repeated seeds/cases as independent. This is a next analysis, not a completed empirical claim.
