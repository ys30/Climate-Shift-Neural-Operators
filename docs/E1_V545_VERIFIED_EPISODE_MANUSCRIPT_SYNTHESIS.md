# E1 v5.45 — Manuscript-ready matched-episode evidence and next robustness gate

**Evidence lock:** independently simulated CMIP6 AWI, BCC and CAMS; two correlated summer years (2040 and 2050), two correlated SSP pathways (245 and 585), original 54 SHA-verified Historical-only neural checkpoints across 3 GCMs. No future SSP refitting. Only three GCMs are independent model-level comparison units.

## Verified source chain

- [v5.38 confirmed 2/3/5-day event-day sensitivity](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46119929189): [artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46119929189/artifacts/15254058049)
- [v5.40 AWI native episode-level analysis](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46123378926)
- [v5.41 BCC native episode-level analysis](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46167917947)
- [v5.42 CAMS native episode-level analysis](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46169026651)
- [v5.43 successfully audited three-GCM source-locked episode results](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46169623862): [84 original seeded rows, 12 paired cases and 3 GCM summary artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46169623862/artifacts/15272919283)
- [v5.44 manuscript figures and source-reproduced paired results, successful](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46173870014): [four figures and 12-row CSV artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46173870014/artifacts/15274544530)

## Verified contrast direction counts

| Paired native-grid episode metric | Positive | Negative | Ties | Undefined | Interpretation |
|---|---:|---:|---:|---:|---|
| Persistence − FNO 1× episode Recall | 12 | 0 | 0 | 0 | Persistence detects a higher share of distinct observed same-pixel ≥3-day episodes in every GCM×year×SSP case |
| FNO 4× − FNO 1× episode Recall | 12 | 0 | 0 | 0 | Frozen Historical high-temperature 4× training improves episode Recall in all 12 cases |
| FNO 1× − Persistence true-episode fragmentation | 12 | 0 | 0 | 0 | More observed events overlap ≥2 forecast episodes from standard FNO |
| FNO 4× − FNO 1× fragmentation | 6 | 6 | 0 | 0 | Strong Historical weighting does **not** consistently reduce episode fragmentation |
| FNO 1× − Persistence matched-duration bias (days) | 0 | 12 | 0 | 0 | FNO has a more negative predicted-minus-observed duration bias than Persistence in every cell among *matched uncensored episodes* |
| FNO 4× − FNO 1× matched-duration bias (days) | 12 | 0 | 0 | 0 | Weighting shifts matched-duration bias in a more positive direction than standard FNO; does not establish unbiasedness |

**Important:** These direction counts are not statistically independent Bernoulli trials. Three GCMs, not 12 year/SSP comparisons, are the independent model members. No p-values or Gaussian intervals should be reported by treating 12 cells, 84 original seed rows, grid cells or days as independent.

## Candidate Results text (for expert editing)

> We next examined whether the previously identified sustained-hot-event-day Recall deficit could also be detected at the level of distinct temperature exceedance episodes. Across three independently simulated CMIP6 climate-model members and four correlated year–scenario combinations per model, we defined an episode as a maximal run of at least three consecutive native-grid-cell daily-mean temperature values exceeding that climate model's Historical-training monthly local 95th-percentile threshold. Predicted and reference episodes were matched within the same grid cell using a fixed one-to-one, maximum-overlap greedy convention, with no timing tolerance. Standard FNO forecasts had lower latitude-weighted episode Recall than persistence in all 12 model–year–scenario comparisons. They also showed greater fragmentation of observed episodes into multiple forecast episodes in all 12 comparisons. Among one-to-one matched events that did not touch either boundary of the 91-day summer window, FNO displayed a more negative predicted-minus-reference episode duration bias than persistence in every comparison. A four-fold high-temperature training weight improved episode Recall in all 12 comparisons and shifted the conditional duration bias in a more positive direction in all 12; its effect on fragmentation was mixed (six increases and six decreases). These findings distinguish missed-episode detection and split-event behavior from the earlier event-day metrics, while remaining descriptive repeated comparisons across only three independent climate-model members.

## Discussion interpretation

The *direction of the event-level FNO deficiency* supports a more specific phenomenon than mean-field skill alone: a forecast can show lower native daily-mean TAS RMSE while detecting fewer sustained same-cell hot episodes, overlapping more fragmented predicted pieces, and assigning a comparatively shorter duration to the episodes that it successfully matches. A higher Historical-tail loss weight improves detection and conditional duration bias direction, but does not consistently remedy fragmentation. A model could have a more negative conditional duration bias yet still have other missing events; do not infer duration of missed episodes.

There is **no demonstrated causal mechanism** proving what architecture component causes fragmentation. Direct comparisons are confounded by model-specific training objective, source-specific GCM fields and within-GCM correlated summers. FNO's forecasting behavior is an observed benchmark phenomenon under this protocol.

## Required next scientific robustness checks before strong manuscript claims

1. **Matching-algorithm sensitivity**: compare the fixed greedy maximum-overlap convention with an exact maximum-cardinality one-to-one matching (secondary objective maximize overlap). Some fragmented/crossing episode sets have more matches with a different assignment, potentially altering episode Recall/Precision and duration bias.
2. **Timing tolerance sensitivity**: repeat with strict zero tolerance (primary), and predeclared ±1-day onset tolerance (secondary), without allowing spatial-neighbor matching. Record any reversal of episode Recall and duration direction.
3. **Window-edge / event-censoring sensitivity**: report the fraction of detected and matched events touching day 1 or day 91 and compare interior-only episode Recall as exploratory.
4. **New independent GCM members and holdout years**: train new Historical-only source models and freeze all loss/checkpoint/threshold decisions before future read. Three GCMs do not support confident global generalization.
5. **Absolute magnitudes and uncertainty**: add GCM-specific descriptive percentage-point and duration-day effects from the full 12-cell table rather than direction-only counts, with three GCMs as separate clusters. Do not describe missing event durations as observed forecast duration errors.
6. **Spatially connected episode tracking**: separate future study if claiming regional heatwave-object dynamics, daily maximum TAS or human exposure.

## Figure and supplementary table plan

- **Fig E1-Episode-A:** Persistence minus FNO 1× Episode Recall (12 native GCM–year–SSP cells). Source: v5.44 `fig_v544_episode_recall_gap.png`.
- **Fig E1-Episode-B:** FNO 4× vs 1× Episode Recall, same 12 cells. Source: `fig_v544_episode_hotweight_gain.png`.
- **Fig E1-Episode-C:** Standard FNO minus Persistence fragmentation rate. Source: `fig_v544_episode_fragmentation.png`.
- **Fig E1-Episode-D:** Standard FNO minus Persistence matched uncensored duration bias in days. Source: `fig_v544_episode_duration_bias.png`.
- **Supplementary:** v5.43 `v543_84_original_seed_episode_rows.csv`; v5.44 `table_v544_12_GCM_episode_paired_cases.csv`; original CI and SHA provenance links.

**Status:** Verified descriptive analysis and manuscript text. The matching-sensitivity experiments above are recommendations, **not** completed results.
