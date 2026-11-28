# E1 v5.47 — Native BCC matching robustness (source-frozen protocol)

Replicate v5.46's three fully specified one-to-one, same native-pixel qualifying ≥3-day TAS episodes matching policies on a **separate independently simulated BCC-CSM2-MR member**, using BCC native `noleap` 23×23 regional grid, original Historical-only locally monthly P95, and 18 source-hash-audited checkpoints. Keep 2040/2050 summer and SSP245/585 original native 91-day +1 daily-mean TAS targets.

1. Original zero tolerance greedy positive maximum overlap (must reproduce all 28 rows and original archived v5.41 event-episode Recall, Precision, fragmentation and interior duration metrics).
2. Exact maximum-cardinality one-to-one bipartite matching (then maximum summed actual day overlaps), same pixel, zero tolerance.
3. Same exact matching with a forecast episode candidate shifted up to ±1 daily target day **for candidate matching only** (never change the native prediction or its original event duration).

Require unchanged original v5.23/5.30 Historical-frozen three-day *event-day* Recall/Precision first and original v5.41 episode JSON from successful run [46167917947](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46167917947). Return all 28 Persistence/FNO seeded records × 3 policy metrics and signed per-SSP-year Recall gaps in percentage points. This is a second GCM replication, **not** independent 8-scenario or grid-cell evidence. Never overinterpret conditional duration for unmatched or summer-censored events.

All results remain exploratory until original-frozen BCC Actions run succeeds.
