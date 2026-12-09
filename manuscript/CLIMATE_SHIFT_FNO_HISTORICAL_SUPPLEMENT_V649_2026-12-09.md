# Supplementary Results — 2005–2014 Historical FNO sensitivity and event-conditioned forecast diagnostics

**v6.49 editorial separation, 9 December 2026. NOT SUBMITTED.** This supplement retains the detailed v6.39–v6.48 analyses from the verified original v6.37 working paper without altering their numbers. The **original 1970–1979** Historical primary cohort belongs only to [the main candidate](CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V649_SUBMISSION_CANDIDATE_2026-12-09.md) and is **not** statistically pooled here. The 2005–2014 target decade was inspected during model development, so results are descriptive, not a blind forward test.

## Supplementary Results: training-seed and epoch-budget sensitivity on 2005–2014 Historical (v6.39–v6.42)

**Distinct model/target cohort.** To assess whether the original seed-11, two-epoch FNO event-detection deficit reflected a single training run, we trained **twelve additional FNO checkpoints** using the same 1980–2004 Historical-only training windows and architecture: two GCMs × three fixed seeds (11, 23, 37) × two predeclared training budgets (2 and 6 epochs). We then evaluated all twelve checkpoints on the **2005–2014 Historical summers** previously used for technical validation, applying the original training-only monthly P95, 87 five-day recursive launch windows/year, no teacher forcing, the same-origin Persistence target and a fixed zero-K forecast offset. This 2005–2014 cohort was already inspected and **is not an independent blind assessment**. The additional checkpoints and target years differ from the original v6.26/v6.27 **1970–1979** results, so the two cohorts and their confidence intervals **must not be combined**.

**Supplementary Table S3.** Frozen FNO minus Persistence extreme-hot-event Recall, percentage points, in 2005–2014 Historical. Intervals use 10,000 paired resamples of ten complete calendar years **within each GCM**. Negative values indicate lower FNO event Recall than same-origin Persistence.

| GCM | Seed | 2 epochs: ΔRecall [95% year-paired CI] (pp) | 6 epochs: ΔRecall [95% year-paired CI] (pp) |
|---|---:|---|---|
| CESM2 | 11 | −13.51 [−15.98, −11.28] | −14.86 [−16.06, −13.86] |
| CESM2 | 23 | −18.12 [−19.76, −16.59] | −21.16 [−23.53, −18.86] |
| CESM2 | 37 | −20.05 [−21.62, −18.56] | −12.47 [−14.39, −10.64] |
| CNRM-CM6-1 | 11 | −16.55 [−17.83, −15.03] | −13.27 [−15.39, −11.24] |
| CNRM-CM6-1 | 23 | −16.23 [−17.42, −14.84] | −15.94 [−18.28, −13.59] |
| CNRM-CM6-1 | 37 | −20.04 [−21.94, −18.31] | −15.57 [−17.61, −13.73] |

All twelve FNO configurations had lower pooled Recall and lower false-positive rate than matched Persistence; in each configuration FNO Recall was lower in all ten constituent summers. The 12 intervals all exclude zero under the **specified, descriptive year-exchangeability bootstrap**, but this does not imply 120 independent replicates or population-wide significance. The FNO–Persistence Recall gaps were **−12.47 to −21.16 pp in CESM2** and **−13.27 to −20.04 pp in CNRM-CM6-1** across the six new configurations.

**Supplementary Table S4.** Within-seed training-budget contrast: the change in FNO-minus-Persistence Recall gap when increasing training from 2 to 6 epochs, using *the same reselected calendar years in all arms of a GCM*.

| GCM | Seed | 6 − 2 epochs, gap change (pp) | Paired-year 95% CI (pp) |
|---|---:|---:|---|
| CESM2 | 11 | −1.34 | [−3.04, +0.65] |
| CESM2 | 23 | −3.04 | [−5.27, −0.42] |
| CESM2 | 37 | +7.58 | [+5.87, +9.18] |
| CNRM-CM6-1 | 11 | +3.28 | [+1.89, +4.57] |
| CNRM-CM6-1 | 23 | +0.29 | [−1.46, +1.98] |
| CNRM-CM6-1 | 37 | +4.47 | [+2.51, +6.22] |

Increasing epochs did **not** consistently improve event Recall: the paired change was negative for CESM2 seeds 11 and 23, positive for CESM2 seed 37 and all three CNRM seeds. These fixed-seed/epoch contrasts must not be interpreted as a random-effects estimate over seeds or an optimized training-budget comparison. The 10-year paired-bootstrap bounds do not account for interannual serial correlation, multiple contrasts, initialization population uncertainty or cross-GCM inference. Furthermore, reduced Recall with reduced FPR remains an operating-point trade-off rather than universal proof of FNO inferiority.

**Source verification:** v6.39 [actual original-source multi-seed training](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48383106380), v6.40 [five-day temperature inference and original counts](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48384057086), v6.41 [all 120 annual source-count and matched-Persistence audits](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385091637), and v6.42 [10,000 paired-year bootstraps](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48385531488). Source v6.40 archived JSON SHA256: `4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d`. **No 1970s assessment TAS or prospective SSP target temperature was opened in v6.39–v6.42.**

## Supplementary Results: consecutive-year resampling and temperature–event metric discordance (v6.43)

**Additional source-verified historical sensitivity, separate from the 1970s primary cohort.** Using the original v6.40 **2005–2014** archived ten-year records, we repeated the FNO-minus-Persistence event-Recall comparison for the twelve v6.39 seed/epoch arms under circular moving-block Bootstrap designs of **one, two and three adjacent calendar years**. All six model arms within a GCM used the same year sequence in each of **10,000 resamples**, preserving matched source years and arm comparisons. The entire original 120-row source confusion table was re-authenticated before analysis. All **36/36** arm × block-length 95% descriptive intervals retained a **negative upper bound** for FNO-minus-Persistence Recall. The corresponding results are not a formal correction for unknown serial autocorrelation: only ten years are available, and circular blocks artificially connect 2014 to 2005. Their role is a **finite-sample sensitivity check**, not independent confirmatory inference.

**Supplementary Table S6.** Illustrative comparison for the original fixed seed-11, two-epoch arms, showing the effect of changing resampling block length on the event-Recall difference (percentage points).

| GCM | FNO − Persistence Recall | One-year 95% CI | Two-year 95% CI | Three-year 95% CI |
|---|---:|---|---|---|
| CESM2 | −13.5138 | [−15.9137, −11.2387] | [−15.0721, −11.8184] | [−14.9659, −11.8090] |
| CNRM-CM6-1 | −16.5549 | [−17.8363, −15.0469] | [−17.6630, −15.0511] | [−17.5872, −15.4186] |

**Crucial temperature–event discrepancy.** In every one of the **120 source GCM × seed × epoch × year assessments**, FNO achieved lower **five-lead-aggregated temperature RMSE** than same-origin Persistence, while simultaneously obtaining lower qualified extreme-event Recall. The mean of annual FNO-minus-Persistence five-lead-aggregated RMSE differences ranged from **−0.3951 to −0.2817 K in CESM2** and **−0.4063 to −0.2382 K in CNRM-CM6-1** across the six configurations in each GCM. The annual rank association between the RMSE gap and event-Recall gap varied by source and model (Spearman rho from approximately −0.78 to −0.13 for CESM2 and +0.24 to +0.73 for CNRM). Those associations use just ten source years per arm, are descriptive, and are not evidence for any particular forecast-lead or smoothing mechanism. **No lead-by-lead RMSE/event-miss decomposition was performed in v6.43.** The conclusion supported here is strictly that better *aggregated* temperature RMSE need not imply better persistent-event Recall at the stated operating point.

**Reproducibility:** [v6.43 CI run #48386240794](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48386240794), `S6_year_block_1_2_3_Recall_CI.csv`, `S7_epoch_change_circular_year_block_CI.csv`, and `S8_annual_aggregate_RMSE_vs_event_Recall.csv`. The source is the v6.40 original archive, SHA256 `4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d`. No additional TAS data, 1970s original assessment data or future SSP targets were read in this statistical sensitivity analysis.

## Supplementary Results: forecast lead and P95-margin event omission (v6.44–v6.45)

**Historical-only lead-level follow-up; not the original 1970s primary cohort.** We restored the twelve separately trained FNOs and reevaluated all five recursive forecast leads for each of ten previously inspected 2005–2014 Historical summers in CESM2 and CNRM-CM6-1. Source chunk hashes, frozen 1980–2004 train-only monthly P95 thresholds and all twelve checkpoint fingerprints were verified. We required every group of five newly computed lead-level confusion counts and RMSE scores to exactly reconcile with the original archived v6.40 annual assessment. The resulting **600** source-identified GCM × seed × epoch × year × lead rows were independently audited in v6.45. Events still required **three consecutive strictly above-P95 forecast days within a single five-day launch**; the 87 overlapping launch windows were never stitched together to define extra events.

**Supplementary Table S9.** FNO minus same-origin Persistence event-day Recall by forecast lead. Values show the **range across six fixed seed/epoch arms per GCM**, not uncertainty intervals; there were 10,000 paired whole-calendar-year bootstrap resamples for **each** of the 60 arm–lead comparisons.

| Lead | CESM2 Recall difference range (pp) | CNRM-CM6-1 Recall difference range (pp) |
|---|---|---|
| Day 1 | −26.32 to −17.21 | −26.04 to −18.41 |
| Day 2 | −21.11 to −12.56 | −20.28 to −13.85 |
| Day 3 | −17.99 to −9.64 | −17.09 to −11.08 |
| Day 4 | −19.97 to −11.26 | −18.47 to −11.82 |
| Day 5 | −22.36 to −13.41 | −20.43 to −12.74 |

All **60/60** source-GCM/seed/epoch/lead Recall contrasts were negative, and **all 60** respective year-paired descriptive 95% bootstrap intervals had negative upper bounds. At the common pooled-across-arms descriptive level, the largest Recall deficit was at **lead 1** in both source GCMs (CESM2 −21.13 pp; CNRM-CM6-1 −21.23 pp); the deficits declined in magnitude through lead 3 before increasing again at leads 4–5. Across-arm pooling is solely descriptive and **does not multiply the number of independent summers**.

**Supplementary Table S10.** Range of FNO miss fractions among *truth-positive qualified event-day/cell units*, for each observed temperature margin above the original training-only monthly P95. Values are the minimum–maximum across the six fixed arm settings within each GCM, rather than six independent source realizations.

| Observed temperature above P95 | CESM2 FNO event-day miss fraction | CNRM-CM6-1 FNO event-day miss fraction |
|---|---|---|
| 0 to less than 0.5 K | 53.95%–65.66% | 60.05%–68.81% |
| 0.5 to less than 1 K | 44.42%–55.55% | 55.37%–62.20% |
| 1 to less than 2 K | 50.38%–59.12% | 54.14%–59.44% |
| At least 2 K | 62.05%–65.79% | 61.57%–68.84% |

A key observation is that misses were **not confined to marginal P95 exceedances**: even days with observed temperatures at least 2 K above their monthly threshold were often missed as *qualified event days*. This does **not** prove the FNO predicted a temperature below P95 on those individual days, because a forecast-day can fail the three-day run criterion when adjacent predicted days break the sequence. The lead pattern and temperature-margin patterns are descriptive; they do not establish causal smoothing, a specific thermal-bias mechanism or the optimal alert operating point. The 600 source rows include overlapping forecast windows and shared GCM/year/model forecasts, not 600 statistically independent events. Year-paired intervals do not account for cross-year serial correlation, multiple testing or generalize to a GCM population.

**Reproducibility:** [v6.44 original five-lead re-inference #48386880675](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48386880675), [v6.45 source-count replay and paired-year uncertainty #48387602325](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48387602325), archived `S9_12arm_5lead_event_recall_yearpaired_CI.csv`, `S10_12arm_P95_margin_miss_rates.csv` and `S11_600_source_annual_lead_RMSE_Recall_discordance.csv`. No 1970s assessment TAS or future SSP target TAS were read in these follow-up analyses, and no model architecture was retuned.

## Supplementary Results: direct separation of local-threshold and streak-continuity event misses (v6.46)

**A distinct mechanism-related descriptive follow-up on previously inspected 2005–2014 Historical data, not the 1970s primary evidence.** A qualified-event false negative need not mean that the forecast was below the threshold on the missed day; the ≥3-day run requirement may fail even when the missed target day's prediction exceeds the original training-only P95. We therefore re-ran the original twelve checkpoints over all 87 five-day launch windows in each previously inspected summer, using v6.17 original train-only monthly local P95. Every event false-negative day/cell was partitioned **exhaustively and disjointly** into: **(i) same-day forecast temperature at or below P95**; or **(ii) same-day forecast temperature strictly above P95 but with the longest uninterrupted forecast exceedance streak containing that day lasting only one or two days**. Event qualification, overlapping launch handling, and the source original v6.40 TP/FP/FN/TN and aggregate RMSE were checked identically across all 600 per-lead arm-year results. These categories describe **forecast/event-mask behavior**, not a causal effect of a model architecture.

**Supplementary Table S12.** Source-audited fraction of *all qualified-event-day false negatives* attributable to either mutually exclusive category. Values are ranges across six fixed seed/epoch arms in each GCM. All fractions use pooled original FN counts as denominators; they are **not percentages of all weather days or unique heatwave episodes**.

| Source GCM | Forecast TAS ≤ same-day P95 among event FNs | Forecast TAS > same-day P95 but predicted hot streak length 1–2 among event FNs |
|---|---|---|
| CESM2 | **91.41%–92.52%** | **7.48%–8.59%** |
| CNRM-CM6-1 | **92.73%–93.52%** | **6.48%–7.27%** |

For example, in the fixed seed-11, two-epoch CESM2 arm, the original **131,417** qualified-event-day FN units decomposed into **121,025 same-day nonexceedance** and **10,392 same-day hot but continuity-unqualified** units; in CNRM-CM6-1 the same arm's **65,046** FNs decomposed into **60,832** and **4,214**, respectively. All 12 arm-level fractions were reconstructed from the source-verified 600 lead records, and the separate source replay also generated 10,000 paired whole-calendar-year bootstrap resamples per GCM with identical indices across arms. Source years/launch windows/spatial cells remain dependent, and these fixed-arm fractions do not estimate a population of random neural operators.

**Interpretation.** The dominant **proximate classification reason** for false negatives at this fixed operating point is predicted target-day temperature **not strictly exceeding the local P95**, including for a subset of truth-positive hot days with observed temperature substantially above P95. Forecast-run interruption despite positive target-day predicted exceedance is a smaller, nonzero contributor. This result strengthens the case for examining pointwise P95 exceedance margins, signed forecast bias on *truth-positive event days*, error conditional on season/location, and alternative predeclared warning operating points. It **does not establish that physical or neural-network smoothing causes this bias**, nor does it show that simply adding a post-hoc temperature offset would improve out-of-sample event utility without increasing false alarms. The FNO and Persistence Recall/FPR trade-off must still be judged jointly.

**Source and reproducibility:** [v6.46 original 600-lead forecast/miss re-inference #48388303538](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48388303538), and [v6.46 archived source replay, FN partition percentages and paired-year resampling #48388731798](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48388731798). The source replay produces tables `S12_12arm_FN_decomposition.csv`, `S13_60armlead_FN_decomposition.csv`, and `S14_48armmargin_FN_decomposition.csv`. Neither follow-up reads 1970s original assessment TAS or future SSP targets; no models were trained or post hoc selected.

## Supplementary Results: conditional event-day temperature bias and P95 exceedance margins (v6.47)

**Additional descriptive 2005–2014 Historical follow-up, independent of neither the original 1970s analysis nor model-development inspection.** The v6.46 false-negative partition established that most qualified hot-event-day FNs coincided with a same-day FNO forecast at or below its original 1980–2004 training-only local monthly P95. To characterize the thermal scale of that finding, v6.47 re-ran all twelve separately fitted source-audited FNO checkpoints for the 2005–2014 Historical cohort and calculated **signed temperature errors conditioned on truth-qualified ≥3-day event days within each five-day forecast launch**. Conditional sums were accumulated for all true event-positive units, FNO false negatives, locally below-P95 false negatives, and locally above-P95-but-continuity-unqualified false negatives, separately by lead and observed exceedance margin. All **600 source arm × year × lead** records reproduce v6.46's earlier event counts and source v6.40's annual metrics; finite-precision differences in recomputed continuous RMSE/Bias were bounded by 2×10⁻⁵ K, whereas original integer event counts were required to match exactly.

**Supplementary Table S15.** Conditional forecast bias (predicted minus reference TAS) on **all truth-qualified persistent hot-event-day/cell units**, pooled within each GCM's ten already inspected summers; minima/maxima represent the six fixed seed/epoch arm configurations, not uncertainty intervals.

| GCM | FNO conditional event-day bias (K), six-arm range | Same-origin Persistence bias (K) | Actual event-day mean temperature above training P95 (K) | FNO predicted temperature relative to P95 (K), six-arm range |
|---|---:|---:|---:|---:|
| CESM2 | −1.264 to −1.117 | −0.892 | +0.834 | −0.430 to −0.283 |
| CNRM-CM6-1 | −1.428 to −1.294 | −1.035 | +0.770 | −0.658 to −0.524 |

Every fixed FNO arm had a **more negative signed temperature bias than Persistence on exactly the same truth-qualified event-day sample**. For example, in the CESM2 seed-11/two-epoch arm, FNO event-day mean error was **−1.208 K**, Persistence **−0.892 K**, and FNO mean predicted temperature was **0.374 K below** its corresponding local P95, whereas the original observed event-day sample was, on average, **0.834 K above** P95. In CNRM-CM6-1 seed-11/two-epoch, corresponding values were **−1.330 K**, **−1.035 K**, **−0.560 K**, and **+0.770 K**, respectively.

Conditioning further on **FNO-selected false negatives** gives more negative FNO errors (CESM2 approximately **−2.18 to −1.99 K**, CNRM-CM6-1 **−2.23 to −1.98 K** across the six fixed arms). This group is **selected by the model's own event detection failure** and consequently cannot be used as an independent unbiased estimate of its performance relative to Persistence. The common truth-qualified event-day sample in Table S15 is better suited for an identical-sample model comparison; neither grouping yields a causal explanation for the difference.

**Interpretation and limits.** Together with v6.46, these data support a *proximate threshold-crossing explanation*: predicted temperatures on persistent truth-event days are sufficiently low relative to the fixed P95 that event detection is strongly affected. They do **not** establish whether this originates from smoothing, regression toward a mean, lead-dependent drift, optimization limits, coarse-grid averaging, or other factors. The six model arms are fixed, the event windows overlap, and the 2005–2014 Historical dataset has been inspected previously; descriptive calendar-year paired-bootstrap intervals do not eliminate interannual serial correlation or enable future-SSP conclusions. The lead-specific and observed-margin stratification tables are source archived, but a strong mechanistic/counterfactual assertion would require independent controlled validation.

**Reproducibility:** [v6.47 original model inference and exact count validation #48393811220](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48393811220); [v6.47 source-replayed conditional temperature sums and paired-year intervals #48394039140](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48394039140). Supplementary archives: `S15_conditional_event_bias_12arms.csv`, `S16_conditional_event_bias_5leads.csv`, and `S17_conditional_event_bias_P95_margins.csv`. No 1970s original assessment TAS or future SSP target TAS was read, and no model was retrained.

## Supplementary Results: editorial figures and lead-dependent event-day underprediction (v6.48)

**Source-authenticated publication figure package, separate from the original 1970s Historical-primary cohort.** Based exclusively on the successfully archived v6.47 statistical summary of previously inspected 2005–2014 Historical data, we generated **Supplementary Figure S1** (five-lead conditional event-day signed temperature bias) and **Supplementary Figure S2** (conditional bias stratified by observed target-day temperature above training-only monthly P95). Both show CESM2 and CNRM-CM6-1 separately, preserve the six fixed FNO initialization/training-budget trajectories, and show one common-source Persistence comparator. They do not imply six independent climate-model realizations or new forward-chronological validation.

**Supplementary Table S18.** Mean forecast-minus-reference temperature bias (K) conditional on the identical truth-qualified persistent-hot-event-day/cell sample, with FNO min–max across six fixed seed/epoch arms and a single source-matched Persistence value for each GCM/lead.

| Forecast lead | CESM2 FNO bias range (K) | CESM2 Persistence bias (K) | CNRM-CM6-1 FNO bias range (K) | CNRM-CM6-1 Persistence bias (K) |
|---|---|---:|---|---:|
| Day 1 | −0.595 to −0.529 | −0.401 | −0.663 to −0.591 | −0.463 |
| Day 2 | −1.106 to −0.983 | −0.789 | −1.255 to −1.127 | −0.912 |
| Day 3 | −1.398 to −1.233 | −0.991 | −1.590 to −1.417 | −1.141 |
| Day 4 | −1.575 to −1.387 | −1.129 | −1.777 to −1.619 | −1.309 |
| Day 5 | −1.580 to −1.353 | −1.064 | −1.769 to −1.576 | −1.247 |

All **60 GCM × seed × epoch × lead** FNO signed temperature biases were more negative than the corresponding same-event-mask Persistence biases. Conditional FNO underprediction increased in magnitude through later recursive leads, although the five-day sequence was not strictly monotonic in every individual model arm. Figure 3 additionally visualizes conditional errors by observed P95-margin class, **not** by predicted-temperature bins, thereby avoiding outcome-defined threshold groups. These are **descriptive** changes on overlapping forecast-origin windows and ten previously seen summers per source GCM, with model-specific values not independent across seeds.

**Supplementary Figure S1 caption.** *Conditional temperature bias by five-day forecast lead in two CMIP6 Historical sources, 2005–2014.* Each FNO trace corresponds to one of three fixed seeds and one of two fixed training budgets; dashed black line is same-origin Persistence on the identical truth-qualified event-day cohort. Negative bias means forecast temperature falls below reference temperature on true event days. This figure is **not** an overall-temperature or future SSP forecast-skill curve.

**Supplementary Figure S2 caption.** *Event-conditioned FNO and Persistence signed temperature bias by observed temperature above the training-only monthly-local P95 threshold.* Fixed source/arm traces, bins 0–0.5, 0.5–1, 1–2 and ≥2 K observed excess, and the same truth-qualified ≥3-day event criterion. These differences do not identify a specific neural smoothing or causal mechanism.

**Source figures and manifest:** [v6.48 original-source publication figure CI #48395431493](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48395431493), artifact `e1-v648-source-authenticated-conditional-event-bias-publication-PNG-SVG-NO-SSP`, `Fig2_event_day_bias_by_forecast_lead.png/.svg`, `Fig3_event_day_bias_by_P95_intensity.png/.svg` and SHA256 source manifest `v648_source_verified_figure_manifest.json`. The plot input was independently audited v6.47 Historical data; **no new weather TAS, 1970s primary target outcomes or prospective SSP target arrays were read**.

## Publication figure numbering convention

The existing v6.48 archived plot source filenames retain their original machine-readable names `Fig2_event_day_bias_by_forecast_lead.*` and `Fig3_event_day_bias_by_P95_intensity.*` for strict provenance. In **this v6.49 editorial submission split**, these already-inspected 2005–2014 Historical diagnostics are referred to as **Supplementary Figure S1** (lead-dependent bias) and **Supplementary Figure S2** (P95 observed-intensity bias), respectively. These are not Figures 2 and 3 of the **1970s primary main-paper experimental result**, and no primary Figure 1 is falsely claimed to exist. Plot renumbering is editorial only, not a change to source data, curves or model evaluation.

## Supplement limitations and reproducibility

All model arms use two source GCMs and only ten already inspected Historical summers per source. Spatial cell/forecast-window scores are highly correlated; no comparison among 120 annual model-arm observations is an independent 120-sample inference. The conditional temperature bias and P95-margin diagnostics classify source forecast behavior and do **not** establish physical spectral smoothing or causal architecture effects. The cross-year block bootstraps assume exchangeability or impose artificial wraparound. The original source 1970s frozen operating-policy results and bootstraps remain distinct. There has been **no 2060s SSP independent generalization test**; the old AWI/BCC/CAMS source cross-version audit remains **81/84** and is not included here.

