# E1 v5.48 — CAMS three-policy matched episode robustness

Independent CAMS-CSM1-0 GCM member, historical-local monthly P95 of native simulated daily-mean TAS, original 18 SHA-audited Historical-only frozen checkpoints, originally selected 91 +1-day target summer dates in 2040 and 2050 for SSP245/585.

**Strict source gate:** require original frozen v5.42 successful run 46169026651 archived data, with all 28 original seeded and Persistence same-pixel >=3-day episode metrics rederived exactly under `greedy_0`. The independent historical 3-day event-DAY reference Recall/Precision from v5.20 and v5.31 must also reproduce before output is written. No SSP weights, thresholds, normalizers, training or model selection are changed.

Three fixed candidate/pairing policies are imported, unmodified, from verified AWI v5.46: `greedy_0` largest shared episode days and one-to-one greedy positive-overlap; `optimal_0` maximize bipartite one-to-one match cardinality then day overlap; `optimal_shift1` permit up to ±1 predicted episode day shift for determining candidate overlaps, without changing the original predicted event duration or onset day.

Report 28 source arm rows × 3 policies and the four CAMS GCM-year-SSP Persistence-minus-FNO1x Recall gaps (percentage points). The 2040/2050 and SSP245/585 cases are correlated repeats within this one GCM, not four independent models. Unmatched or 91-day-boundary-censored episodes have no conditional duration bias. Same-pixel simulated daily mean TAS runs are NOT spatiotemporally tracked heatwave objects; matching-sensitivity conclusions remain exploratory.
