# E1 v6.48 — Source-authenticated publication figures and editorial consolidation (2026-12-09)

## Scope

The original v6.47 conditional forecast error evaluation and statistics have both passed [original source re-inference #48393811220](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48393811220) and [source-replay CI #48394039140](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48394039140). This figure stage is a **source-only visualization**, not a new experiment or an independent validation. It uses the archived 2005–2014 Historical truth-qualified high-temperature event-day records and preserves original 1970s Historical-primary results separately. No SSP future target, 1970s source TAS, or model checkpoints are opened.

## Main manuscript figure bundle

The v6.48 plotting code `scripts/plot_cmip6_v648_conditional_event_bias_figures.py`, independent source-identity tests `tests/test_cmip6_v648_publication_figure_source.py` and dedicated [GitHub Actions #48395329285](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48395329285) generate publication-quality PNG (180 dpi) and editable SVG versions:

1. **Figure 2 — Event-day conditional bias by prediction lead.** Side-by-side CESM2 and CNRM-CM6-1 panels; each shows all six *fixed* seed × epochs FNO trajectories and a single common-source Persistence line over leads 1–5. Predict-minus-truth error units are Kelvin; negative values indicate underprediction *on truth-qualified persistent event days*, not overall cold bias. The six arms are not six independent GCM replications.
2. **Figure 3 — Conditional forecast bias by observed heat intensity.** Same source-panel and fixed-arm conventions across observed truth-positive P95-margin bins [0,0.5), [0.5,1), [1,2) and ≥2 K. Crucially the binning uses the **observed target TAS relative to training-only monthly P95**, not model-predicted exceedances. These are descriptive conditional means, not a causal model-smoothing analysis.

Each plot is derived from the immutable v6.47 statistical JSON *after verifying original archive status*, exactly 12 FNO arms, 240 arm–lead–stratum records and 192 arm–margin–statistic rows. Any partial, duplicate or prospective-SSP-mislabeled source fails. The output includes `v648_source_verified_figure_manifest.json` (SHA256 of the original JSON, static no-SSP/no-1970s provenance flags), `v648_10lead_conditional_bias_ranges.csv`, and four `.png/.svg` files. Figures should only be cited once the original CI passes.

## Scientific editorial disposition

The **focused Historical-first manuscript** is the preferred working paper. Primary evidence remains the original source-authenticated earlier-Historical 1970s CESM2/CNRM comparison: seed 11, 2 epochs, frozen zero-K operating policy, with lower extreme-event Recall and lower FPR than Persistence. The 2005–2014 v6.39–v6.48 analyses are **retrospective developmental supplementary experiments**. Distinct cohorts/model checkpoints must not be pooled, and overlapping launches/spatial units do not imply independent sample sizes.

The new event-conditioned temperature-bias result is a *proximate interpretation*: v6.46 showed ~91–94% of FNO event-day misses coincide with same-day nonexceedance relative to local P95. v6.47 found event-day FNO signed bias approximately −1.12 to −1.43 K (GCM/arm dependent) against Persistence −0.89 K (CESM2) and −1.04 K (CNRM). Neither proves physical spectral smoothing, nor ensures any new temperature-offset policy improves out-of-sample event detection without raising FPR.

Before publication, the manuscript still needs verified formal bibliography, true long-term artifact archiving (GitHub Action outputs expire), complete implementation/environment manifest and a calibrated journal-specific methods review. Any assertion about **future climate generalization** requires forward-chronological or untouched, source-provenance checked future validation not obtained here.

**Scientific stopping recommendation:** after the v6.48 figures are source-validated, close the exploratory Historical supplementary branch for editorial drafting. Prioritize manuscript clarity and archival reproducibility over additional exploratory metrics on the same inspected cohort.
