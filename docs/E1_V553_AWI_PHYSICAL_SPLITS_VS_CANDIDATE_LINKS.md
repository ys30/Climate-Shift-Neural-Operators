# E1 v5.53 — Physical temporal gaps versus matching-induced event links (AWI pilot)

**Prespecified pilot** on AWI-CM-1-1-MR only. Re-read original source-frozen Historical-only checkpoint predictions on the same 2040/2050, SSP245/585 91 target-day native simulated daily mean TAS series. Confirm original v5.46 run 46176510328 archived three-policy Recall, Precision and conditional duration values for every one of its 28 Persistence and FNO 1× / 4× seed records. Reverify Historical-only 18 checkpoint SHA inventory and original event-day reference values. No training, threshold changes, future fitting, or SSP model selection.

Compute four different measures:
- **Physical strict qualifying run split:** area-weighted proportion of >=3 consecutive true P95 exceedance days with >=2 separately qualifying (>=3 day) predicted hot runs intersecting exactly the *same original calendar days*. **Matching-algorithm invariant** by construction; must equal archived `greedy_0` and `optimal_0` fragmentation numerators/denominators.
- **Physical internal forecast-cold gap fraction:** proportion of true hot episodes with >=1 forecast-below-P95 day *between the first and last forecast-above-P95 day inside that true episode*. This counts sub-three-day forecast segments as well; distinct from the qualifying-run split statistic.
- **Forecast hot-day coverage inside true episodes:** area-weighted forecast-hot native target days divided by area-weighted reference hot episode days. This reflects missed hot days within reference episodes, without any assignment algorithm.
- **Matching candidate multiplicity:** area-weighted proportion of true episodes with >=2 candidate qualifying forecast hot episodes under exact overlap, versus the extra fraction acquiring >=2 candidates with a ±1-day candidate shift. Predictions and physical runs remain unchanged when this graph expands.

Report separate numbers for Persistence/FNO1×/FNO4× and 4 correlated year–scenario cases (not four independent GCM members). This audit is explanatory and **does not prove** that fragmentation is intrinsic to FNO architecture or that matching-induced new candidate links represent physical event breaks. Only 1 GCM independent member initially; expand BCC/CAMS after AWI successful original-archive reproduction.

All events are same native pixel simulated daily-mean TAS hot sequences; not regional tracked heatwave objects, observed tasmax, or human exposures. This exploratory sensitivity was not preregistered.
