# E1 v5.46 — Predeclared AWI event matching sensitivity protocol

**Source model:** original AWI-CM-1-1-MR Historical-only original 18 SHA-verified neural checkpoints and Historical training-only monthly local TAS P95, 2040/2050 SSP245/585 each 91 original native summer targets. Evaluation model unit: only *one independently simulated GCM member*; two years and two SSP pathways are correlated within it.

**Primary reference:** original v5.40 AWI run 46123378926. The previously reported one-to-one greedy same-pixel maximum positive overlap (0-day tolerance) episode Recall/Precision, fragmentation and interior matched duration must be reproduced against the independent original JSON for every one of the same 28 source Persistence and FNO 1×/4× seed rows. All original v5.24/v5.29 three-day event-*day* scores and checkpoint SHA provenance must remain consistent.

**Matching policies (fixed prior to source evaluation):**
1. `greedy_0`: original sorted greedy largest shared observed/predicted target-day overlap; no tolerance.
2. `optimal_0`: exact one-to-one bipartite maximum-*cardinality* assignment, secondary maximize total actual shared target-day overlap, zero tolerance. Matching cardinality dominates overlap score.
3. `optimal_shift1`: same global optimal cardinality and overlap, but candidate edges may arise from moving the predicted episode's start and end together by up to ±1 whole target day *for matching only*. Always measure original duration and onset using the unshifted forecast interval; no actual prediction changes.

**Outcome:** model-level episode Recall/Precision; observed-episode fragmentation rate per matching policy, conditional matched uncensored episode duration bias, and exact policy comparisons for each GCM-year-SSP and each frozen seed. A timing tolerance can yield additional matches, but relaxed fragmentation definitions are **not** identical to original strict overlaps. Do not interpret tolerance as a forecast retraining or changed threshold.

**Safety and inference:** the exact assignment maximizes number of matches, not agreement with any particular scientific mechanism; the predeclared rules are sensitivity checks only. Results are single-pixel native daily-mean TAS simulated events, not spatially tracked heatwave objects. Completely missed events have no conditional duration error; 91-day summer boundaries censor some episodes. Expand BCC/CAMS only after AWI source reproduction and algorithm tests succeed; never infer GCM population p-values from one AWI model or repeated SSP-years.
