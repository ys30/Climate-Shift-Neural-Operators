# E1 v5.54 — BCC-native physical temporal splits and candidate graph isolation

Replicate the source-frozen AWI v5.53 physical-gap diagnostics on the **independent BCC-CSM2-MR** Historical-only frozen climate-model member. Native noleap 23×23 grid; two 91-day 2040/2050 daily-mean TAS June–August forecast summers, SSP245/585; original 18 SHA-verified frozen model checkpoints, historical local monthly P95 unchanged. This is a post hoc descriptive experiment, not a new training run.

**Strict provenance lock:** independently recompute and verify all original v5.47 BCC [successful matching run 46179190363](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46179190363) original 28 forecast/seed episode Recall/Precision and interior duration values for greedy, optimal and ±1-day shift policies, plus original 3-day event-day Recall/Precision and original v5.23/v5.30 references.

**Four non-interchangeable diagnostic classes:**
1. Strict physical qualifying forecast-hot run split, true >=3-day episode overlapping >=2 qualifying forecast >=3-day runs on the *actual same dates*.
2. Physical within-true-run forecast-cold gaps between the first and last forecast-hot days, including sub-3-day qualifying forecast segments.
3. Forecast-hot day coverage within truth episode dates.
4. Candidate graph links including additional relaxed ±1-day edges; this does not modify original forecast or physical run properties.

Report per-seed rows and four correlated year/SSP cell differences. BCC is **one** independent climate member; duplicated SSPs, years, pixels and FNO seeds do not create additional independent GCM models. No p-values, architecture causal claim, regional spatial heatwave objects or human heat exposure inference.
