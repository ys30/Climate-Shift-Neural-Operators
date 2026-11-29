# E1 v5.50 — Verified three-GCM event-matching robustness: manuscript update

**Verification:** Source-frozen matching robustness runs [AWI v5.46](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46176510328), [BCC v5.47](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46179190363), and **CAMS v5.48 repaired/verified run** [46208969647](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46208969647). Original v5.40, v5.41 and v5.42 greedy results and original historical-frozen three-day event-day scores were strictly reproduced. All sources were independently audited in **[v5.49 successful run 46209148067](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46209148067)**. [Original 84 seeded episode rows, 36 paired policy comparisons, 9 GCM × policy summaries and machine-readable audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46209148067/artifacts/15288823104).

The unit of GCM independence is **n=3** (AWI-CM-1-1-MR, BCC-CSM2-MR, CAMS-CSM1-0), not 12 correlated GCM × year × SSP cases, 36 policy-case rows or 84 original seeded Persistence/FNO outputs. All 54 Historical-only frozen checkpoints, GCM-local monthly Historical training P95 thresholds and 91 original native simulated daily-mean TAS targets for 2040/2050 SSP245/SSP585 were retained. Future SSP data were not used to fit or select model checkpoints, thresholds or normalizers.

## Matching definitions and verified signs

- `greedy_0`: Original strict same-pixel positive-overlap greedy maximum overlap one-to-one matching.
- `optimal_0`: Exact same-pixel maximum-cardinality one-to-one bipartite matching with secondary maximization of total time overlap, strict positive overlap.
- `optimal_shift1`: Same exact assignment but candidate links can arise if a prediction episode is shifted forward or backward by up to **one day**. The original predicted temperature series, start, end and duration are unchanged. This alters which forecast episodes may count as candidates.

| Paired per-GCM-year-SSP contrast direction | greedy_0 | optimal_0 | optimal_shift1 | Interpretation |
|---|---:|---:|---:|---|
| Persistence − standard FNO 1× Episode Recall > 0 | 12/12 | 12/12 | 12/12 | **Stable across policies** |
| FNO 4× − standard FNO 1× Episode Recall > 0 | 12/12 | 12/12 | 12/12 | **Stable across policies** |
| Standard FNO 1× − Persistence fragmentation fraction > 0 | 12/12 | 12/12 | **2/12** | **NOT robust** to ±1-day matching candidate tolerance; 10/12 reverse sign |
| FNO 1× − Persistence matched-interior signed episode duration bias < 0 | 12/12 | 12/12 | 12/12 | **Stable direction** for conditional interior matched episodes |
| FNO 4× − FNO 1× matched-interior signed duration bias > 0 | 12/12 | 12/12 | 12/12 | **Stable direction** for conditional interior matched episodes |

No tie/undefined result occurred for the five contrasts in these 36 comparisons. All direction counts come from the successful immutable v5.49 artifact, not assumed from earlier findings.

**Critical distinction:** The fragmentation fraction is the area-weighted proportion of *reference episodes* connected to at least two distinct forecast episodes under the policy-specific edge definition. Under a ±1-day candidate shift, **an episode can gain new links without any change to the physical forecast**. Consequently, the shifted-policy fragmentation fraction is a *different matching-derived measure*, not a direct test showing that FNO suddenly creates fewer temporal breaks. The primary result is correctly confined to `greedy_0` and `optimal_0` strict overlap. Do **not** describe increased FNO fragmentation as invariant to time tolerance or establish a physical mechanism causally.

## Revised manuscript Results (candidate)

> We performed a matching-policy sensitivity analysis of independently generated episode forecasts for three CMIP6 model members, retaining all Historical-only frozen neural checkpoints and native-grid summer simulations. For each member, we compared the original greedy positive-overlap episode assignment against an exact maximum-cardinality bipartite assignment, both requiring same-pixel actual temporal overlap, and a secondary optimal assignment admitting predicted events shifted by at most one day solely to establish candidate links. In all 12 correlated model–year–scenario combinations, persistence exhibited higher distinct-episode Recall than the standard FNO forecast under each of the three policies. Stronger historical hot-tail weighting (4× versus 1×) increased FNO episode Recall across all combinations and policies. The predicted-minus-reference episode duration bias, calculated only for successfully matched episodes that were fully interior to the 91-day evaluation interval, was relatively more negative for standard FNO than persistence in all 12 combinations under every policy; 4× hot-tail weighting shifted this conditional bias toward more positive values in all comparisons. By contrast, the standard FNO fragmentation excess was present in all 12 comparisons under both strict-overlap policies, but only two of 12 comparisons under the ±1-day candidate-relaxation policy. The fragmentation result is therefore definition-sensitive and cannot be presented as a matching-policy-invariant characteristic of the forecasts.

## Revised Discussion (candidate)

> The relative deficit in detecting sustained native-grid-cell hot-temperature episodes is not explained solely by the original greedy episode assignment and persists under more permissive temporal matching. Likewise, conditional duration-bias ordering remains stable across matching policies; this result does not address the duration of events that remain undetected and does not establish that absolute duration bias is negative in all scenarios. In contrast, the fragmentation comparison depends on what constitutes a candidate event overlap: introducing one-day temporal tolerance changes the assignment graph and the numerator of the fragmentation rate, potentially changing the interpretation even when the underlying physical forecast is identical. We therefore report fragmentation primarily under strict observed temporal overlap as a diagnostic, rather than as a universal architecture mechanism. Three climate-model members offer independent model-level replication, while summers, SSPs, pixels and neural initialization seeds within members remain correlated.

## Next priorities before submission

1. Add **absolute magnitudes** by GCM and policy from the existing v5.49 36-case table, without aggregating a pseudo-independent 36-member distribution. Plot one line per GCM, optionally separate 2040/2050 and SSP to show repeated conditions.
2. Explicitly separate fragmentation **physical run splitting**, `strict_overlap_fragmentation`, from **relaxed-match_candidate_multiplicity** at ±1 day: report both side by side, without calling the latter equivalent fragmentation.
3. Report threshold-adjacent episode sensitivity with fixed 3-day definition, leave spatial heatwave-object tracking for separate analysis.
4. Expand independently trained Historical-frozen GCM members and distinct forecast years before population-level inference. No p-values or unrestricted climate generalization based on only three independent GCMs.
5. Verify manuscript source captions, run IDs, plotting convention and complete provenance for all figures. Conclusions are exploratory post hoc rather than pre-registered.

**No claims** of new GCM training, observed future temperature validation, tasmax prediction, physical heatwave-object tracking, or established causal architectural mechanisms.
