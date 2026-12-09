# E1 v6.43 — Within-source serial-dependence sensitivity and forecast-error/event discordance (2026-12-09)

## Motivation

The source-locked v6.42 confidence intervals resample ten Historical summers (2005–2014) as exchangeable independent year blocks. This is a useful descriptive baseline, but it **does not address dependence between adjacent calendar years**. v6.43 evaluates sensitivity to preserving short neighboring-year sequences, and separately checks whether **five-lead aggregate RMSE** and extreme-event Recall move together on a per-year basis. It is not an event-mechanism proof, and it is not a five-lead-specific temperature-error analysis.

## Original source

Original v6.40 five-day inference [successful run #48384057086](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48384057086), archived JSON SHA256 `4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d`. v6.41 [source replay #48385091637](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385091637) and v6.42 [year-paired intervals #48385531488](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385531488) succeeded.

## Verified numerical outcome (CI #48386240794 SUCCESS)

Source replay CI [#48386240794](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48386240794) completed successfully. The full artifact provides 36 arm-specific CI comparisons (12 arms × year blocks 1/2/3), 18 paired epoch-change CI comparisons, and 12 annual aggregate RMSE/Recall diagnostics.

**All 36 event-Recall-difference interval upper bounds remain below 0**, including year-block lengths 2 and 3. Examples:

| Source, arm | One-year paired 95% CI (pp) | Two-year circular-block 95% CI | Three-year circular-block 95% CI |
|---|---|---|---|
| CESM2, seed11, epoch2 | [−15.9137, −11.2387] | [−15.0721, −11.8184] | [−14.9659, −11.8090] |
| CNRM-CM6-1, seed11, epoch2 | [−17.8363, −15.0469] | [−17.6630, −15.0511] | [−17.5872, −15.4186] |

**RMSE versus event Recall discordance:** Every one of the 120 GCM/seed/epoch/year original Historical observations has **lower five-lead-aggregate FNO RMSE** and **lower FNO qualified-event Recall** than its matched Persistence reference. Over the six training arms, annual mean RMSE differences ranged from CESM2 −0.3951 to −0.2817 K and CNRM-CM6-1 −0.4063 to −0.2382 K. Annual Spearman RMSE-gap/event-Recall-gap associations differ substantially: CESM2 approximately −0.78 to −0.13; CNRM-CM6-1 approximately +0.24 to +0.73. With ten years per arm and dependent spatial/launch scores, none of these associations proves a mechanism. The source archive contains only five-lead-aggregate annual RMSE, so there is **no per-lead mechanistic inference** from these results.

The new source-verified paragraph and year-block confidence-interval table have been integrated into the [Historical-first manuscript](../manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md), distinctly labelled as a **2005–2014 supplementary analysis** rather than pooled with original 1970s primary findings.

## Fixed design and limitations

- Source audit first replays **all 120 original annual GCM × seed × epoch confusions** and checks identical truth and Persistence within GCM/year. Only preexisting 2005–2014 Historical annual summaries are read.
- For each of the two GCMs and **each** block length `L = 1, 2, 3` whole calendar years, draw 10,000 bootstrap replicates by sampling starts and concatenating consecutive `L`-year blocks. Circular wrap-around means adjacent 2014→2005 is artificial and is an acknowledged finite-sample device; it is not a claim that time itself wraps.
- Within a GCM all six models use **the exact same draw of year indices** per replicate. Rates are recalculated from pooled TP/FN numerators and denominators, not the mean of annual percentages.
- Export **36** source-arm × block-length Recall-gap intervals, and **18** paired six-minus-two epoch contrasts.
- Independently calculate **12** per-arm diagnostics from archived year-level FNO and Persistence **mean RMSE over all five leads together** and annual Recall-gap values: mean annual FNO-minus-Persistence RMSE, number of years with lower FNO RMSE, and annual Spearman correlation of RMSE-gap and Recall-gap. This is **descriptive ecological association across ten years**, not evidence that forecast smoothing, a specific lead or a temperature bias causes missed hot events.
- Some ten-year block configurations have low effective bootstrap diversity. Neither circular block resampling nor original iid-year bootstrap is a reliable general-purpose correction for serial dependence with only ten years. Treat bounds as a **sensitivity envelope**, not confirmatory frequentist inference, and do not pool or re-use as independent model replicates.

## Reproducible code

- `scripts/analyze_cmip6_v643_yearblock_and_aggregate_rmse.py`
- `tests/test_cmip6_v643_yearblock_and_aggregate_rmse.py`
- `.github/workflows/e1-cmip6-v643-yearblock-rmse.yml`

When CI succeeds, artifact files:
- `S6_year_block_1_2_3_Recall_CI.csv`: 36 model/block-length comparisons.
- `S7_epoch_change_circular_year_block_CI.csv`: 18 paired epoch budget changes.
- `S8_annual_aggregate_RMSE_vs_event_Recall.csv`: 12 preexisting source-based RMSE–event association diagnostics.
- `v643_Historical_contiguous_year_block_and_RMSE_diagnostics.json`: provenance and explicit no-SSP/no-new-inference flags.

**Not done in v6.43:** actual lead-by-lead event omission, new model inference, any 1970s assessment replay, future SSP temperature validation, causal mediation or meaningful GCM-population inference. These require different source-granularity experiments and should not be silently substituted with aggregate annual scores.

Scientific question: does the **sign** of the Recall deficit remain negative when short adjacent-year dependence is preserved? The v6.42 point values are fixed; all new bounds must be read from the successful v6.43 CI, not invented.
