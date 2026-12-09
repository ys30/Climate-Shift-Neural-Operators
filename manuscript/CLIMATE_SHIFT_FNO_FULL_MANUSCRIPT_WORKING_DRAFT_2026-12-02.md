# Persistent Extreme-Temperature Event Fidelity of Historical-Frozen Fourier Neural Operators Under Simulated Climate Shift

**Full manuscript working draft — 2 December 2026**  
**Submission status: NOT submitted.** The title and scientific claims remain provisional. Authors, affiliations, declarations, license, journal-specific formatting, full checkpoint model architecture details and the references must be finalized before submission.

**Evidence scope (updated 9 December 2026):** The core AWI/BCC/CAMS 2040/2050 SSP results are **retrospective exploratory** source-native v5.68 analyses, not prospective target-blind evaluation; the distinct v5.65 ↔ v5.68 strict 84-row source equivalence gate remains **FAILED (81/84 matching)**. A separately trained two-GCM CESM2/CNRM-CM6-1 **1970–1979 Historical** cohort is presented only in the additional source-verified section below. Its v6.26 original assessment, v6.27 paired-year uncertainty, v6.33 exact JSON statistical replay and v6.34 manuscript tables have passed CI. That Historical cohort predates its 1980–2004 FNO training years and is neither blind prospective validation nor evidence of 2060s SSP skill. The two evidence cohorts have different model checkpoints, grids, weighting and forecast-horizon definitions and **must not be pooled**. This manuscript does not claim external observational validation or a new neural-operator architecture.

## Abstract

**Background.** Scientific machine-learning models used with climate simulations are increasingly evaluated beyond their historical training distributions. Aggregate forecast errors, however, need not characterize the ability to detect temporally persistent extreme-temperature events or the false-alarm burden associated with improved detection.

**Methods.** We evaluated frozen, historical-trained Fourier Neural Operator (FNO) forecasts for summer daily-mean near-surface air temperature (TAS) from three independent CMIP6 general circulation model (GCM) sources: AWI, BCC and CAMS. Four correlated future target conditions per GCM combined 2040/2050 with SSP245/SSP585. We compared standard and 4× extreme-tail training weights using cosine-latitude-weighted confusion areas for events defined by at least three consecutive days above Historical-training monthly-local P95 thresholds. A prespecified additive forecast-temperature offset grid (−1, −0.5, 0, +0.5 and +1 K) assessed sensitivity of event Recall and false-positive rate (FPR), without selecting operating points using future labels. The frozen-source experimental data yielded 372 direct-native evaluation records.

**Results.** At the original zero-offset operating point, 4× weighting relative to 1× increased three-day qualified event-day Recall by 3.69, 7.62 and 15.19 percentage points in AWI, BCC and CAMS, accompanied by FPR increases of 0.28, 1.37 and 1.37 points. For the 4× FNO, zero-offset mean Recall/FPR were 76.30%/5.54%, 69.80%/4.45% and 60.24%/2.74%, respectively. At +1 K forecast perturbation, Recall increased to 94.55%, 90.64% and 87.99%, alongside FPR increases to 20.88%, 18.10% and 13.11%. Against a same-condition original Persistence baseline, 4× FNO Recall was **6.70, 15.97 and 18.87 percentage points lower** across AWI, BCC and CAMS; the FPR was higher by **1.45, 1.23 and 0.39 points**, respectively. The incremental benefit of 4× weighting was smaller at +1 K than at 0 K. A separate provenance comparison matched 81 of 84 original reconstructed confusion records; three AWI discrepancies could each be reproduced by changing one threshold-equal float32 prediction by a single unit in the last place, although the historical causal origin remains unverified.

**Additional Historical evidence.** In a separately trained 1970–1979 two-GCM early-Historical retrospective five-day forecast evaluation, frozen CESM2 and CNRM-CM6-1 FNOs had event-day Recall **11.53 and 13.71 percentage points lower than Persistence** under 1960s-selected zero-K offsets, respectively (10/10 summers per GCM). This evidence was independently source-audited at the archived statistical-summary level and was not a blind future SSP test.\n\n**Conclusions.** Persistent-event evaluation exposes detection–false alarm trade-offs and threshold sensitivity that should be reported alongside conventional error metrics when assessing climate-shifted neural forecasts. These are descriptive source-GCM results for simulated daily-mean TAS, not independently calibrated operational warnings or evidence of general skill across a broad climate-model population. The three unresolved cross-version provenance discrepancies prevent a claim of exact equivalence to the older reconstructed audit.

**Keywords:** scientific machine learning; Fourier neural operator; CMIP6; out-of-distribution evaluation; extreme-temperature persistence; false-positive rate; reproducible climate modeling.

## 1. Introduction

Climate-system emulators and statistical surrogates are increasingly used to approximate expensive simulations and to support climate-related analyses. Their scientific utility cannot be inferred from computational speed or average prediction accuracy in isolation: fitness for purpose depends on the variables, temporal scales, and downstream decisions being modeled (Tebaldi et al., 2025). Persistent high-temperature events are particularly relevant because they involve *temporal structure*, not only a distribution of single-day temperature anomalies.

Neural operators provide a flexible modeling framework for learning mappings between functions. Fourier neural operator approaches have been explored for climate downscaling and transfer to unseen spatial upsampling factors (Yang et al., 2024). The development of long-running climate emulators, including LUCIE, adds evidence that neural-operator-based approaches can represent climatological variability and some statistical properties of extremes (Guan et al., 2025). Yet resolution transfer or broad climate-statistical fidelity does not imply that an individual model will correctly identify the same three-day hot periods as its reference climate simulation.

Recent investigations explicitly address extrapolation and distribution shift in climate machine learning. NeuralGCM has been evaluated in hierarchical tests that include idealized uniform-warming forcing responses (Chen et al., 2026), and ACE2 and NeuralGCM have been compared with physics-based models and ERA5 on regional thermodynamic trends and extreme metrics (Rucker et al., 2026). Newer historical-only or no-analog distribution-shift benchmarks also highlight sensitivities of climate foundation models to temporal or forcing changes (Navarro et al., 2026), while seasonal-shift tests have been proposed as a pragmatic measure of climate-emulator robustness (Stanley-Clamp et al., 2026). Consequently, the novelty of the present work is **not** that climate neural networks have never been evaluated under climate shift.

Instead, we focus on an application-level evaluation question that is easy to overlook when comparing only mean squared error or temperature trends: how do training emphasis and numerical operating points influence the overlap of **temporally qualified** extreme-event days, and how much additional false-alarm area accompanies higher detection? A strict event qualification rule, such as at least three consecutive days above a Historical reference percentile, can be sensitive to a single forecast value near threshold. This introduces a source-reproducibility issue as well as a decision-quality issue.

We therefore combine a frozen Historical-training experiment with native-grid future-condition evaluations in three independent CMIP6 GCM sources. Our primary objectives are to (1) quantify persistent-event Recall and native event-day FPR changes associated with extreme-tail weighting, (2) characterize the resulting operating-point sensitivity under prespecified forecast-temperature offsets without fitting these offsets to future outcomes, and (3) audit numerical and source provenance for exact event-mask reproduction. We do not interpret a +1 K forecast perturbation as a physically simulated +1 K warmer climate.

## 2. Materials and methods

### 2.1 Climate sources and evaluation target

Three CMIP6 source models are examined: AWI-CM-1-1-MR (AWI), BCC-CSM2-MR (BCC), and CAMS-CSM1-0 (CAMS). The target is the native-grid summer daily-mean near-surface air-temperature field (TAS). Each original future test condition covers 91 summer days and belongs to one of four year–scenario combinations: 2040/SSP245, 2040/SSP585, 2050/SSP245, or 2050/SSP585.

There are therefore **three independent climate-model sources** and **12 correlated GCM–year–scenario evaluations**. Year, SSP, training seed, native pixels and days must not be counted as independent climate-model replications. The design evaluates simulated future-climate conditions relative to an original Historical-trained reference and does not establish skill on observed daily meteorology.

### 2.2 Frozen model comparisons

The original experiment used frozen historical-trained FNO model checkpoints, with 1× standard and 4× extreme-tail loss-weight configurations and three fixed seeds per configuration, for each GCM and future condition. The model-free persistence forecast is retained as a baseline at its original zero-offset definition. In total, 54 original Historical-only checkpoint identities were source-audited in the associated runs. The original training and validation partitions must be rechecked against the training manifests before journal submission; the experimental source notes describe Historical training and separately selected historical model-selection windows.

A key separation is maintained between model training and evaluation: **no model retraining, checkpoint selection, threshold calibration, or forecast-offset optimization was performed using the future SSP target labels** in the 372-row sensitivity analysis. This distinction supports a leakage-aware retrospective sensitivity test but does not by itself guarantee an optimal or fully calibrated detection policy.

**Prediction lead-time and information parity.** In each source GCM's original contiguous summer reader, the input field \(X_t\) is daily-mean TAS at native day \(t\) and the paired reference \(Y_t\) is TAS at native day \(t+1\). The one-day Persistence baseline is \(\widehat{Y}^{P}_t=X_t\); the frozen FNO prediction is \(\widehat{Y}^{FNO}_t=f_\theta(X_t)\). Both are scored against the same target \(Y_t\) for each of the 91 summer target days, June 2–August 31. Thus model comparison controls the input *time* and reference target, but not historical training information available through FNO weights. Qualifying event days require consecutive positive predictions across the whole test summer and are **verified retrospectively**; this is not a multi-day-ahead warning experiment. [Source-code trace and independent lag-parity audit protocol](../docs/E1_V568_PERSISTENCE_FNO_LEAD_TIME_INFORMATION_PARITY_2026-12-02.md).\n\n### 2.3 Definition of persistent extreme-temperature event days

Let \(T_{tij}\) denote reference daily-mean TAS in kelvin at day \(t\), latitude index \(i\), and longitude index \(j\). Let \(q_{mij}\) denote the fixed original cell-local, calendar-month-specific 95th-percentile temperature threshold derived from the Historical-training reference, for month \(m\). A day is hot when \(T_{tij}>q_{m(t)ij}\), with **strict inequality**.

Define the reference event-day mask \(E_{tij}=1\) only if the day belongs to a contiguous run of **at least three** days satisfying that same-grid-cell exceedance criterion. Define predicted mask \(\widehat E_{tij}\) equivalently from the frozen forecast \(\widehat T_{tij}\). Consecutive hot days are determined within the observed original 91-day window, without borrowing artificial boundary days. This outcome is a *grid-cell event-day classification*, not an object-tracking metric or the number of distinct heatwave episodes.

### 2.4 Weighted event confusion and scores

Let \(w_i=\cos(\phi_i)\), where \(\phi_i\) is latitude in radians. The corresponding area-proportional event confusion terms are:

\[
\mathrm{TP}=\sum_{tij} w_i E_{tij}\widehat E_{tij},\quad
\mathrm{FP}=\sum_{tij} w_i (1-E_{tij})\widehat E_{tij},
\]
\[
\mathrm{FN}=\sum_{tij} w_i E_{tij}(1-\widehat E_{tij}),\quad
\mathrm{TN}=\sum_{tij} w_i (1-E_{tij})(1-\widehat E_{tij}).
\]

The scores are \(\mathrm{Recall}=\mathrm{TP}/(\mathrm{TP}+\mathrm{FN})\), \(\mathrm{Precision}=\mathrm{TP}/(\mathrm{TP}+\mathrm{FP})\), and \(\mathrm{FPR}=\mathrm{FP}/(\mathrm{FP}+\mathrm{TN})\). **FPR is not \(1-\mathrm{Precision}\).** If no predicted positive event days exist, Precision is undefined and not artificially set to zero. When summarizing a GCM and a model arm, we average the 12 correlated source/seed/condition-level rates descriptively rather than silently pooling unrelated GCM-grid cells.

### 2.5 Fixed forecast-temperature operating-point test

For each frozen FNO source forecast, calculate \(\widehat T^\Delta_{tij}=\widehat T_{tij}+\Delta\) for each fixed \(\Delta\in\{-1,-0.5,0,+0.5,+1\}\) K. The Historical threshold \(q\) and reference \(T\) never change. Repeat event qualification and weighted confusion accounting for each offset. Persistence is included **only at \(\Delta=0\) K**, to preserve the unchanged baseline.

This design yields \(3\ \mathrm{GCMs}\times4\ \mathrm{conditions}\times[(2\ \mathrm{weights}\times3\ \mathrm{seeds}\times5\ \mathrm{offsets})+1\ \mathrm{persistence}]=372\) records. Across the six FNO seed arms per GCM, TP and FP area and both Recall and FPR are nondiminishing as the additive forecast offset increases; this monotonicity is an expected event-mask invariant, not evidence of model predictive success or climate signal attribution.

### 2.6 Frozen-data reproducibility and discrepancy protocol

The experiment loads original native daily forecast archives, checks input-file and frozen-checkpoint hashes, enforces all 372 source identities, and compares zero-offset source-native results with an older reconstructed original 84-row audit. All 84 comparisons are preserved in the output. A mismatch against the original pre-existing strict tolerance constitutes a source-equivalence failure; the script does not widen tolerances or substitute corrected values. The 372-row direct-native results are explicitly tagged as **exploratory and not original-source-equivalent**.

### 2.7 Statistical treatment

Results are descriptive. For each GCM, report arithmetic means over three training seeds and four correlated future conditions. No hypothesis tests, pseudo-independent pixel bootstrap, or climate-model population CIs are reported. The independent source sample is **n=3 GCMs**, with too little independent climate-model replication to justify broad significance claims.

### 2.8 Distinct later Historical replication: non-combinable evidence cohort

A second, source-verified Historical analysis uses newly trained CESM2 and CNRM-CM6-1 FNOs on 8×8 downsampled grids and **five-day recursive forecasts**, unlike the original AWI/BCC/CAMS **one-day-ahead, native-grid** 2040/2050 SSP experiment. Its temperature source, GCM members, model checkpoints, grid-cell averaging, retrospective calibration (1960s) and assessment (1970s) are separate; the later Historical confusion counts use **unweighted coarse-grid day/cell events** rather than cosine-latitude-weighted native-grid areas. The frozen FNO and Persistence compare the same origin and lead in 87 five-day launches per summer, with qualified ≥3-day runs restricted within each launch. Model training and P95 fitting remain in 1980–2004 Historical, and the fixed zero-K offset was selected on the 1960s only; early Historical 1970s assessment follows training years in the paper's reporting order but **predates model training chronologically**. The later source evidence is described separately in Additional source-verified Historical evidence; do not combine raw denominators, averages, confidence intervals or bootstrap replicates across cohorts. The 1970s source had previously undergone temperature quality-control inspection.

## 3. Results

### 3.1 Extreme-tail weighting increases event detection and false alarms

At zero forecast perturbation, 4× weighting improved three-day qualified event Recall in AWI, BCC, and CAMS relative to 1×, but also increased false positives (Table 1). The recall increments were +3.693, +7.617, and +15.185 percentage points. The corresponding native FPR changes were +0.276, +1.368, and +1.366 points. The positive direction is also present in the separate original v5.65 reconstructed source audit, though that audit and the v5.68 direct-native stream must not be treated as numerically identical because the strict 84-record replay did not fully pass.

**Table 1.** Unshifted, direct-native event-day Recall and native FPR, descriptive means (%) within each GCM.

| GCM | FNO 1× Recall | FNO 1× FPR | FNO 4× Recall | FNO 4× FPR | ΔRecall, pp | ΔFPR, pp |
|---|---:|---:|---:|---:|---:|---:|
| AWI | 72.610 | 5.263 | 76.303 | 5.538 | +3.693 | +0.276 |
| BCC | 62.181 | 3.082 | 69.798 | 4.450 | +7.617 | +1.368 |
| CAMS | 45.055 | 1.374 | 60.240 | 2.740 | +15.185 | +1.366 |

Individual column values and differences are calculated from unrounded source means; differences between already-rounded entries may be 0.001 pp.

### 3.2 A simple Persistence baseline remains stronger on event Recall

Comparison against the original 0 K Persistence forecast for exactly the same GCM and 91-day year–SSP test condition revealed a substantial **baseline gap** that is obscured by FNO 4× vs 1× comparisons (Table 2). Persistence achieved mean three-day qualified event-day Recall of **83.007% in AWI, 85.771% in BCC and 79.113% in CAMS**. Corresponding FNO 4× rates were 76.303%, 69.798% and 60.240%, i.e., respective deficits of **−6.705, −15.973 and −18.873 percentage points**. FNO 4× also had greater FPR than Persistence in the mean within each GCM: +1.447, +1.228 and +0.393 points. Both FNO 1× and 4× had lower Recall than Persistence in **all 12 repeated GCM–year–SSP conditions**; this is a descriptive property of correlated source conditions, not 12 independent climate-model replicates.

**Table 2.** Frozen-source matched baseline event-day metrics at the original 0 K operating point. Values are descriptive means over four correlated year×SSP conditions; FNO values additionally average three fixed training seeds per condition.

| GCM | Arm | Recall (%) | FPR (%) | Precision (%) |
|---|---|---:|---:|---:|
| AWI | Persistence | **83.007** | **4.092** | **84.382** |
| AWI | FNO 1× | 72.610 | 5.263 | 78.757 |
| AWI | FNO 4× | 76.303 | 5.538 | 78.753 |
| BCC | Persistence | **85.771** | 3.222 | **86.785** |
| BCC | FNO 1× | 62.181 | **3.082** | 83.041 |
| BCC | FNO 4× | 69.798 | 4.450 | 79.668 |
| CAMS | Persistence | **79.113** | 2.348 | 80.777 |
| CAMS | FNO 1× | 45.055 | **1.374** | **80.969** |
| CAMS | FNO 4× | 60.240 | 2.740 | 73.715 |

Although the 4× weighting helps FNO relative to 1×, **it does not imply superiority over an original non-neural Persistence baseline**. A strong Persistence outcome may reflect substantial temperature autocorrelation and the evaluation horizon, but the present analysis does not prove why the baseline is stronger. The construction and forecast-time information available to Persistence must be independently checked before making a causal model-family claim. Source [CI run #47036284405](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405) and [source-matched contrast artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405/artifacts/15684699105) independently reproduce Table 2; original cross-version equivalence remains 81/84.

### 3.3 Forecast-temperature perturbations shift the detection–false alarm operating point

The prespecified offsets produced systematic, large changes to the Recall–FPR position (Figure 1; Table 3). For the 4× configuration, the AWI mean Recall/FPR changed from 41.463%/1.010% at −1 K to 76.303%/5.538% at 0 K and 94.552%/20.877% at +1 K. BCC and CAMS showed the same qualitative increase in detection together with increased false alarms. Since this test deliberately adds kelvin to **forecasted** temperature, it should not be described as an experiment directly changing greenhouse forcing or actual climate temperature.

**Table 3.** Three representative prespecified offsets for 4× FNO; mean event-day Recall/FPR (%).

| GCM | −1 K | 0 K | +1 K |
|---|---|---|---|
| AWI | 41.463 / 1.010 | 76.303 / 5.538 | 94.552 / 20.877 |
| BCC | 31.140 / 0.622 | 69.798 / 4.450 | 90.638 / 18.096 |
| CAMS | 24.765 / 0.386 | 60.240 / 2.740 | 87.990 / 13.107 |

The full −0.5 K and +0.5 K records, along with all seed-specific data, remain in the independently executed 372-row GitHub Actions artifact, rather than being inferred from these three displayed settings.

### 3.4 Training-weight differences depend on the evaluation operating point

The incremental advantage of high-tail training was not constant across the offset grid (Figure 2). From 0 to +1 K, the 4×−1× Recall gain fell from +3.693 to +1.173 pp for AWI, +7.617 to +2.897 pp for BCC, and +15.185 to +7.997 pp for CAMS. The incremental 4×−1× FPR cost increased from +0.276 to +0.455 pp, +1.368 to +2.271 pp, and +1.366 to +3.768 pp, respectively. This within-source descriptive pattern indicates that an apparent model advantage cannot be discussed independently of the fixed operating point used to define an extreme event.

### 3.5 A single float32 threshold edge can alter a multi-day event mask

Cross-version comparison of the 84 original zero-offset confusion records yielded 81 strict matches. The three exceptions occur only in AWI source predictions and affect small weighted confusion areas, not the independently reproduced reference-event denominators. **An additional direct comparison with the archived original v5.46 AWI event-day Recall/Precision metrics (rather than the reconstructed v5.65 confusion counts) matches 25 of 28 native arm/seed records and flags exactly the same three identities**. Thus the difference is not introduced solely by the v5.65 reconstruction. In each anomalous case a *read-only* adjustment of a single source forecast value lying exactly at P95 to the immediate next representable \(\mathrm{float32}\) value reproduces the older reconstructed confusion difference. The identified mechanisms change the qualification of one or more event days within a three-day run. This is a **sufficient counterfactual mechanism**, not proof of what the unarchived historical source inference actually predicted. Strict equivalence therefore remains unresolved, not silently passed. See the [three-way source provenance check](../docs/E1_V568_AWI_V546_ORIGINAL_DIRECT_METRIC_CROSSCHECK_2026-12-02.md) for original v5.46 per-seed values and exact deltas.

## 4. Discussion

### 4.1 Event fidelity reveals model behavior not captured by mean error alone

An event definition requiring three consecutive above-threshold days maps continuous temperature predictions into nonlinear temporal classifications. Near-threshold variations can propagate beyond a single forecast-day label because a changed day may complete or break a qualifying run. Thus, event-day Recall, FPR and physical continuity should accompany ordinary forecast-error measures in evaluations intended to address persistent climate extremes.

### 4.2 Persistence is an essential model-skill baseline, not a trivial control

The original Persistence forecast achieved higher mean event-day Recall than either FNO configuration in all three source GCMs, highlighting why increased performance relative to another trained neural model does not establish operational skill over a simple reference. Moreover, FNO 4× was characterized by both lower average Recall and higher average FPR than Persistence across all three members, although the paired condition-level false-alarm differences are not uniformly signed. The result is a useful *negative benchmark*: it constrains model claims rather than demonstrating universal neural-operator superiority.

A strong Persistence baseline is plausible for a temporally persistent temperature variable and a three-day run-based target, but this interpretation remains a hypothesis rather than an identified mechanism. **Source-reader verification establishes that both methods use the same previous-day TAS at the same prediction time to forecast the next day's TAS**: the FNO maps each source-day field to a one-day-ahead target, while Persistence directly carries that source-day field forward. The original exporters store the same baseline inputs and FNO target dates. This is a fair **one-step test-time information comparison**, despite the additional learned Historical information in FNO parameters. The ≥3 consecutive-day event measure is computed **retrospectively from adjacent one-day-ahead predictions**; it does not establish a forecast issued three days before an extreme event, nor verify real-time availability or multi-day lead performance. A separate immutable archived-array lag-equality CI check has been initiated; until completed, its exact internal-day equality remains a pending automated gate. The matched original 0 K data and full CI tables are documented in [the dedicated baseline audit](../docs/E1_V568_CI_VERIFIED_PERSISTENCE_FNO_BASELINE_2026-12-02.md).

### 4.3 Higher extreme detection entails a measurable false-alarm burden

The three GCM members consistently showed improved Recall with increased high-tail training weight, accompanied by higher FPR. This empirical trade-off matters whenever missed events and false alarms have different costs. The present experiment does not choose an optimized warning threshold, specify real service budgets, or establish which model is preferred for a given application. Such selection requires an independent threshold-calibration design and decision context.

### 4.4 Operating-point dependence complicates claims of superior extreme-event skill

The 4× training-weight gain declined at +1 K forecast offset relative to the zero-offset reference, while the incremental false-alarm cost increased. This result makes the evaluation threshold/operating point central to model comparisons. In particular, it should not be interpreted as a causal response of FNO robustness to one kelvin of simulated climate warming: the fixed offsets perturb *predicted* temperatures on the same unchanged reference targets.

### 4.5 Integrity checks can expose numerical failure modes

The three AWI cross-version differences illustrate an important methodological issue: strict, discrete event metrics can be sensitive to floating-point equality at a cell-local threshold. The original single-ULP counterfactual shows why arbitrary numerical tolerances could make source verification appear successful while erasing a real event-classification difference. The solution is to retain frozen source files, original thresholds, run identities and disagreement reports, not to force an exact pass by modifying one of the input datasets.

### 4.6 Limitations and research extensions

Only three independent GCM sources are included; within-GCM future scenarios, years, seeds and pixels are correlated. The outcomes use native-grid daily-mean TAS from simulated climate members and are not observational heatwave predictions, daily maximum-temperature impacts or human-health risk estimates. A fixed temperature perturbation is not a physically forced climate-change simulation. This analysis omits an independent Historical calibration/test split for selecting a real decision threshold, and it does not benchmark numerous architectures or unseen real-weather stations. Finally, strict original source-equivalence is unresolved at 81/84. These constraints limit generalization and any publication claim of universal FNO superiority.

Future work should (i) restore or independently reproduce exact older AWI source predictions and their inference environment where feasible; (ii) implement an unambiguously leakage-free Historical-only calibration/held-out evaluation; (iii) expand independent GCMs and reference extreme-event definitions; and (iv) test observations and alternative model families under a consistent split, rather than only varying decision points of the existing frozen FNOs.

## 5. Conclusions

Historical-frozen FNOs evaluated on three CMIP6 sources demonstrate a descriptive trade-off: higher extreme-tail weighting improves FNO Recall but increases false-positive event area. Importantly, **both frozen FNO configurations remain below a same-condition original Persistence baseline in event Recall**, qualifying any claim of improved model performance. A prespecified forecast-temperature sensitivity experiment indicates that the relative advantage of high-tail weighting depends substantially on the operating point. Threshold-level float32 forensics further reveal why rigorous source provenance is necessary for discrete event metrics. A separately trained CESM2/CNRM-CM6-1 five-day **early-Historical retrospective** cohort likewise had lower FNO than Persistence event Recall under 1960s-selected offsets, while showing lower FPR. This does not corroborate the magnitude of an SSP-era effect, because the cohorts are non-equivalent in data source, grid and forecast horizon. These results support reporting multi-day event detection and false alarms alongside conventional mean-error scores, while leaving the broader question of independently calibrated, observationally validated climate-shift generalization open.

## Figure captions

**Figure 1.** Three-GCM direct-native event-day Recall–FPR operating curves for frozen FNO 1× and 4× models at the prespecified forecast-temperature perturbations −1, −0.5, 0, +0.5 and +1 K. Each source-specific value averages three frozen seeds and four correlated year×SSP conditions. Marker highlighting denotes the original 0 K operating point. Curves are exploratory sensitivity diagnostics and were not used to calibrate an alert decision. Only three independent GCM members are represented; original cross-version source equivalence remains 81/84.

**Figure 2.** FNO 4× minus FNO 1× event-day Recall and FPR differences in percentage points across the five fixed forecast offsets, shown separately for AWI, BCC and CAMS. The source-native data indicate changes in both sensitivity and incremental false alarms with operating point. Connected markers are not independent replicates. No inference about physical response to climate warming is made from these artificial forecast perturbations.

## Additional exploratory analysis: true 1-, 3-, and 5-day forecast lead times (v5.69)

**Scope separation:** Unlike the main 91-day one-step Results, this extension evaluates a **common 87-target-day window (6 June–31 August)** with genuine h-day lead-time forecasts. The three-day event *duration* is unchanged, but it is distinct from prediction *lead time*. This section describes one **three-GCM Persistence-only** analysis and one **single-case AWI FNO** pilot; it does **not** claim a complete three-GCM multistep FNO comparison. Both new independent CI workflows completed successfully and archived exact source-backed CSV/manifests (see [v5.69 detailed audit](../docs/E1_V569_CI_VERIFIED_MULTILEAD_PERSISTENCE_AND_AWI_FNO_PILOT_2026-12-03.md)).

### Multiday target and methods

For all lead times (h\in\{1,3,5\}), each forecast targets the same 87 days. Persistence predicts TAS at target time (t) using native TAS at origin (t-h). For a single original AWI-CM-1-1-MR 2040 SSP245 case, we restore original Historical-trained FNO 1× and 4× checkpoints and obtain genuine multistep forecasts through recursive application of the same frozen one-day operator with **no teacher forcing**. Model outputs, not the intervening reference days, supply all intermediate states. Event metrics are generated from the 87-day sequence of each fixed-h forecast, with the original Historical local-month P95 and ≥3-day continuous qualification. The published original 91-day source-equivalence audit remains separate and failed (81/84).

### Three-GCM Persistence-only results

**Table 3.** Native-source Persistence event-day Recall, FPR and temperature RMSE by true forecast lead. Four year–SSP target conditions per GCM are correlated and averaged descriptively.

| GCM | Lead (days) | Event Recall (%) | FPR (%) | RMSE (K) |
|---|---:|---:|---:|---:|
| AWI | 1 | 83.07 | 4.29 | 1.720 |
| AWI | 3 | 54.70 | 11.37 | 3.040 |
| AWI | 5 | 42.02 | 14.08 | 3.245 |
| BCC | 1 | 85.83 | 3.39 | 2.242 |
| BCC | 3 | 61.83 | 8.82 | 3.836 |
| BCC | 5 | 51.91 | 10.61 | 4.217 |
| CAMS | 1 | 79.09 | 2.46 | 1.984 |
| CAMS | 3 | 44.37 | 6.63 | 3.107 |
| CAMS | 5 | 30.68 | 8.04 | 3.439 |

Within all three GCMs, Persistence event Recall decreased substantially and both FPR and RMSE increased as lead extended from one to five days. This provides a source-backed horizon-specific benchmark but is **not yet evidence** of multi-GCM FNO superiority or any operational event warning utility.

### Single-case original-frozen autoregressive FNO pilot

**Table 4.** AWI **2040 SSP245 only**, mean of three frozen FNO seeds per weight and matched Persistence, identical 87 target days.

| Lead (days) | Model | Recall (%) | FPR (%) | RMSE (K) |
|---|---|---:|---:|---:|
| 1 | Persistence | 83.32 | 3.86 | 1.712 |
| 1 | FNO 1× | 73.54 | 5.06 | 1.580 |
| 1 | FNO 4× | 77.54 | 5.23 | 1.584 |
| 3 | Persistence | 53.70 | 10.76 | 3.048 |
| 3 | FNO 1× | 47.26 | 13.24 | 2.890 |
| 3 | FNO 4× | 53.13 | 13.76 | 2.944 |
| 5 | Persistence | 39.67 | 13.04 | 3.256 |
| 5 | FNO 1× | 38.73 | 19.96 | 3.299 |
| 5 | FNO 4× | 44.88 | 20.10 | 3.381 |

In this one pilot condition, the FNO 4× Recall deficit against Persistence narrowed from −5.78 pp (lead 1) to approximately −0.58 pp (lead 3), and shifted to a +5.21 pp Recall difference at lead 5. Importantly, the lead-5 FNO 4× also incurred **+7.05 pp FPR** and **+0.125 K RMSE** relative to Persistence. These results represent a model-by-lead detection trade-off rather than unambiguous FNO superiority. The pilot has **one independent GCM member and one selected year–SSP condition**, thus cannot establish consistency of this crossover across climate sources.

The one-day re-inference check matched the original archived FNO output within **3.05×10⁻⁵ K maximum absolute difference**, not bitwise equality. The old original Historical NPZ artifact had expired; the original derivation code was rerun and original frozen-checkpoint and source-verification gates passed before rollout. New results retain their independent source hashes and are not claimed to resolve the pre-existing strict 81/84 cross-version equivalence discrepancy.

**Required before moving this extension into the main generalized conclusions:** reproduce all remaining three-GCM conditions and frozen seeds at each horizon, verify the model-architecture and Historical-source frozen provenance independently for BCC and CAMS, evaluate lead-time-by-model contrasts by independent GCM, and report competing Recall/FPR/RMSE behavior without pseudo-replicate significance claims.

## Additional CI-verified v5.70: AWI four-condition true multiday FNO rollout

A separate [source-backed v5.70 experiment](../docs/E1_V570_CI_VERIFIED_AWI_FOUR_CONDITION_RECURSIVE_RESULTS_2026-12-03.md) has now expanded the single AWI 2040 SSP245 pilot above to **all four original AWI 2040/2050 × SSP245/SSP585 future test conditions**. The [successful CI run #47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386) produced 84 condition × lead × original arm records, including 72 frozen-FNO and 12 Persistence records. All use the same 87 target days, lead horizons 1, 3, and 5 days, historical thresholds, no future training and no teacher forcing. Twenty-four original FNO one-day archive replay checks yielded a maximum numerical difference of (3.0518\times10^{-5}\) K (within the predeclared 0.001 K pilot gate). This **does not** resolve the earlier 81/84 historical source equivalence failure.

**Table 5.** AWI four-condition descriptive mean event-day Recall, FPR and RMSE at true forecast lead horizons, with the three FNO training seeds first averaged within condition.

| Lead (days) | Model | Recall (%) | FPR (%) | RMSE (K) |
|---:|---|---:|---:|---:|
| 1 | Persistence | 83.070 | 4.288 | 1.720 |
| 1 | FNO 1× | 72.748 | 5.520 | 1.573 |
| 1 | FNO 4× | 76.426 | 5.812 | 1.578 |
| 3 | Persistence | 54.704 | 11.375 | 3.040 |
| 3 | FNO 1× | 47.508 | 13.643 | 2.851 |
| 3 | FNO 4× | 52.441 | 14.569 | 2.908 |
| 5 | Persistence | 42.017 | 14.075 | 3.245 |
| 5 | FNO 1× | 40.182 | 19.501 | 3.217 |
| 5 | FNO 4× | 44.519 | 20.602 | 3.310 |

The FNO 4× minus Persistence Recall contrast moved from −6.644 percentage points at 1 day to −2.264 points at 3 days and **+2.502 points at 5 days**. In all four original AWI year×SSP conditions separately, the 5-day Recall contrast was positive (+5.215, +3.415, +0.367, and +1.012 points, respectively). However, corresponding **5-day FPR increases were also positive in all four conditions** (+7.052, +5.906, +5.999 and +7.148 points), with a +6.526 pp increase in the overall AWI descriptive mean. The 5-day FNO 4× RMSE was worse by +0.065 K on average. Thus, a reproducible AWI-specific crossover in event **Recall** with increasing lead time cannot be equated to superior forecast quality or more effective warning decisions.

**Scope limit:** These four year–scenario conditions remain correlated within **one** independent GCM. BCC and CAMS **recursive FNO** results have not yet been evaluated under this horizon-specific design. The three-GCM Persistence-only result in Table 3 cannot be substituted for a three-GCM FNO experiment. No multi-GCM generalization, confidence intervals or journal publication claim follows from the present AWI expansion.

## v5.72 additional analysis: independent GCM heterogeneity in true 1-, 3-, and 5-day FNO rollout

The originally frozen autoregressive FNO experiment has now been completed in **three independent CMIP6 source members**: AWI, BCC and CAMS. The individual source-backed jobs passed ([AWI #47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386); [BCC and CAMS #47179835521](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47179835521)), each with four correlated year–SSP conditions, three seeds each per FNO weight, three genuine prediction horizons, 87 shared evaluation target days and no teacher forcing. An additional [independent three-source synthesis CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47222570086) has been submitted and must pass before its *joint artifact* can be treated as independently reproduced. The numerical results below derive from the individually successful original GCM source artifacts, which have been independently inspected; the [detailed cross-GCM source note](../docs/E1_V572_THREE_GCM_TRUE_MULTILEAD_FNO_HETEROGENEITY_2026-12-03.md) contains per-condition differences and source identifiers.

**Table 6.** Original-frozen FNO 4× versus matched Persistence, same-source and same-87-target-day verification. Each displayed GCM mean first averages three FNO seeds within each of four correlated future conditions. Event-day Recall and FPR in percent, RMSE in K.

| Source | True lead (days) | Persistence Recall | FNO 4× Recall | Difference (pp) | Persistence FPR | FNO 4× FPR | Difference (pp) | Persistence RMSE | FNO 4× RMSE |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| AWI | 1 | 83.070 | 76.426 | −6.644 | 4.288 | 5.812 | +1.523 | 1.720 | 1.578 |
| AWI | 3 | 54.704 | 52.441 | −2.264 | 11.375 | 14.569 | +3.194 | 3.040 | 2.908 |
| AWI | 5 | 42.017 | 44.519 | **+2.502** | 14.075 | 20.602 | **+6.526** | 3.245 | 3.310 |
| BCC | 1 | 85.827 | 69.836 | −15.991 | 3.388 | 4.632 | +1.244 | 2.242 | 2.012 |
| BCC | 3 | 61.826 | 44.862 | −16.964 | 8.819 | 9.073 | +0.254 | 3.836 | 3.470 |
| BCC | 5 | 51.909 | 37.053 | **−14.856** | 10.615 | 10.870 | +0.255 | 4.217 | 3.956 |
| CAMS | 1 | 79.093 | 60.235 | −18.858 | 2.463 | 2.874 | +0.411 | 1.984 | 1.770 |
| CAMS | 3 | 44.373 | 32.072 | −12.300 | 6.627 | 6.147 | −0.480 | 3.107 | 2.855 |
| CAMS | 5 | 30.677 | 23.700 | **−6.976** | 8.042 | 8.328 | +0.286 | 3.439 | 3.214 |

### Interpretation: an AWI-specific crossover, not a cross-GCM FNO victory

The FNO 4× Recall–lead relationship differs among source climate models. In AWI, FNO 4× overtook Persistence in Recall at a five-day lead (+2.50 percentage points), but at a materially higher FPR (+6.53 pp) and slightly worse RMSE (+0.065 K). In BCC and CAMS, five-day FNO 4× Recall remained **lower than Persistence by 14.86 and 6.98 pp**, respectively. These different directions were also present across each source's four year×SSP cases: positive differences in **all four AWI** cases, negative differences in **all four BCC** and **all four CAMS** cases, noting within-source case dependence. Thus, an individual GCM crossover cannot be generalized to others.

Notably, at a five-day lead in **both BCC and CAMS**, FNO 4× had **lower temperature RMSE** than Persistence (by 0.262 K and 0.225 K) but **lower persistent event-day Recall**. This illustrates that even improving aggregate temperature error need not improve downstream multi-day extreme-event detection. Across the three GCMs, reported FPR differences were heterogeneous as well; CAMS FNO 4× even had lower FPR at a three-day lead (−0.480 pp) alongside lower Recall (−12.30 pp). These observations provide a more defensible research contribution than simply asserting model-superiority at a fixed horizon.

This source-model heterogeneity is **descriptive**, based on only **three independent GCMs** and four *correlated* future conditions each, not a significance-tested population effect. It is not observational validation or evidence of three-day-ahead warning decisions. The strict historical v5.65↔v5.68 84-row source-equivalence check **remains failed (81/84)** independently of these source-verified v5.70/v5.71 recursive experiments.

## v5.73 additional analysis: discordance between temperature RMSE and persistent-event fidelity

A matched diagnostic of the **three successful source-specific original frozen recursive FNO experiments** evaluated whether a better temperature RMSE is systematically associated with better persistent-event detection. Across three GCM members, four correlated year–SSP conditions per GCM and three true forecast lead times, **FNO 4× had lower RMSE but also lower event-day Recall than matched Persistence in 32 of 36 source-condition-lead comparisons**. The four exceptions were the AWI five-day cases, for which FNO 4× instead had higher Recall and lower temperature skill, with larger FPR. This **32/36 count is a descriptive inventory** of related conditions under **n=3 independent GCMs**, not a binomial significance test. The result shows that a lower aggregate temperature RMSE is not sufficient to guarantee better persistent-heat-event detection.

**Table 7.** Count of the four correlated future conditions per GCM in which the original FNO 4× has both lower temperature RMSE and lower persistent-event Recall than same-horizon Persistence.

| GCM | Lead 1 | Lead 3 | Lead 5 |
|---|---:|---:|---:|
| AWI | 4/4 | 4/4 | 0/4 |
| BCC | 4/4 | 4/4 | 4/4 |
| CAMS | 4/4 | 4/4 | 4/4 |

To explore—but **not yet causally attribute**—this discordance, we additionally reconstructed predicted and reference qualifying-event area directly from each archived native latitude-weighted confusion matrix. The predicted/reference event-area ratios at a five-day lead were approximately **1.196 for AWI FNO 4×, 0.801 for BCC and 0.859 for CAMS**, compared with the corresponding Persistence ratios **0.929, 0.925 and 0.920**, respectively. The AWI FNO 4× therefore marked substantially more area-days as events, consistent with its higher five-day Recall and substantially higher FPR. BCC and CAMS underpredicted qualifying event area relative to the reference, consistent with their lower five-day Recall. Critically, the forecast–reference event-day intersection-over-union (critical success index, CSI) of FNO 4× was lower than Persistence in all three GCMs at lead 5 (mean differences **−2.77, −11.74 and −4.56 percentage points** for AWI/BCC/CAMS). Thus AWI's Recall crossover is **not** an improvement in every event-fidelity measure.

The [source-audited v5.73 diagnostic report](../docs/E1_V573_THREE_GCM_RMSE_EVENT_RECALL_DISCORDANCE_2026-12-03.md) records the source inputs, formulas, full GCM/lead table and limitations. A dedicated [read-only source replay CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47225706398) has been triggered, and its result must be confirmed separately. These aggregate confusion-area diagnostics do **not** distinguish systematic forecast bias, attenuation of temperature variability, spatial displacement, changed run lengths, or threshold-adjacent numerical differences; those mechanisms require analysis of archived daily recursive prediction tensors, which have not yet been generated for the complete v5.71 experiment. No causal attribution, three-GCM population inference or claim that the separate 81/84 strict original-equivalence gate has passed is made.

## v5.76 additional analysis: tail-condition temperature bias and temporal variability in five-day forecasts

The independent original [AWI v5.74](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435134365) and [BCC/CAMS v5.75](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435332210) five-day recursive source experiments have **all passed CI**. In each GCM, all four correlated future year–SSP conditions and original frozen 1×/4× FNO seeds use the identical 87 verification days without teacher forcing, with original Historical monthly local P95 thresholds and 24 original one-day checkpoint-output replay checks per GCM. This diagnostic directly measures errors on truly hot days and forecast temporal variability, rather than inferring a mechanism from RMSE and confusion counts alone. The [complete source-verified v5.76 diagnostic report](../docs/E1_V576_THREE_GCM_FIVE_DAY_P95_BIAS_AND_TEMPORAL_VARIANCE_2026-12-04.md) retains all provenance and methods; an additional [three-GCM joint source-audit CI](../.github/workflows/e1-cmip6-v576-three-gcm-five-day-daily-mechanism-audit.yml) must be confirmed independently.

**Table 8.** Original-frozen five-day FNO4× versus Persistence: signed temperature error on truly local-month-P95-exceeding days; predicted/reference mean native-pixel temporal standard deviation; percentage of truly P95-hot daily area-days missed; and event-day Recall after retrospective ≥3-day consecutive qualification.

| Source | Model | Bias on true P95-hot days (K) | Forecast/reference temporal SD | Daily hot miss (%) | Three-day event Recall (%) |
|---|---|---:|---:|---:|---:|
| AWI | Persistence | −2.020 | 1.054 | 56.97 | 42.02 |
| AWI | FNO 4× | −1.716 | 0.893 | 55.23 | 44.52 |
| BCC | Persistence | −2.081 | 1.024 | 48.82 | 51.91 |
| BCC | FNO 4× | −2.605 | 0.796 | 63.03 | 37.05 |
| CAMS | Persistence | −2.566 | 1.018 | 67.24 | 30.68 |
| CAMS | FNO 4× | −2.801 | 0.795 | 75.19 | 23.70 |

For BCC and CAMS, **lower FNO4× RMSE** at a five-day lead coincided with **stronger underprediction of truly hot days**, increased daily P95 misses, and lower per-pixel temporal standard deviation. These directly measured features are **consistent with**, but do not causally establish, temporal-amplitude damping and hot-tail underprediction as contributors to persistent-event Recall loss. In AWI, the original 4× frozen model instead exhibited a less negative true-hot-day bias and slightly fewer daily P95 misses than Persistence, alongside more false-hot predictions (24.00% versus 17.97%), aligning with its higher five-day event Recall but greater false-alarm burden.

FNO1× showed even stronger damping than 4× in all three GCMs: forecast/reference temporal SD ratios were **0.788, 0.679 and 0.580** for AWI, BCC and CAMS, respectively; CAMS FNO1× five-day event Recall was **4.90%**. These numbers describe the specified frozen model/region/CMIP6 cases only, not general neural-operator behavior. The strong AWI/BCC/CAMS variability differences may also reflect forecast regression, model structure, spatial smoothing, temporal autoregressive convergence or the choice of monthly threshold. **No causal decomposition, event-run-length intervention, multi-region assessment, or multi-GCM population significance test has been conducted.** The separate historical strict source equivalence problem remains **81/84 failed**, unaffected by the new independently successful original frozen experiment runs.

## v5.77 additional analysis: reference-event omission, interior streak retention and P95-distance errors

Original-source frozen five-day recursive experiments have now **passed CI** in each of the three GCMs: [AWI #47470467435](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467435) and [BCC/CAMS #47470467451](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467451), alongside the repaired [unit tests #47470467471](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467471). The experiment used the same original Historical-frozen FNO 1× and 4× checkpoints, 3 training seeds per FNO arm, four correlated year–SSP future conditions, the common 87-day native summer target window, and genuine lead-five recursive forecasts **without teacher forcing**. All 24 original archived one-step frozen FNO forecasts per GCM matched within the predeclared 0.001 K numerical gate. Complete original source data and boundary qualifications are documented in the [v5.77/v5.78 event-run report](../docs/E1_V578_THREE_GCM_CI_SOURCE_VERIFIED_EVENT_RUN_LENGTH_AND_P95_2026-12-04.md). An independent [v5.78 three-GCM source synthesis](../.github/workflows/e1-cmip6-v578-three-gcm-event-run-joint-audit.yml) has been submitted for additional verification.

We compared the fractions of actual ≥3-day native hot-event runs that the corresponding lead-five forecast **(a)** entirely failed to label as hot anywhere inside the true-event dates, and **(b)** preserved as **at least three consecutive predicted hot days within those dates**. These strict *interior* event metrics are distinct from the existing area-weighted event-day Recall/FPR (a predicted event can extend beyond the true run dates). All reference and predicted run lengths are censored at the 87-day target window boundary.

**Table 9.** Five-day original-frozen source episode-level diagnostic, four correlated future conditions averaged within GCM, native cosine-area weighted.

| GCM | Model | True ≥3-day event runs with zero predicted hot days inside (%) | True runs containing ≥3 consecutive predicted hot days inside (%) |
|---|---|---:|---:|
| AWI | Persistence | 32.05 | 36.19 |
| AWI | FNO 4× | 35.09 | 40.10 |
| BCC | Persistence | 31.09 | 38.12 |
| BCC | FNO 4× | **52.62** | 27.96 |
| CAMS | Persistence | 39.05 | 23.37 |
| CAMS | FNO 4× | **56.07** | 21.89 |

BCC and CAMS FNO4× **fully omitted a larger fraction of true qualifying event runs** than Persistence (+21.53 and +17.02 percentage points, respectively), whereas AWI FNO4× had modestly greater interior three-day retention (+3.91 pp) despite somewhat more fully missed runs (+3.04 pp). This shows that reduced Recall in BCC and CAMS includes extensive **entire-event omission** and is not sufficiently described as simple one-day episode fragmentation. A separate `any non-hot forecast day inside the true run` fraction should not be mislabeled as fragmentation: it also includes late start and early end of otherwise contiguous forecast hot runs.

**Table 10.** Error on the wrong side of Historical monthly local P95, conditional on true native target temperature exceeding that threshold by different fixed margins (percent of original area-day bin).

| GCM | Model | True (0,1] K above P95 | True (1,2] K above P95 | True >2 K above P95 |
|---|---|---:|---:|---:|
| AWI | Persistence | 63.79 | 55.14 | 47.15 |
| AWI | FNO 4× | 61.25 | 54.17 | 46.13 |
| BCC | Persistence | 52.09 | 47.96 | 45.73 |
| BCC | FNO 4× | **60.64** | **65.32** | **67.66** |
| CAMS | Persistence | 71.82 | 64.19 | 63.21 |
| CAMS | FNO 4× | **78.43** | **74.12** | **71.03** |

In BCC and CAMS, the increased FNO4× hot-day omission is evident **even when reference temperatures exceed P95 by more than 2 K**, indicating that error is **not limited to borderline threshold values**. The earlier observed temporal-amplitude attenuation and hot-tail underprediction are consistent with the error pattern but are **not identified causal mechanisms**. Conversely, AWI FNO4× shows fewer wrong-side predictions on truly hot days across these threshold margins and more errors directly below P95, compatible with a higher false-alarm burden.

Only **three independent GCM members** are included: the four future conditions and frozen seeds within each are correlated. No inferential GCM-population confidence interval, episode-level hypothesis test, causal effect, observational validation or strict original cross-version source equivalence is claimed. The older strict 84-row cross-version matching remains **81/84 FAILED**.

## v5.79 additional analysis: non-fitted fixed perturbation sensitivity of five-day frozen FNO

The original AWI, BCC and CAMS five-day frozen FNO4× source experiments independently **passed CI** ([AWI #47489761647](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489761647); [BCC/CAMS #47489776217](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489776217)). The downloaded source artifacts preserve four correlated year–SSP evaluation cases per GCM, three original frozen FNO4× seeds per case, the same 87 target days and true five-day autoregressive lead, with no teacher forcing or future outcome-based model training or calibration. We separately applied three **predeclared fixed postprocess perturbations** only *after* completing the original recursive rollout: an additive +0.5 K shift; a 1.1× amplification of the original forecast's anomaly relative to the **original Historical-only training mean**; and both together. The original untouched FNO4× is retained as an explicit control. These values were not fitted to future SSP target outcomes and do not represent optimized corrections.

**Table 11.** Descriptive GCM means of originally frozen five-day FNO4× and postprocessed variants, compared with same-source unadjusted Persistence. Event Recall and FPR in %, RMSE in K.

| GCM | Arm | Event Recall | FPR | RMSE |
|---|---|---:|---:|---:|
| AWI | Persistence | 42.02 | 14.08 | 3.245 |
| AWI | Original FNO4× | 44.52 | 20.60 | 3.310 |
| AWI | FNO4× +0.5 K | 53.42 | 26.94 | 3.407 |
| AWI | FNO4× 1.1× Historical anomaly | 70.27 | 39.26 | 3.833 |
| AWI | FNO4× both fixed changes | 76.94 | 46.18 | 4.079 |
| BCC | Persistence | 51.91 | 10.61 | 4.217 |
| BCC | Original FNO4× | 37.05 | 10.87 | 3.956 |
| BCC | FNO4× +0.5 K | 45.73 | 15.43 | 3.938 |
| BCC | FNO4× 1.1× Historical anomaly | 58.91 | 25.20 | 4.186 |
| BCC | FNO4× both fixed changes | 65.93 | 31.31 | 4.304 |
| CAMS | Persistence | 30.68 | 8.04 | 3.439 |
| CAMS | Original FNO4× | 23.70 | 8.33 | 3.214 |
| CAMS | FNO4× +0.5 K | 32.30 | 12.53 | 3.275 |
| CAMS | FNO4× 1.1× Historical anomaly | 47.09 | 21.33 | 3.505 |
| CAMS | FNO4× both fixed changes | 56.83 | 28.71 | 3.709 |

The fixed +0.5 K shift increased FNO4× Recall by **8.90, 8.68 and 8.60 percentage points** (AWI/BCC/CAMS), but also increased FPR by **6.34, 4.56 and 4.20 points**. The historical-mean-centered amplitude adjustment produced larger changes in Recall and FPR together, often worsening RMSE. Only BCC's +0.5 K perturbation slightly improved RMSE (3.956 to 3.938 K) relative to its original FNO4×. Neither increased Recall nor this one small RMSE change constitutes evidence of overall superiority: an operational false-alarm cost or predeclared joint decision rule has not been evaluated.

The amplitude intervention is **not a variance-only counterfactual**. Because it is centered at the original Historical mean, it also moves the forecast mean whenever that mean differs from Historical; bias and amplitude cannot be disentangled by this experiment. Furthermore, these fixed transformations were explored in already evaluated future conditions, not independently fitted on Historical validation data and tested on a separate untouched GCM/year. We therefore treat them as **outcome-unfitted sensitivity checks**, not causal evidence, calibrated skill improvement, or a selected new operational forecasting policy. Source-specific results, original artifact identifiers and the additional [independent three-GCM joint validation workflow](../.github/workflows/e1-cmip6-v580-three-gcm-fixed-intervention-joint-audit.yml) are documented in [v5.79/v5.80 supplementary results](../docs/E1_V580_CI_VERIFIED_SOURCE_V579_FIXED_PERTURBATION_RESULTS_2026-12-05.md). As before, strict historical cross-version source equivalence remains **81/84 FAILED**.

## v5.83–v5.85 additional independent Historical experiment: 1960s fit-only scalar bias versus 1970s holdout

To supplement the already explored 2040/2050 SSP sources with **real independent Historical-native daily data**, the original BCC Historical source (same `BCC-CSM2-MR/r1i1p1f1/gn` and original Western-US 23×23 grid) was retrieved and audited for complete **1960–1969** and **1970–1979** noleap daily TAS records (3,650 consecutive days per decade). The complete original source export passed [v5.83 CI #47555089655](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555089655), including source SHA256 and unmodified native-calendar coverage checks. Using all original SHA-verified, Historical-only frozen BCC checkpoints, three original weight-3 FNO seeds then generated actual **true five-day autoregressive forecasts**, with no teacher forcing, for the same June 6–August 31 target window (**87 native target days per year, ten summers per decade**). Original-source [v5.84 inference CI #47555274435](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555274435) also passed.

Before inspecting the holdout performance, one scalar additive bias was estimated **for each original frozen FNO seed separately**, using only the 1960s cos(latitude)-weighted mean of `true − predicted` daily TAS. Those fixed fitted offsets were **−0.7402, −0.0536 and +0.7043 K** for seeds 11, 22 and 33. The 1970s source records were not used to fit, select or optimize the correction. The [v5.85 original-source Historical independent validation CI #47555746233](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555746233) passed, independently archiving unadjusted Persistence, unadjusted frozen FNO4× and 1960s-only corrected FNO4× heldout scores. Each summer was evaluated as a separate event-run series; no false events bridge August of one year to June of the next. The complete independent original-source provenance, per-seed results and limitations are archived in the [v5.85 supplementary results](../docs/E1_V585_BCC_REAL_HISTORICAL_INDEPENDENT_SCALAR_BIAS_HOLDOUT_RESULTS_2026-12-05.md).

**Table 12.** BCC true five-day summer forecast outcomes on **real Historical 1970–1979 heldout simulated TAS**, with independent scalar bias fitted **only using 1960–1969**. Percentages are native cosine-area-weighted; CSI is `TP/(TP+FP+FN)`; three FNO seeds are scored separately then averaged. RMSE in K.

| Model | RMSE (K) | Event Recall (%) | FPR (%) | CSI (%) | Entire true-event-run omission (%) |
|---|---:|---:|---:|---:|---:|
| Five-day Persistence | 4.319 | 21.77 | **1.31** | **12.18** | **62.86** |
| Original historical-frozen FNO4× | 4.162 | 20.62 | 5.48 | 4.74 | 73.41 |
| 1960s-fitted scalar bias adjusted FNO4× | **4.116** | 19.45 | 4.59 | 5.16 | 73.68 |

The 1960s-only fit further reduced the 1970s FNO4× RMSE by approximately **0.047 K**, yet **event Recall fell by 1.17 percentage points** and entire true-event omission rose slightly (+0.28 pp); FPR decreased by about 0.89 pp and CSI increased slightly (+0.42 pp). Even without any FNO postprocessing, original FNO4× had lower RMSE than matching Persistence (4.162 versus 4.319 K) but lower 3-day-qualified event Recall (20.62% versus 21.77%), higher FPR (5.48% versus 1.31%), lower CSI (4.74% versus 12.18%) and more full event omissions (73.41% versus 62.86%). The correction and the original model thus display **different rankings under smooth temperature-error and persistent-event metrics**, now in a distinct Historical time period.

Seed heterogeneity was marked: after fit-only correction, source RMSE changed from **4.257→4.237 K** in seed 11, **3.981→3.982 K** in seed 22, and **4.249→4.128 K** in seed 33; seed 11's Recall declined (**32.45%→22.17%**), while seed 33's Recall improved (**8.23%→15.32%**). This limits confidence in a single mean effect from three correlated seeds. A constant offset chosen for RMSE alone is not evidence of a universally better heatwave detector; operational assessment requires predeclared false-alarm costs or explicit constraints.

**Generalization limitations:** This is **only one independent GCM**, not an external observed-temperature validation. Both new full-daily Historical periods **precede the original frozen 1980–2004 training and 2005–2014 checkpoint-selection years**, so the split is independent *for correction fitting versus Historical validation*, but neither the underlying model training chronology nor validation is prospective. Already explored SSP 2040/2050 source conditions cannot become newly untouched future test cases. These results show a genuine disjoint Historical calibration/validation source analysis and provide descriptive evidence of a continued temperature–event fidelity trade-off, **not** future climate accuracy, a confirmed causal mechanism, or new three-GCM calibration robustness. The separate older strict 84-row source equivalence audit remains **81/84 FAILED**.

## Additional source-verified Historical evidence: frozen CESM2/CNRM 1970s event detection (v6.26–v6.35)

**Separate evidence cohort, not part of the AWI/BCC/CAMS 372-row exploratory SSP analysis above.** Two additional CMIP6 source members, CESM2 (r10i1p1f1, gn) and CNRM-CM6-1 (r1i1p1f2, gr), were independently trained on their own **1980–2004 Historical JJA** temperatures using fixed, computationally limited two-epoch FNO models (v6.13). Original native 192×288 and 128×256 source fields were averaged into fixed **24×36** and **16×32** coarse spatial cells, respectively. The original 1980–2004 train-only monthly-local coarse-grid P95 thresholds and FNO checkpoints were kept frozen. These models and spatial resolutions are **not** directly equivalent to the earlier AWI/BCC/CAMS experiment.

For a retrospective early-Historical transfer experiment, five predeclared fixed additive FNO forecast offsets (−1, −0.5, 0, +0.5, +1 K) were assessed **only on 1960–1969** for each GCM. The within-stage selection rule required pooled FNO false-positive rate (FPR) no greater than the corresponding 1960s Persistence FPR, and then maximized FNO Recall among feasible offsets. It selected **0 K for both GCMs**, with leave-one-calendar-year-out policy stability 10/10 per GCM. These fixed offsets were then applied to **1970–1979**, without using that decade's FNO assessment scores for threshold or offset selection. Importantly, the 1970s native source temperatures had already been inspected for quality control; this was **not a wholly untouched blind holdout**.

The test comprised ten summers per GCM and **87 overlapping five-day recursive forecast launches per summer**, using the same forecast origins and target values for frozen FNO and Persistence. An event day was considered positive only when part of at least three consecutive days strictly above the original training-derived monthly P95 **within a single five-day launch**. Reported detection counts are unweighted coarse-grid forecast-day/cell events, not independent episode counts or native-resolution warnings.

**Supplementary Table S1. Historical 1970–1979 hot-event operating points: frozen FNO minus same-origin Persistence.** Differences and year-paired 95% bootstrap intervals are expressed in percentage points. All figures were computed from the source-authenticated original v6.26/v6.27 archive; the v6.33 exact archive replay and v6.34 supplementary-table generator both passed CI.

| GCM | Metric | Frozen FNO | Persistence | Difference (pp) | Year-paired bootstrap 95% CI (pp) |
|---|---|---:|---:|---:|---|
| CESM2 | Recall | 26.6178% | 38.1440% | −11.5262 | [−13.9307, −7.8388] |
| CESM2 | Precision | 9.6391% | 11.5694% | −1.9303 | [−2.7258, −1.0575] |
| CESM2 | FPR | 2.4805% | 2.8983% | −0.4178 | [−0.7166, −0.1423] |
| CNRM-CM6-1 | Recall | 29.1220% | 42.8281% | −13.7061 | [−15.5961, −11.1831] |
| CNRM-CM6-1 | Precision | 17.4371% | 16.4806% | +0.9565 | [+0.0035, +2.0262] |
| CNRM-CM6-1 | FPR | 1.5711% | 2.4730% | −0.9019 | [−1.0513, −0.7560] |

Frozen FNO Recall was lower than Persistence in **all 10 out of 10 assessed calendar years in each GCM**. Under this FPR-constrained operating point, reduced false alarms accompanied a substantial loss in detected persistent hot-event days. The direction of the Precision contrast was **not** consistent across the two GCMs. These source-specific results strengthen the descriptive case that temperature forecasting and persistent-event identification require distinct assessments; they do not establish a causal smoothing mechanism or prove that no other detector or recalibration policy could improve performance.

The uncertainty analysis used **10,000 same-calendar-year paired bootstrap resamples separately per GCM**. The intervals do **not** adjust for possible serial correlation across years, multiple reported metrics, or climate-model population uncertainty. Because overlapping launches and coarse-grid cells are dependent, treating each as an independent statistical replicate would be invalid. The data cover simulated Historical daily-mean TAS and do not represent observed future heat hazards. Both the 1960s calibration and 1970s assessment years **precede the 1980–2004 training period**, precluding claims of conventional forward-chronological model validation. **No 2060s SSP245/SSP585 target temperature results were evaluated in v6.26–v6.35**; the new-GCM prospective source approval remains blocked.

**Audit references:** [original v6.26 1970s assessment](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699); [original v6.27 paired-year uncertainty](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766); [v6.33 exact archive statistical replay](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368279528); [v6.34 machine-generated supplement and 20 original year-level confusion rows](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48369505105). Original JSON/CSV output and accompanying SHA256 provenance must be durably archived beyond GitHub Actions' finite artifact-retention period before submission.

## Data and code availability

The matched [Persistence-versus-FNO original-condition baseline audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405) provides 36 group means and 24 matched contrasts, with source artifact #15684699105. The source code and experiment audit are maintained in the [Climate-Shift-Neural-Operators repository](https://github.com/ys30/Climate-Shift-Neural-Operators). The immutable GitHub Actions [372-row source-native exploration](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850) and [CSV/manifest artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850/artifacts/15555207262) document fixed input run IDs, source SHA hashes, original zero-offset mismatch diagnostics and complete CSV results. The [two-figure CI job](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46980345130) regenerates PNG and SVG versions from the archived original results. No original raw CMIP6 fields or all model checkpoints are claimed to be bundled in the small manuscript file. Prior to submission, ensure dataset access conditions and stable public archival identifiers are documented; GitHub Actions artifact retention is not permanent research-data archiving.

## Author contributions / declarations — placeholders

- **Author list, affiliations, corresponding author:** [REQUIRED].
- **Conceptualization, methodology, software, validation, formal analysis, writing:** [REQUIRED: author-specific attribution].
- **Funding and grant numbers:** [REQUIRED].
- **Competing interests:** [REQUIRED].
- **Data access and code archival DOI:** [REQUIRED: stable repository/Zenodo or equivalent, licensing].
- **AI-assisted editing statement:** [REQUIRED: match target journal policy; independently verify all claims and sources].

## References — working list (metadata to recheck at submission)

1. Yang, Q., Hernandez-Garcia, A., Harder, P., Ramesh, V., Sattigeri, P., Szwarcman, D., Watson, C. D., & Rolnick, D. (2024). Fourier Neural Operators for Arbitrary Resolution Climate Data Downscaling. *Journal of Machine Learning Research*, 25(420), 1–30. https://www.jmlr.org/papers/v25/23-0597.html
2. Tebaldi, C., Selin, N. E., Ferrari, R., & Flierl, G. (2025). Emulators of Climate Model Output. *Annual Review of Environment and Resources*, 50, 709–737. https://doi.org/10.1146/annurev-environ-012125-085838
3. Guan, Y., et al. (2025). LUCIE: A Lightweight Uncoupled Climate Emulator With Long-Term Stability and Physical Consistency. *Journal of Advances in Modeling Earth Systems*, 17(11), e2025MS005152. https://doi.org/10.1029/2025MS005152
4. Chen, et al. (2026). Hierarchical Testing of a Hybrid Machine Learning-Physics Global Atmosphere Model. *AGU Advances*, 7, e2025AV002075. https://doi.org/10.1029/2025AV002075
5. Rucker, K., et al. (2026). Benchmarking Regional Thermodynamic Trends in an AI Emulator, ACE2, and a Hybrid Model, NeuralGCM. *Geophysical Research Letters*, 53, e2025GL120185. https://doi.org/10.1029/2025GL120185
6. Navarro, M. C. A., Li, G., Wolf, T., & Perez-Ortiz, M. (2026). Assessing the Robustness of Climate Foundation Models under No-Analog Distribution Shifts. *arXiv preprint* 2603.23043. https://arxiv.org/abs/2603.23043
7. Stanley-Clamp, B., Lei, A., Christensen, H. M., & Posner, I. (2026). No Epoch Like the Present: Robust Climate Emulation Requires Out-of-Distribution Generalisation. *arXiv preprint* 2605.22248. https://arxiv.org/abs/2605.22248

**Authors and metadata for entries containing “et al.” must be completed using official bibliographic records. Papers without a peer-reviewed version are labeled as preprints.**
