# Event-Recall Deficits of Frozen Fourier Neural Operators Relative to Persistence in Early-Historical CMIP6 Summer Temperature Forecasts

**v6.49 — focused submission-draft candidate (9 December 2026). NOT SUBMITTED; reference/archival and reviewer gates remain open.**

## Abstract

**Motivation.** Continuous-temperature forecast accuracy and persistent-event detection measure different aspects of model behavior; superiority under one metric does not logically imply superiority under the other. This study evaluates event detection without claiming that the tested FNO has a demonstrated aggregate RMSE advantage in the same 1970s cohort. We assess the extent to which a Fourier neural operator (FNO) trained on Historical climate-simulation temperatures can identify persistently hot forecast days relative to a simple same-origin Persistence baseline.

**Methods.** For two CMIP6 source simulations (CESM2 r10i1p1f1 gn; CNRM-CM6-1 r1i1p1f2 gr), fixed two-epoch FNOs were trained on 1980–2004 Historical June–August daily near-surface temperature fields, spatially averaged from native grids into 24×36 and 16×32 grids, respectively. Local monthly P95 thresholds were determined from the same training summers and never refitted on assessment data. Five-day recursive forecasts and same-origin Persistence were compared for 87 overlapping launch dates in each summer of 1970–1979. A positive event day belonged to at least three consecutive days strictly exceeding P95 within its individual five-day launch. A five-candidate fixed FNO temperature-offset policy was selected using 1960–1969 only, constrained by contemporaneous Persistence false-positive rate (FPR); the frozen FNO offset was zero K for both source GCMs, while Persistence remained unshifted. FNO-minus-Persistence event-rate contrasts used within-model paired calendar-year bootstrap resampling (10,000 draws). All model results are retrospective, source-GCM-simulated temperatures.

**Results.** In CESM2 the pooled FNO versus Persistence event Recall was 26.62% versus 38.14% (difference **−11.53 percentage points**, paired-year 95% bootstrap interval **[−13.93, −7.84]**). CNRM-CM6-1 Recall was 29.12% versus 42.83% (difference **−13.71 points [−15.60, −11.18]**). The frozen FNO detected a smaller share of qualifying hot-event days in all ten Historical summers of each source GCM. Relative FPR was also lower: −0.42 and −0.90 points, respectively. Precision was lower in CESM2 but slightly higher in CNRM-CM6-1.

**Conclusions.** In these two fixed Historical experiments, lower FNO false-alarm rates were associated with markedly lower persistent-hot-day Recall under the 1960s-selected operating rule. This negative-baseline comparison motivates reporting event detection and false alarms alongside continuous forecast skill; it neither establishes the mechanism behind missed events nor measures future SSP-era generalization.

**Keywords:** Fourier neural operator; CMIP6; persistence forecast; heat extremes; event recall; reproducibility; temporal distribution transfer.

## 1. Introduction

Fourier neural operators offer a spectral-operator approach to learning spatial field mappings (Li et al., 2021). The CMIP6 ensemble provides reproducible Historical climate-simulation trajectories (Eyring et al., 2016), while weather-forecasting benchmark practice emphasizes explicitly defined lead-time and reference-model comparisons (Rasp et al., 2020). Their suitability for a downstream extreme-event use case, however, depends on preserving the chronology of threshold exceedance, not simply a domain-averaged temperature metric. A qualifying multi-day event can be disrupted by small prediction differences near a local climatological threshold. This warrants a paired comparison against Persistence with identical input dates, future leads, reference thresholds and scoring units.

The present study poses a narrowly testable question: **does a fixed Historical-trained coarse-grid FNO improve the fraction of persistent hot-event days detected compared with same-origin Persistence when transferred to an earlier Historical decade?** This is not an attempt to claim operational warning skill or observed future temperatures. Historical 1960–1979 and training 1980–2004 belong to distinct source years, but the assessment **chronologically predates training** and source-temperature QC already examined parts of the assessment period; it is not a forward-chronological blind deployment test.

**Position relative to closely adjacent research.** WeatherBench 2 established a broad evaluation framework for AI weather systems and operational-style benchmarking, not the same two-CMIP6-source Historical backwards-transfer event criterion (Rasp et al., 2024). More importantly, Baiman, Barnes and Mahesh (2025) directly investigated how a spherical Fourier neural operator learns extreme-weather events, including heatwaves, over successive training checkpoints. That work makes this manuscript's training-budget limitation and lack of converged SFNO baselines especially important; our narrow contribution is the **source-locked, three-consecutive-day event-mask and FPR-constrained Persistence comparison**, not the general discovery that AI weather models can mispredict extremes. The SFNO study and the present small coarse-grid FNO use different architectures, datasets, forecast tasks and metrics; neither constitutes a numerical replication of the other. An exhaustive novelty search remains incomplete.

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

### 2.4.1 Original calibration frontier and limits of alarm-rate comparability (v6.51)

An independent byte-authenticated replay of the original 1960–1969 v6.24/v6.25 five-offset tables confirms that **three of five fixed FNO offsets** were feasible under the one-sided FPR ceiling in each source GCM and that the fixed 0 K offset selected by the original rule was identical under all ten leave-one-calendar-year-out calibration decisions. At this operating point, the original 1960s FNO FPR was **2.0647% against Persistence 2.2342% (CESM2)**, and **1.3749% against Persistence 2.1109% (CNRM-CM6-1)**. No tested grid offset produced an FPR *exactly equal* to Persistence in either source. The selected 0 K operating point is therefore **FPR-ceiling-constrained, not FPR-matched**; FNO and Persistence have different observed alert rates. This rule is source-only and was frozen before the 1970s event-score assessment, but the underlying retrospective experiment is not a prospective preregistered trial. A continuous equal-FPR interpolated operating point, a ROC/precision–recall curve over independently calibrated thresholds, or decision-utility superiority **has not been estimated**. The 1970s target years were **not** used to retune offsets. Original source [v6.51 calibration replay #48599721554](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48599721554).

### 2.5 Reproducibility and source integrity

Original source-native Historical temperature chunks were previously verified against archived data fingerprints when training, fitting P95 and obtaining original model inference and confusion arrays. For this manuscript, the original v6.26 output JSON is identified by byte-level SHA256 and the source v6.27 JSON stores that fingerprint. GitHub Actions v6.33 **exactly recomputed** the original 20 source-year confusion-derived rates and deterministic paired-year Bootstrap output from archived JSON; v6.34 generated manuscript tables from the same authenticated archive. These later statistical replays **do not reconstruct the raw forecast-temperature arrays** or independently rerun the entire original training pipeline.

## 3. Results

### 3.1 Original 1970s event-class prevalence and score denominators

The original v6.26/v6.27 source-archived confusion counts, independently authenticated by the v6.38 exact-statistics replay, show that *qualified persistent event-positive forecast-day/cell/launch units* were scarce in both model-specific 1970–1979 assessments:

| Historical source GCM | Original scored units over ten summers | Truth-qualified event-positive units | Original event-positive prevalence (%) | FNO true-positive units | Persistence true-positive units | Extra FNO missed event-positive units |
|---|---:|---:|---:|---:|---:|---:|
| CESM2 | 3,758,400 | 36,994 | 0.98430 | 9,847 | 14,111 | 4,264 |
| CNRM-CM6-1 | 2,227,200 | 25,091 | 1.12657 | 7,307 | 10,746 | 3,439 |

These are **dependent launch-day/cell scoring units** (87 overlapping launch origins × five leads × source-specific coarse-grid cells × ten summers), **not** distinct observed heatwave episodes, independent trials, or unique calendar-day cases. Thus extreme class imbalance is material to interpretation of pooled Precision and FPR. The original v6.38 archive SHA256 is `3c19e0dba09c223ba29831f516250fc71af63c37cc68b80b41e0ea04dd87c9f5`; exact values were re-extracted under [v6.49 original-source provenance CI #48398187772](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48398187772). These numbers describe the original selected-offset **1970s primary cohort**, not the distinct 2005–2014 training-sensitivity population. The original source-locked v6.50 alert audit additionally recovered the following **model-predicted positive units** and false-positive counts:

| Model / source GCM | Predicted-positive scoring units (TP + FP) | False positives (FP) | Predicted-positive fraction of all scored units |
|---|---:|---:|---:|
| CESM2 FNO | 102,157 | 92,310 | 2.7181% |
| CESM2 Persistence | 121,968 | 107,857 | 3.2452% |
| CNRM-CM6-1 FNO | 41,905 | 34,598 | 1.8815% |
| CNRM-CM6-1 Persistence | 65,204 | 54,458 | 2.9276% |

All counts are reproduced from the **original 1970s v6.26/v6.27** source-archived full confusion matrices by the [v6.50 exact-alert-count audit #48408505747](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48408505747) and were *not inferred by reversing rounded Precision/FPR percentages*. Predicted positives are overlapping forecast-day/cell/launch assignments, **not unique issued warnings**. This demonstrates marked class imbalance and different observed alert propensities at the preselected zero-K operating point. A permanent independent data release remains outstanding.

### 3.2 FNO event Recall falls below Persistence in both Historical source GCMs

| Source GCM | Model | Recall (%) | Precision (%) | FPR (%) |
|---|---|---:|---:|---:|
| CESM2 | FNO | 26.6178 | 9.6391 | 2.4805 |
| CESM2 | Persistence | 38.1440 | 11.5694 | 2.8983 |
| CNRM-CM6-1 | FNO | 29.1220 | 17.4371 | 1.5711 |
| CNRM-CM6-1 | Persistence | 42.8281 | 16.4806 | 2.4730 |

All comparisons use the frozen v6.25 FPR-constrained **zero-K** offset. Frozen FNO Recall was lower in **10/10 source summers for CESM2** and **10/10 for CNRM-CM6-1**. The event-day miss fraction equals `1−Recall` by definition for the specified scored units; this is **not** the fraction of distinct physical heatwave episodes fully missed.

### 3.3 Year-paired descriptive uncertainty

| Source GCM | Metric | FNO − Persistence (percentage points) | Paired-year 95% bootstrap interval |
|---|---|---:|---|
| CESM2 | Recall | −11.5262 | [−13.9307, −7.8388] |
| CESM2 | Precision | −1.9303 | [−2.7258, −1.0575] |
| CESM2 | FPR | −0.4178 | [−0.7166, −0.1423] |
| CNRM-CM6-1 | Recall | −13.7061 | [−15.5961, −11.1831] |
| CNRM-CM6-1 | Precision | +0.9565 | [+0.0035, +2.0262] |
| CNRM-CM6-1 | FPR | −0.9019 | [−1.0513, −0.7560] |

The event operating points traded **lower FPR for lower Recall** in both sources. Unlike Recall and FPR, the direction of Precision was not consistent across models. The narrow positive lower bound for CNRM Precision should not be read as strong population-level evidence: two sources and ten paired years per source are insufficient for that interpretation.

### 3.4 Sensitivity of scientific claims to evidence provenance

The frozen-selected 1970s assessment is **internal Historical retrospective transfer**. The 1970s TAS had already been inspected for basic data quality, and the assessment dates precede original FNO training. Independent source-year uncertainty was assessed within each GCM only. The 2040/2050 AWI/BCC/CAMS exploration is not a direct replication of this task. No 2060–2069 SSP245/SSP585 TAS target forecast was evaluated in these analyses. A separate legacy 84-row source-equivalence comparison for the original older SSP cohort remains **81/84, failed**; the present Historical numerical audit neither repairs nor conceals that discrepancy.

### 3.5 Separate exploratory training and error-conditional sensitivity (not pooled with primary)

A distinct **previously inspected 2005–2014 Historical** experiment trained twelve new FNO checkpoints (two GCMs × three fixed seeds × two fixed epoch budgets, 2 and 6) on the same 1980–2004 Historical training interval. For all twelve configurations, qualified-event Recall was lower than Persistence under a fixed zero-K offset, with source-specific gaps ranging from **−21.16 to −12.47 percentage points (CESM2)** and **−20.04 to −13.27 (CNRM-CM6-1)**. Under 10,000 whole-calendar-year paired bootstrap resamples per GCM, the descriptive 95% intervals for all twelve gaps were negative; the result remained negative using sensitivity blocks of two and three consecutive years. These analyses are **retrospective descriptive sensitivity**, not prospective validation, and they employ new checkpoints and a different target decade than the 1970s primary study.

A source-authenticated five-lead follow-up found lower FNO **five-lead-aggregated temperature RMSE** but lower event Recall than Persistence for all **120 GCM–model–year comparisons**. In event false negatives, same-day forecast temperature at or below the fixed monthly P95 accounted for **91.41–92.52% (CESM2)** and **92.73–93.52% (CNRM-CM6-1)**, with the remainder having an above-P95 same-day forecast but a run of only one or two forecast hot days. Conditional on all truth-qualified hot-event-day/cell units, FNO mean temperature bias ranged from **−1.264 to −1.117 K (CESM2)** and **−1.428 to −1.294 K (CNRM-CM6-1)**, compared with same-origin Persistence at **−0.892 K and −1.035 K**, respectively. These conditional diagnostics are selection- and event-definition-dependent and **do not identify causal smoothing or architecture effects**. Full source-arm/lead/threshold-margin tables, CIs and two publication figures are in the separately archived Supplementary Results companion. They must not be pooled with the original v6.26/v6.27 1970s confidence intervals.

## 4. Discussion

**Negative baseline result and policy dependence.** A simple same-origin Persistence forecast identified more above-threshold persistent hot-event days than the fixed FNO under the **1960s FPR-constrained, zero-K policy**. Because the selection rule enforces a one-sided FPR ceiling but **does not match FPR exactly** to Persistence in the calibration decade (Section 2.4.1), the resulting Recall deficit must be interpreted jointly with that rule; it is not a policy-free ranking of the two model families. The finding cautions against treating an attractive continuous emulator score as sufficient evidence for downstream event fidelity. It does not imply all FNO architectures, loss functions, spatial scales or thresholds necessarily underperform Persistence.

**Detection–false alarm trade-off.** Lower FNO FPR and Recall in both GCMs suggest that the chosen event operating point is conservative in the narrow evaluated metric sense. That result should not be treated as evidence of a causal smoothing mechanism: evaluating smoothing would require additional temporal-spectrum, forecast-bias, exceedance-margin and full-episode continuity analyses. Changing the offset or event policy may alter the relative metrics but must be selected without inspecting the evaluation targets.

**Important constraints.** Event prevalence and class imbalance can vary substantially across GCMs and summers, so pooled Precision must be interpreted alongside the observed-event positive fraction and the number of predicted event-positive units. The original-source archived-count audit (v6.38) passed and the exact event-positive denominators and prevalence estimates are reported in Section 3.1. A permanent archive of original counts and predicted-positive totals remains necessary before submission. Original coarse-cell averaging reduces spatial-detail information; FNO architecture and computational training effort were intentionally limited. Two source GCMs are not independent samples of the broad climate-model family. Overlapping forecast windows yield dependent confusion contributions. The year-paired bootstrap does not account for between-year serial correlations, checkpoint uncertainty or multiple-metric inference. The original v6.13 Historical-primary checkpoints use one fixed seed and two epochs; the separate v6.39–v6.42 sensitivity assessment shows lower FNO Recall across three seeds and two epoch budgets in the previously inspected 2005–2014 cohort, but does not establish architectural or prospective robustness. Moreover, the older Historical assessment predates training, so extrapolation to future warming cannot be established by temporal chronology alone. The study uses source-GCM-simulated TAS, not observed extreme-temperature risk. Neither the 2040/2050 exploratory SSP source conditions nor the untouched 2060s SSP candidates have been promoted to a blind future out-of-distribution test.

## 5. Conclusions

For frozen, historically trained coarse-grid FNOs evaluated on earlier simulated Historical summers, the 1960s-selected zero-K policy resulted in lower Recall and lower false-positive rate than same-origin Persistence in CESM2 and CNRM-CM6-1. The original within-GCM 1970s estimates were reproducible from authenticated archived confusion results, with all ten paired summers per model showing lower FNO Recall. This is a **negative retrospective event-fidelity benchmark**, not a measured 2060s climate-change effect, proof of model smoothing or a claim of universal neural-operator failure. The central practical implication is that persistent-event Recall, Precision and FPR merit explicit reporting beside temperature-error metrics.

## Data and code availability; editorial gates

Exact original 1970–1979 source GCM confusion tables and paired-year bootstrap outputs are preserved by GitHub Actions [v6.26](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699), [v6.27](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766), [v6.33](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368279528) and [v6.34](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48369505105). The separately inspected 2005–2014 multi-seed experiments and figures are documented in [Supplementary Results](CLIMATE_SHIFT_FNO_HISTORICAL_SUPPLEMENT_V649_2026-12-09.md), with source-verified CI. GitHub Actions artifact retention is finite; a permanent independently archived release and machine-readable source/checkpoint manifests are **NOT YET complete**.

**Editorial submission gates still open:** complete and review all literature citations and related work; provide permanent DOI/dependency locks/source dataset access and trained checkpoint retention; specify authors/affiliations/ethics/conflicts/funding and journal formatting; address the backward chronology and non-blind target inspection; independent methodological review; make no claims of observed heatwave risks, distinct physical events, future SSP generalization or universal neural-operator ranking. **Status: NOT READY FOR FORMAL SUBMISSION.**

**v6.52 author-review note:** Submission-facing Data Availability and Code Availability wording and the approved-release requirements are drafted in [v6.52 Deposit Readiness and Reviewer Response](../docs/E1_V652_DEPOSIT_READINESS_REFERENCES_AND_REVIEWER_RESPONSE_2026-12-10.md). The [deposit metadata JSON](../deposit/v652_zenodo_metadata_DRAFT_NOT_FOR_AUTOMATIC_PUBLICATION.json) intentionally contains no authors, license or DOI and is explicitly **blocked from publication pending factual human approval**. The temporary v6.50 GitHub Actions ZIP remains nonpermanent. No manuscript or research-data DOI is claimed.

## References (source-verified core citations; bibliography not yet comprehensive)

1. Li, Z., Kovachki, N., Azizzadenesheli, K., Liu, B., Bhattacharya, K., Stuart, A. & Anandkumar, A. (2021). *Fourier Neural Operator for Parametric Partial Differential Equations*. International Conference on Learning Representations (ICLR). https://openreview.net/forum?id=c8P9NQVtmnO
2. Eyring, V., Bony, S., Meehl, G. A., Senior, C. A., Stevens, B., Stouffer, R. J. & Taylor, K. E. (2016). Overview of the Coupled Model Intercomparison Project Phase 6 (CMIP6) experimental design and organization. *Geoscientific Model Development*, **9**, 1937–1958. https://doi.org/10.5194/gmd-9-1937-2016
3. Rasp, S., Dueben, P. D., Scher, S., Weyn, J. A., Mouatadid, S. & Thuerey, N. (2020). WeatherBench: A Benchmark Data Set for Data-Driven Weather Forecasting. *Journal of Advances in Modeling Earth Systems*, **12**, e2020MS002203. https://doi.org/10.1029/2020MS002203

4. Rasp, S. et al. (2024). WeatherBench 2: A Benchmark for the Next Generation of Data-Driven Global Weather Models. *Journal of Advances in Modeling Earth Systems*, **16**(6), e2023MS004019. https://doi.org/10.1029/2023MS004019
5. Baiman, R., Barnes, E. A. & Mahesh, A. (2025). *How does an AI Weather Model Learn to Forecast Extreme Weather?* arXiv preprint, arXiv:2509.10639. https://arxiv.org/abs/2509.10639

**Citation status:** Metadata for the five references above were checked against original publisher/conference records on 9 December 2026. These references establish background only; they do not claim prior empirical confirmation of the particular 1970s experiment. The literature review remains incomplete, including further work on operational heatwave verification and neural forecast warning skill; no comprehensive novelty search or journal-specific final format has been performed.
