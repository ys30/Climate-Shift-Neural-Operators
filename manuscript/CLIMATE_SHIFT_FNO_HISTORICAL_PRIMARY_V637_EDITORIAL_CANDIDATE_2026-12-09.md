# Event-Recall Deficits of Frozen Fourier Neural Operators Relative to Persistence in Early-Historical CMIP6 Summer Temperature Forecasts

**v6.37 — focused primary-Historical manuscript candidate, 9 December 2026.**  
**Status: NOT SUBMITTED; NOT submission-ready.** This is a distinct editorial candidate, not a replacement for the full AWI/BCC/CAMS exploratory draft. Scientific numbers below are from verified source-archived v6.26/v6.27 Historical statistics, subsequently reproduced by CI v6.33/v6.34. Final author metadata, bibliography, permanent research-data archive and independent methodological review remain outstanding.

## Abstract

**Motivation.** Continuous-temperature forecast accuracy and persistent-event detection measure different aspects of model behavior; superiority under one metric does not logically imply superiority under the other. This study evaluates event detection without claiming that the tested FNO has a demonstrated aggregate RMSE advantage in the same 1970s cohort. We assess the extent to which a Fourier neural operator (FNO) trained on Historical climate-simulation temperatures can identify persistently hot forecast days relative to a simple same-origin Persistence baseline.

**Methods.** For two CMIP6 source simulations (CESM2 r10i1p1f1 gn; CNRM-CM6-1 r1i1p1f2 gr), fixed two-epoch FNOs were trained on 1980–2004 Historical June–August daily near-surface temperature fields, spatially averaged from native grids into 24×36 and 16×32 grids, respectively. Local monthly P95 thresholds were determined from the same training summers and never refitted on assessment data. Five-day recursive forecasts and same-origin Persistence were compared for 87 overlapping launch dates in each summer of 1970–1979. A positive event day belonged to at least three consecutive days strictly exceeding P95 within its individual five-day launch. A five-candidate fixed FNO temperature-offset policy was selected using 1960–1969 only, constrained by contemporaneous Persistence false-positive rate (FPR); both models selected a zero-K offset. FNO-minus-Persistence event-rate contrasts used within-model paired calendar-year bootstrap resampling (10,000 draws). All model results are retrospective, source-GCM-simulated temperatures.

**Results.** In CESM2 the pooled FNO versus Persistence event Recall was 26.62% versus 38.14% (difference **−11.53 percentage points**, paired-year 95% bootstrap interval **[−13.93, −7.84]**). CNRM-CM6-1 Recall was 29.12% versus 42.83% (difference **−13.71 points [−15.60, −11.18]**). The frozen FNO detected a smaller share of qualifying hot-event days in all ten Historical summers of each source GCM. Relative FPR was also lower: −0.42 and −0.90 points, respectively. Precision was lower in CESM2 but slightly higher in CNRM-CM6-1.

**Conclusions.** In these two fixed Historical experiments, lower FNO false-alarm rates were associated with markedly lower persistent-hot-day Recall under the 1960s-selected operating rule. This negative-baseline comparison motivates reporting event detection and false alarms alongside continuous forecast skill; it neither establishes the mechanism behind missed events nor measures future SSP-era generalization.

**Keywords:** Fourier neural operator; CMIP6; persistence forecast; heat extremes; event recall; reproducibility; temporal distribution transfer.

## 1. Introduction

Fourier neural operators are attractive climate emulators because their learned spatial transformations can produce efficient field-to-field forecasts. Their suitability for a downstream extreme-event use case, however, depends on preserving the chronology of threshold exceedance, not simply a domain-averaged temperature metric. A qualifying multi-day event can be disrupted by small prediction differences near a local climatological threshold. This warrants a paired comparison against Persistence with identical input dates, future leads, reference thresholds and scoring units.

The present study poses a narrowly testable question: **does a fixed Historical-trained coarse-grid FNO improve the fraction of persistent hot-event days detected compared with same-origin Persistence when transferred to an earlier Historical decade?** This is not an attempt to claim operational warning skill or observed future temperatures. Historical 1960–1979 and training 1980–2004 belong to distinct source years, but the assessment **chronologically predates training** and source-temperature QC already examined parts of the assessment period; it is not a forward-chronological blind deployment test.

This paper intentionally **excludes** the previously explored AWI/BCC/CAMS 2040/2050 SSP source experiments from its pooled denominators, results and inference. Those experiments use different checkpoints, native spatial grids, forecast-time definitions and native-area weighting. They remain described in a separate exploratory working draft.

## 2. Methods

### 2.1 Simulated sources, spatial scale and temporal splits

Source members are CESM2 (`r10i1p1f1`, `gn`; native grid 192×288) and CNRM-CM6-1 (`r1i1p1f2`, `gr`; native grid 128×256). Original daily near-surface air-temperature fields (TAS, K) are pooled by fixed nonoverlapping 8×8 spatial means to 24×36 or 16×32 cells. These averages are **not native-resolution maximum-temperature observations**, and their exceedance events cannot be interpreted as observed human heat exposure.

Train FNO parameters and fit per-calendar-month per-cell P95 on Historical JJA of **1980–2004** (25 summers). The already inspected **2005–2014** Historical decade was used for descriptive early-model checks but is not the source of the calibration operating point in this test. Apply the predeclared offset-selection procedure to **1960–1969** (10 summers) and a selected, frozen offset only to **1970–1979** (10 summers). Each year consists of 92 JJA days, with 87 eligible five-day recursive forecast launches and five target lead days per launch. No forecast crosses a summer-year boundary.

### 2.2 Frozen forecast architectures and information parity

Two fixed, GCM-specific v6.13 FNO checkpoints were trained using fixed initial hyperparameters (seed 11, width 8, Fourier modes 4×4, depth 2, two epochs, Adam learning rate 0.002, batch 12), training-only source normalization and no later offset-specific retraining. For each launch day, the FNO predicts recursively for five days, using its own predicted field for each subsequent lead; there is no intermediate reference-day teacher forcing. Persistence carries forward the **same launch-day field** for all five leads. Both models are compared to identical reference target days and coarse cells. This is equal forecast-time information **at inference**, not equivalence in historical learning information.

### 2.3 Training-only hot-event definition

Let `T[g,y,l,d,c]` denote TAS for source GCM `g`, year `y`, five-day launch `l`, lead day `d` and coarse grid cell `c`. Month-specific threshold `q[g,m,c]` is the empirical Historical **1980–2004 training-only 95th percentile** for month `m`. A hot day requires the strict inequality `T > q` at that cell/date. An event-positive target day must belong to a run of **at least three consecutive exceedances within the same five-day launch**. Neighboring, overlapping launches are **never stitched together** to create an event. Predicted event-positive days are obtained analogously from FNO or Persistence and compared with the same target mask.

Each of the 87 overlapping launch windows contributes five forecast-day observations for each coarse cell. Consequently the confusion-table denominator is `87 × 5 × number_of_coarse_cells` per GCM-year: 375,840 forecast-day/cell units for CESM2 and 222,720 for CNRM-CM6-1. These are **dependent repeated forecast-day/cell scores**, not independent weather events. Rates are unweighted by geographical cell area.

### 2.4 Frozen calibration and metrics

Only on 1960–1969, compare fixed additive FNO forecast-temperature offsets of −1, −0.5, 0, +0.5 and +1 K; disallow candidates with FNO pooled FPR above same-period Persistence FPR, then maximize FNO Recall among candidates meeting that condition. The archived v6.25 policy selected **0 K** for both GCMs, stable under leave-one-year-out selection in each source. 1970–1979 event outcomes were not used to select among those offsets. The calibration budget itself uses a fixed reference comparison, but no application-specific warning-cost ratio is claimed.

For each source-year and model, tabulate TP, FP, FN and TN on qualified event-day masks; calculate `Recall = TP/(TP+FN)`, `Precision = TP/(TP+FP)`, and `FPR = FP/(FP+TN)`, with undefined zero-denominator rates retained as missing, not zero. Pooled counts give the source-specific 1970s rates. A deterministic **10,000-replicate calendar-year paired bootstrap** resamples the same 10 years for FNO and Persistence within each GCM and recomputes the pooled-rate differences. Years are the resampling blocks; we do not count neighboring forecast launches, spatial cells, SSP paths or model seeds as independent replicates. Bootstrap intervals do not model temporal dependence across summer years or generalize across a population of GCMs.

### 2.5 Reproducibility and source integrity

Original source-native Historical temperature chunks were previously verified against archived data fingerprints when training, fitting P95 and obtaining original model inference and confusion arrays. For this manuscript, the original v6.26 output JSON is identified by byte-level SHA256 and the source v6.27 JSON stores that fingerprint. GitHub Actions v6.33 **exactly recomputed** the original 20 source-year confusion-derived rates and deterministic paired-year Bootstrap output from archived JSON; v6.34 generated manuscript tables from the same authenticated archive. These later statistical replays **do not reconstruct the raw forecast-temperature arrays** or independently rerun the entire original training pipeline.

## 3. Results

### 3.1 FNO event Recall falls below Persistence in both Historical source GCMs

| Source GCM | Model | Recall (%) | Precision (%) | FPR (%) |
|---|---|---:|---:|---:|
| CESM2 | FNO | 26.6178 | 9.6391 | 2.4805 |
| CESM2 | Persistence | 38.1440 | 11.5694 | 2.8983 |
| CNRM-CM6-1 | FNO | 29.1220 | 17.4371 | 1.5711 |
| CNRM-CM6-1 | Persistence | 42.8281 | 16.4806 | 2.4730 |

All comparisons use the frozen v6.25 FPR-constrained **zero-K** offset. Frozen FNO Recall was lower in **10/10 source summers for CESM2** and **10/10 for CNRM-CM6-1**. The event-day miss fraction equals `1−Recall` by definition for the specified scored units; this is **not** the fraction of distinct physical heatwave episodes fully missed.

### 3.2 Year-paired descriptive uncertainty

| Source GCM | Metric | FNO − Persistence (percentage points) | Paired-year 95% bootstrap interval |
|---|---|---:|---|
| CESM2 | Recall | −11.5262 | [−13.9307, −7.8388] |
| CESM2 | Precision | −1.9303 | [−2.7258, −1.0575] |
| CESM2 | FPR | −0.4178 | [−0.7166, −0.1423] |
| CNRM-CM6-1 | Recall | −13.7061 | [−15.5961, −11.1831] |
| CNRM-CM6-1 | Precision | +0.9565 | [+0.0035, +2.0262] |
| CNRM-CM6-1 | FPR | −0.9019 | [−1.0513, −0.7560] |

The event operating points traded **lower FPR for lower Recall** in both sources. Unlike Recall and FPR, the direction of Precision was not consistent across models. The narrow positive lower bound for CNRM Precision should not be read as strong population-level evidence: two sources and ten paired years per source are insufficient for that interpretation.

### 3.3 Sensitivity of scientific claims to evidence provenance

The frozen-selected 1970s assessment is **internal Historical retrospective transfer**. The 1970s TAS had already been inspected for basic data quality, and the assessment dates precede original FNO training. Independent source-year uncertainty was assessed within each GCM only. The 2040/2050 AWI/BCC/CAMS exploration is not a direct replication of this task. No 2060–2069 SSP245/SSP585 TAS target forecast was evaluated in these analyses. A separate legacy 84-row source-equivalence comparison for the original older SSP cohort remains **81/84, failed**; the present Historical numerical audit neither repairs nor conceals that discrepancy.

## 4. Discussion

**Negative baseline result and policy dependence.** A simple same-origin Persistence forecast identified more above-threshold persistent hot-event days than the fixed FNO under the **1960s FPR-constrained, zero-K policy**. Because the selection rule explicitly enforces an FPR ceiling relative to Persistence in the calibration decade, the resulting Recall deficit must be interpreted jointly with that rule; it is not a policy-free ranking of the two model families. The finding cautions against treating an attractive continuous emulator score as sufficient evidence for downstream event fidelity. It does not imply all FNO architectures, loss functions, spatial scales or thresholds necessarily underperform Persistence.

**Detection–false alarm trade-off.** Lower FNO FPR and Recall in both GCMs suggest that the chosen event operating point is conservative in the narrow evaluated metric sense. That result should not be treated as evidence of a causal smoothing mechanism: evaluating smoothing would require additional temporal-spectrum, forecast-bias, exceedance-margin and full-episode continuity analyses. Changing the offset or event policy may alter the relative metrics but must be selected without inspecting the evaluation targets.

**Important constraints.** Event prevalence and class imbalance can vary substantially across GCMs and summers, so pooled Precision must be interpreted alongside the observed-event positive fraction and the number of predicted event-positive units. The original-source archived-count audit (v6.38) passed and provides the year-level event-positive denominators. Exact new prevalence estimates are not reproduced here; the permanent source artifact should accompany submission. Original coarse-cell averaging reduces spatial-detail information; FNO architecture and computational training effort were intentionally limited. Two source GCMs are not independent samples of the broad climate-model family. Overlapping forecast windows yield dependent confusion contributions. The year-paired bootstrap does not account for between-year serial correlations, checkpoint uncertainty or multiple-metric inference. The original v6.13 Historical-primary checkpoints use one fixed seed and two epochs; the separate v6.39–v6.42 sensitivity assessment shows lower FNO Recall across three seeds and two epoch budgets in the previously inspected 2005–2014 cohort, but does not establish architectural or prospective robustness. Moreover, the older Historical assessment predates training, so extrapolation to future warming cannot be established by temporal chronology alone. The study uses source-GCM-simulated TAS, not observed extreme-temperature risk. Neither the 2040/2050 exploratory SSP source conditions nor the untouched 2060s SSP candidates have been promoted to a blind future out-of-distribution test.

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

**Source-authenticated publication figure package, separate from the original 1970s Historical-primary cohort.** Based exclusively on the successfully archived v6.47 statistical summary of previously inspected 2005–2014 Historical data, we generated **Figure 2** (five-lead conditional event-day signed temperature bias) and **Figure 3** (conditional bias stratified by observed target-day temperature above training-only monthly P95). Both show CESM2 and CNRM-CM6-1 separately, preserve the six fixed FNO initialization/training-budget trajectories, and show one common-source Persistence comparator. They do not imply six independent climate-model realizations or new forward-chronological validation.

**Supplementary Table S18.** Mean forecast-minus-reference temperature bias (K) conditional on the identical truth-qualified persistent-hot-event-day/cell sample, with FNO min–max across six fixed seed/epoch arms and a single source-matched Persistence value for each GCM/lead.

| Forecast lead | CESM2 FNO bias range (K) | CESM2 Persistence bias (K) | CNRM-CM6-1 FNO bias range (K) | CNRM-CM6-1 Persistence bias (K) |
|---|---|---:|---|---:|
| Day 1 | −0.595 to −0.529 | −0.401 | −0.663 to −0.591 | −0.463 |
| Day 2 | −1.106 to −0.983 | −0.789 | −1.255 to −1.127 | −0.912 |
| Day 3 | −1.398 to −1.233 | −0.991 | −1.590 to −1.417 | −1.141 |
| Day 4 | −1.575 to −1.387 | −1.129 | −1.777 to −1.619 | −1.309 |
| Day 5 | −1.580 to −1.353 | −1.064 | −1.769 to −1.576 | −1.247 |

All **60 GCM × seed × epoch × lead** FNO signed temperature biases were more negative than the corresponding same-event-mask Persistence biases. Conditional FNO underprediction increased in magnitude through later recursive leads, although the five-day sequence was not strictly monotonic in every individual model arm. Figure 3 additionally visualizes conditional errors by observed P95-margin class, **not** by predicted-temperature bins, thereby avoiding outcome-defined threshold groups. These are **descriptive** changes on overlapping forecast-origin windows and ten previously seen summers per source GCM, with model-specific values not independent across seeds.

**Figure 2 caption.** *Conditional temperature bias by five-day forecast lead in two CMIP6 Historical sources, 2005–2014.* Each FNO trace corresponds to one of three fixed seeds and one of two fixed training budgets; dashed black line is same-origin Persistence on the identical truth-qualified event-day cohort. Negative bias means forecast temperature falls below reference temperature on true event days. This figure is **not** an overall-temperature or future SSP forecast-skill curve.

**Figure 3 caption.** *Event-conditioned FNO and Persistence signed temperature bias by observed temperature above the training-only monthly-local P95 threshold.* Fixed source/arm traces, bins 0–0.5, 0.5–1, 1–2 and ≥2 K observed excess, and the same truth-qualified ≥3-day event criterion. These differences do not identify a specific neural smoothing or causal mechanism.

**Source figures and manifest:** [v6.48 original-source publication figure CI #48395431493](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48395431493), artifact `e1-v648-source-authenticated-conditional-event-bias-publication-PNG-SVG-NO-SSP`, `Fig2_event_day_bias_by_forecast_lead.png/.svg`, `Fig3_event_day_bias_by_P95_intensity.png/.svg` and SHA256 source manifest `v648_source_verified_figure_manifest.json`. The plot input was independently audited v6.47 Historical data; **no new weather TAS, 1970s primary target outcomes or prospective SSP target arrays were read**.

## 5. Conclusions

For frozen, historically trained coarse-grid FNOs evaluated on earlier simulated Historical summers, the 1960s-selected zero-K policy resulted in lower Recall and lower false-positive rate than same-origin Persistence in CESM2 and CNRM-CM6-1. The original within-GCM 1970s estimates were reproducible from authenticated archived confusion results, with all ten paired summers per model showing lower FNO Recall. This is a **negative retrospective event-fidelity benchmark**, not a measured 2060s climate-change effect, proof of model smoothing or a claim of universal neural-operator failure. The central practical implication is that persistent-event Recall, Precision and FPR merit explicit reporting beside temperature-error metrics.

## Supplementary materials and data availability

The authenticated [v6.26 original Historical assessment](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699), [v6.27 paired-year uncertainty](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766), [v6.33 exact statistical archive replay](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368279528) and [v6.34 supplementary source tables](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48369505105) provide archived computation evidence. The v6.34 artifact contains source-locked rate tables, 20 original annual confusion rows and input hashes. These CI artifacts have finite retention; an independently archived permanent dataset/release DOI, exact model checkpoint provenance, full dependency lock and verification of reference metadata are **required before journal submission**.

References: **Working bibliography pending journal-specific verification.** Earlier general FNO/climate-emulator literature and references are retained in the separate [full exploratory manuscript](CLIMATE_SHIFT_FNO_FULL_MANUSCRIPT_WORKING_DRAFT_2026-12-02.md); they must be checked and appropriately cited in this focused text. Authors, affiliation, funding, conflicts and AI assistance declarations are not finalized.

**Submission decision:** Draft is methodologically more focused than the mixed earlier manuscript, but do **not** submit as-is until critical checks (forward-chronological / unseen-target validation if claiming future generalization, original-source event prevalence, training-seed sensitivity, full archival provenance, related-work comparison, evaluation design limitations, and journal suitability) are independently cleared.
