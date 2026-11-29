# E1 v5.61 — Predeclared physical hot episode response of frozen FNO 4× vs 1×

**Motivation:** Original v5.46–5.49 demonstrated a positive FNO4×−FNO1× improvement in distinct-episode Recall, under all three event-matching policies. Do not assume this necessarily translates into better physical forecast time continuity. This diagnostic examines that question directly.

**No new fitting or forecasts:** exclusively use successful [source-frozen joint v5.56 physical-gap artifact #46231434416](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46231434416), whose 84 original source rows already include Persistence + 3 seeds each for original Historical-only FNO 1× and 4×, for each of three GCMs and four correlated SSP/year conditions.

For each of 12 GCM×year×SSP cases derive:
1. FNO4×−1× strict qualifying forecast-hot run split fraction (pp), negative denotes reduced splitting.
2. FNO4×−1× physical within-reference-episode forecast-cold gap fraction (pp), negative denotes fewer interrupted events (may involve sub-3-day forecast runs).
3. FNO4×−1× internal forecast-cold gap days per reference episode (days), negative denotes fewer gap days on average.
4. FNO4×−1× reference hot-episode hot-day coverage (pp), positive denotes improved capture of reference hot days.
5. FNO4×−1× relaxed ±1-day matching-graph candidate multiplicity (pp), **not** a real forecast segmentation measure.

Cross-check from all **original three frozen seeds per loss weight** to the case averages and stored contrasts. Report 12 original paired cases and three GCM-level descriptive four-condition means and min-max. Do not model 12 cases, seeds, days or cells as independent climate model replicates. Effect directions are **empirical questions**, not to be built into assertions; no p-values or population-GCM generalization. All data are simulated model-native daily-mean TAS, each historical local-monthly P95, >=3-day native-cell reference episodes, 91-day 2040/2050 target windows, SSP245/585. No observed tasmax, tracked spatial heatwave objects or causal architecture claims.
