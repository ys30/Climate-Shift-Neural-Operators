# E1 v5.51 — Three independent GCM absolute matching effects

Frozen input: successful and source-reproduced [v5.49 original three-GCM matching-robustness audit run 46209148067](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46209148067), containing 36 original GCM-year-SSP-policy contrast rows and 84 original Persistence/seed outcomes. Upstream v5.46 AWI, v5.47 BCC and repaired v5.48 CAMS passed original frozen-source episode and event-day replication gates. No future fitting or new predictions in this analysis.

Generate **five separate manuscript plots**, retaining GCM labels and matching-policy choices:
1. Absolute Persistence-minus-FNO1x native same-cell episode Recall advantage (percentage points).
2. FNO4x-minus-1x episode Recall gain (percentage points).
3. FNO1x-minus-Persistence candidate fragmentation fraction (percentage points).
4. FNO1x-minus-Persistence conditional uncensored duration signed bias (days).
5. FNO4x-minus-1x conditional uncensored duration signed bias (days).

For every GCM×policy, report the mean across its four *correlated* 2040/2050×SSP245/585 case effects, and show the range across those four cases as a descriptive min–max bar, never a confidence interval. Include **all 36 original paired policy cases** CSV and nine GCM-policy summary rows. Do not average separate GCM native-pixel observations or pool GCM grids; do not treat seeds, pixels, days, 36 case-policies or 12 year/SSP conditions as independent climate models.

The ±1-day matching candidate tolerance changes the **definition of episode fragmentation** (new candidates without changing source forecast or actual temporal overlap). Explicitly report source-audited 12/12 strict policy but only 2/12 shift1 FNO fragmentation excess. Conditional matched-event duration bias excludes boundary-censored and entirely missed episodes; signed *differences* do not imply that either arm's absolute duration bias is negative.

These figures are descriptive, post hoc exploratory evidence. No p-values, bootstrap pseudo-replication, claims of physical causal fragmentation, observed heatwaves, spatially connected event tracking, or tasmax prediction. All plotted effects come from historical-frozen daily mean TAS native grid cells.
