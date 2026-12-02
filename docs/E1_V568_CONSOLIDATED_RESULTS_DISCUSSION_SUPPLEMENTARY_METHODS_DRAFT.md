# Climate-Shift Neural Operators — Consolidated Results, Discussion, and Supplementary Methods

**Research working draft · 2026-12-02 · E1 v5.68**

**Status and evidence boundaries:** The 372-row fixed-offset, source-native descriptive experiment and original PNG/SVG figures have been executed successfully in GitHub Actions. **The strict v5.65↔v5.68 cross-version source equivalence check is 81/84, not PASS.** The original v5.65 source-derived weighted confusion audit is independently verified; the direct-native v5.68 stream is a separate exploratory analysis. No independently fitted Historical threshold calibration, external observed-weather validation, confidence intervals across independent CMIP6 ensembles, or journal submission is claimed.

## Working title

**Extreme-Event Fidelity and False-Alarm Trade-offs of Historical-Frozen Fourier Neural Operators Under Simulated Climate Shift**

### Study framing

Conventional temperature-forecast scores can conceal the practical difficulty of detecting *persistent* high-temperature episodes. This study evaluates whether historical-frozen neural operators preserve three-day extreme-temperature events across simulated future-climate targets, and how event Recall, false-positive rate (FPR) and continuity change with different extreme-tail model weights and *prespecified* forecast-temperature perturbations. Climate-shift evaluation is model-to-model, not a demonstration of operational meteorological predictive skill.

## 1. Experimental setting

Three independent CMIP6 GCM members—AWI-CM-1-1-MR (AWI), BCC-CSM2-MR (BCC), and CAMS-CSM1-0 (CAMS)—provide distinct climate-model sources. For each member, frozen historical-model checkpoints were evaluated over summer target windows of 91 consecutive days in 2040 and 2050 under SSP245 and SSP585. The 12 GCM×year×SSP cells are **correlated within only three independent GCM members**; individual model seeds, grid cells, and event days are not additional GCM replications.

Historical training preceded the future evaluation. The original checkpoint design was frozen prior to SSP testing, with original 1980–2004 training and 2005–2014 model-selection periods. The original experiment contains 54 frozen model checkpoints across three source members; for the present comparison, the focus is on FNO configurations using standard historical weighting (1×) or increased extreme-tail weighting (4×), three frozen seeds each, and persistence as a reference.

For each native latitude–longitude cell, the reference definition is a temperature (daily-mean TAS) strictly exceeding its original **Historical-training, month-local P95** for at least three consecutive days. The event-day mask includes each qualifying day in a run. Summer-window boundaries are not extended into neighboring unseen days. The metric is same-pixel coincidence of qualifying event days; it is not a spatial heatwave-object tracking benchmark.

Confusion areas use cosine(latitude) weights:

\[
TP=\sum_{t,i,j}w_i\,\mathbb{1}(E_{tij}=1,\widehat E_{tij}=1),\qquad
w_i=\cos(\varphi_i).
\]

FP, FN and TN use analogous partitions. Recall is TP/(TP+FN), Precision is TP/(TP+FP), and **FPR is FP/(FP+TN)**; importantly FPR is *not* 1−Precision. For model/weight comparisons, report arithmetic means of the original 3-seed×4-condition rates within each GCM; do not silently pool grid-cell areas across GCMs or treat the 12 rates as independently sampled models.

## 2. Results

### 2.1 Increasing extreme-tail weighting improves event Recall and increases FPR

The 0 K source-native exploratory operating points show that moving from 1× to 4× extreme-tail weighting increased three-day qualified event-day Recall in all three independent source members. The average Recall improvements were **+3.693 percentage points for AWI**, **+7.617 for BCC**, and **+15.185 for CAMS**. These benefits were accompanied by increases in the native weighted FPR of **+0.276, +1.368 and +1.366 points**, respectively. Thus, emphasizing high-tail conditions improved positive-event detection but shifted the model to an operating point with more false-positive qualified event days. The earlier v5.65 source-derived audit reproduces the same broad direction but belongs to a distinct source reconstruction stream.

| GCM | FNO 1× Recall / FPR | FNO 4× Recall / FPR | ΔRecall (pp) | ΔFPR (pp) |
|---|---:|---:|---:|---:|
| AWI | 72.610% / 5.263% | 76.303% / 5.538% | +3.693 | +0.276 |
| BCC | 62.181% / 3.082% | 69.798% / 4.450% | +7.617 | +1.368 |
| CAMS | 45.055% / 1.374% | 60.240% / 2.740% | +15.185 | +1.366 |

Rounding can yield a 0.001 pp difference between subtracting displayed percentages and differences computed before rounding; the archived source CSV and manuscript-ready exact summary are authoritative.

### 2.2 Prespecified forecast offsets trace a substantial Recall–FPR trade-off

To assess sensitivity to forecast temperature, a fixed grid of additive perturbations Δ = {−1, −0.5, 0, +0.5, +1} K was applied to the *frozen forecast TAS*, while the reference TAS and original Historical-training P95 were held fixed. Offsets were defined a priori and **never selected by examining future SSP event labels**.

Across the grid, increasing the added temperature changed native event-day classifications and generally increased both Recall and FPR, consistent with the monotonic event-mask property confirmed by the archived analysis code. For FNO 4×, the descriptive 0 K Recall / FPR pairs were 76.303% / 5.538% (AWI), 69.798% / 4.450% (BCC), and 60.240% / 2.740% (CAMS). At +1 K, those values were 94.552% / 20.877%, 90.638% / 18.096%, and 87.990% / 13.107%. At −1 K, they were 41.463% / 1.010%, 31.140% / 0.622%, and 24.765% / 0.386%, respectively. Higher Recall in these retrospective perturbations **does not imply a better deployed classifier**, because false alarms increase and thresholds were not calibrated on an independent Historical window.

### 2.3 The relative gain from extreme-tail weighting depends on operating point

The advantage of 4× versus 1× was **not constant across the five fixed offsets**. From 0 to +1 K, mean 4×−1× Recall benefit decreased from +3.693 to +1.173 pp (AWI), +7.617 to +2.897 pp (BCC) and +15.185 to +7.997 pp (CAMS). Over the same 0 to +1 K change, the additional 4×−1× FPR cost rose from +0.276 to +0.455 pp (AWI), +1.368 to +2.271 pp (BCC) and +1.366 to +3.768 pp (CAMS). Thus, the incremental detection benefit of high-tail weighting can diminish as an operating point approaches high Recall, while its extra false alarms still increase. This is a **descriptive interaction between model weighting and forecast perturbation**, not a causal estimate of warming effects.

### 2.4 A source-equivalence investigation isolates three threshold-border discrepancies

The older v5.65 source-derived reconstructed 84 confusion records and the newer v5.68 direct-native frozen-forecast event-mask calculations agree to the strict pre-existing tolerance on **81/84** records. All three discrepancies occur for AWI (the other two GCMs match 28/28 each). The reference positive-event areas match to numerical roundoff. A targeted, *read-only counterfactual* adjustment of one exactly-P95 `float32` forecast grid value upward by one representable step reproduces the historical difference in each of the three anomalous cases:

| Frozen source | Original arm / seed | Counterfactual increase in weighted TP | Counterfactual increase in weighted FP |
|---|---|---:|---:|
| AWI 2040 SSP245 | 4× / 11 | +1.673630 | +0.836815 |
| AWI 2040 SSP585 | 1× / 33 | 0 | +0.893769 |
| AWI 2050 SSP245 | 1× / 33 | 0 | +3.347261 |

This shows a **sufficient numerical mechanism for the specific differences**, not proven historical causation. The source-level unarchived original v5.46 Kelvin tensors prevent independent demonstration that the older inference actually produced the counterfactual value. Accordingly, no 84/84 PASS, reconstructed-forecast replacement, threshold retuning, or relaxed tolerance is warranted.

## 3. Discussion

### 3.1 Extreme-event fidelity is not identical to average forecast accuracy

Three-day event qualification creates a nonlinear mapping from temperature forecasts to operationally meaningful detection outcomes. Small forecast changes near a Historical P95 threshold can add or remove one or several event days if they complete or break a consecutive-day run. Consequently, two temperature forecasts close in ordinary error space may differ in event Recall, FPR, continuity or alert burden. These findings justify pairing conventional mean-error diagnostics with explicitly defined persistent-event metrics.

### 3.2 Detection benefits must be reported together with false-alarm burden

The positive changes in Recall under increased high-tail weighting are accompanied by measurable FPR increases. A model that appears favorable under Recall alone may not be preferable for applications with meaningful alert costs. The present comparisons are **retrospective model diagnostics**; real alert-policy decisions would require independently selected operating points and a specified cost/budget function, not a “best” offset selected on future SSP outcomes.

### 3.3 Distribution-shift analysis needs more than a single threshold

Fixed forecast-temperature perturbations expose the sensitivity of extreme-event metrics to the operating point. The sensitivity can be larger than the 4×−1× training-weight contrast and differs among GCMs. However, **adding +1 K to predicted TAS is not the same as a physical +1 K warmer climate**, and the present fixed-grid curves should be described as prediction/decision-sensitivity diagnostics alongside, not as substitutes for, physically modeled scenario comparison.

### 3.4 Reproducibility and numerical edge cases are part of scientific ML validity

The explicit 81/84 mismatch and one-ULP counterfactual analysis illustrate why strict data lineage, original source hashes, frozen-checkpoint provenance, and transparent failed gates matter. Silently tolerating small differences at a threshold boundary could conceal a scientifically meaningful change in an event-based metric. The project therefore keeps the v5.65 reconstructed-source and v5.68 direct-native streams separate, while publishing the discrepancy diagnostics and raw-prediction-based exploratory outcomes.

### 3.5 Limitations

This study contains only **three independent GCM members**, with repeated correlated source years, scenarios, model seeds, times and spatial cells. Descriptive summaries cannot establish climate-model population significance, independent uncertainty intervals, or causal effects attributable to FNO architecture. The inputs are **simulated native daily-mean TAS**, not observed local meteorological temperatures, maximum daily temperature, or human heat-health exposure. The fixed offsets are not independent Historical calibration and may not represent an actionable real-time warning threshold. The exact three-record historical-source difference remains unresolved. The experimental results do not show deployment readiness or external operational predictive skill.

## 4. Supplementary Methods and reproduction

### S1. Frozen data provenance and target windows

All future SSP comparisons use original exported native 91-day continuous summer target windows, original frozen Historical-only checkpoints, and original Historical monthly-local P95 references. AWI, BCC and CAMS exporter artifacts, including file SHA manifests and checkpoint identities, were restored and validated in automated analysis. The source GCMs share the same high-level methodology but retain their native grid geometry.

### S2. Predeclared sensitivity experiment

At each 91-day GCM/year/SSP window, and for each original frozen FNO weight/seed, generate five forecast arrays defined by `T̂_Δ = T̂ + Δ`, with Δ fixed at −1, −0.5, 0, +0.5, +1 K. The reference temperature, cell-specific monthly Historical P95 and time index remain unchanged. Persistence is included only at its original **0 K** operating point. For each pair, compute the >P95 exceedance mask, qualify runs of at least three days, and accumulate cosine-latitude-weighted confusion areas. The 12 GCM×year×SSP reference windows × (six FNO seeds×five offsets + one persistence) give exactly **372 source-native descriptive rows**.

### S3. Quality gates

The independent v5.68 direct-native exploratory workflow enforces 372 unique source/seed/condition/offset identities, 30 summaries, exact pinned exporter run IDs, source file hashes, fixed offset membership, and monotonic event-mask/denominator invariants. It also executes an independent original-source mismatch inventory and labels the results **DIRECT_NATIVE_EXPLORATORY_NOT_ORIGINAL_84ROW_EQUIVALENT**, rather than issuing a false pass. The strict 84-row source equality workflow is separate and currently fails on three AWI records.

### S4. Figure construction

**Figure 1: Recall–FPR operating curves.** Plot mean FPR on the horizontal axis and mean Recall on the vertical axis, separately by source GCM and FNO training weight, at the five fixed offsets. Zero-offset observations are identified explicitly. Connected points are descriptive operating-point traces, not time sequences or independent replications.

**Figure 2: 4× vs 1× benefit–cost contrast.** For each GCM/offset, subtract the mean 1× Recall and FPR from the mean 4× corresponding rates; plot these changes in percentage points with the zero-offset contrast highlighted. A positive horizontal FPR change represents an additional false-alarm burden.

The source CSV, plot generator, PNG/SVG images, and hash manifest are available from [figure CI run #46960248752](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46960248752) and [direct-native experiment run #46774366850](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850). A later plot-hardening workflow adds additional data-tampering checks; its complete success must be checked separately before citing that later revision.

### S5. Statistical reporting

Report results as within-GCM arithmetic means and clearly label four year/SSP conditions and three seeds as correlated repeated results. Do not treat pixels, days, six FNO seeds or 12 scenario-years as independent GCM ensembles. These tables and plots are descriptive; no GCM population-level inferential statement, p-value or confidence interval is claimed.

## 5. Evidence and manuscript assembly checklist

**Confirmed working evidence**

- [Completed direct-native 372-row Actions run](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850), [original artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850/artifacts/15555207262).
- [Completed two-figure Actions run](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46960248752), [figure artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46960248752/artifacts/15649257723).
- [Verified v5.65 source-derived confusion reconstruction](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588).
- [Failed strict v5.68 84-row original-equivalence audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46749310322); [specific one-ULP discrepancy analysis](E1_V568_AWI_ONE_ULP_P95_BOUNDARY_FORENSICS_2026-12-01.md).
- [Original exact 30-row descriptive results and provenance](E1_V568_CI_REPRODUCED_DIRECT_NATIVE_FIXED_GRID_RESULTS_2026-12-02.md); [offset-dependent weighting analysis](E1_V568_DIRECT_NATIVE_OFFSET_DEPENDENT_WEIGHTING_EFFECTS_2026-12-02.md).

**Required before journal submission**

- Resolve original source-equivalence ambiguity or justify a clearly specified, internally coherent single analysis stream; do not silently merge reconstructed and direct-native results.
- Independently verify years, data provenance, original source model configuration, reference grid masks, Historical-only fitting/selection windows and all manuscript numbers.
- Define a target journal and prepare complete Introduction / Related Work with systematically verified citations; prepare full baseline comparisons, uncertainty/reporting policy, figure numbering and manuscript declarations.
- If claiming a calibrated alert model, run a genuinely independent Historical calibration and prospective/held-out test; do not retrospectively optimize the reported fixed perturbations on future labels.
- Distinguish the research question about generalized climate-domain skill from the more limited perturbation analysis, and assess external GCM or observed-data validation before making general operational claims.

**Not yet submitted for publication.**
