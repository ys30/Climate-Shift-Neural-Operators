# Climate-Shift Neural Operators

**Evaluating neural-operator robustness under future climate shifts**  
*Research project · Scientific machine learning · Climate modeling · Reproducible evaluation*

Can a neural operator trained on historical climate simulations reliably detect **persistent extreme-temperature events** in simulated future climates—and what happens to false alarms when detection improves?

This repository provides a reproducible investigation of **Fourier Neural Operator (FNO)** temperature forecasts, historical-only model training, out-of-distribution CMIP6 evaluation, event-based metrics, and failure analysis. The emphasis is not just forecast RMSE: it is whether predictions preserve **multi-day extremes, event continuity, and useful detection–false-alarm operating points**.

> **Research maturity:** Multi-GCM experiments, original frozen-model source audits, 372-row direct-native sensitivity analysis, and publication-quality exploratory figures have run successfully in GitHub Actions. A strict cross-version source-equivalence check remains **81/84 matching records**, not fully verified. This project is **research/prototype work**, not an operational or deployed forecasting service.

## At a glance

| Dimension | What was done |
|---|---|
| **Scientific ML** | Evaluated historical-only frozen FNO models and a persistence baseline for native daily-mean near-surface air temperature (TAS) |
| **Climate datasets** | Three independent CMIP6 GCM members: **AWI-CM-1-1-MR, BCC-CSM2-MR, CAMS-CSM1-0** |
| **Distribution shift** | Assessed 2040 and 2050 summers under **SSP245** and **SSP585**; years and SSPs are correlated conditions within each GCM |
| **Experiment design** | **54 frozen Historical-only checkpoints**; FNO standard (**1×**) versus extreme-tail-weighted (**4×**) models, with three seeds per weight |
| **Extreme-event fidelity** | Same-grid-cell **≥3 consecutive days** above the Historical-training monthly-local **95th percentile (P95)** |
| **Diagnostics** | Area-weighted TP/FP/FN/TN, Recall, Precision, **FPR = FP / (FP + TN)**, episode continuity, and threshold-edge behavior |
| **Reproducibility** | Original-artifact provenance, checkpoint and archive hashes, regression tests, and GitHub Actions jobs producing results and figures |

**Stack:** Python, PyTorch, NumPy, SciPy, xarray / Zarr, CMIP6 model outputs, Matplotlib, pytest, GitHub Actions. The scientific work includes model evaluation and source-frozen inference; it should not be described as a deployed production ML platform.

## New verified 1970s retrospective Historical holdout and source forensics (v5.92–v5.99)

**Important design distinction:** These **1970–1979 Historical retrospective back-tests** precede original FNO training (**1980–2004**) and checkpoint selection (**2005–2014**). Original forecast seed-specific scalar bias was fitted only on **1960–1969**. Results do **not** constitute prospective SSP generalization, nor are they directly interchangeable with the earlier 2040/2050 SSP experiments.

- [v5.92 paired-year bootstrap — SUCCESS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600): in the three original GCM members, the 1960s-fit corrected FNO reduces the 1970s retrospective mean-temperature RMSE point estimate relative to native Persistence, but also has a lower qualified ≥3-day hot-event Recall and CSI point estimate. Intervals are exploratory within each GCM, not GCM-population inference.
- [v5.93 leave-one-year-out — SUCCESS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47606583733): all ten one-summer omissions per GCM retain these three descriptive contrast directions; these are overlapping sensitivity reanalyses, not independent replicates.
- [v5.94 same-seed correction effect — SUCCESS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47606634224): scalar correction lowers mean event Recall in all three GCMs, but CSI response differs; **BCC's CSI improves relative to its own uncorrected FNO**, though it remains below Persistence.
- [v5.95 fixed training-only P95 event-margin audit — SUCCESS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47607686219): hot-event Recall loss is not restricted to near-threshold observed targets.
- [v5.96 event-run failure taxonomy — SUCCESS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47609665698) and [v5.97 source-replayed manuscript figures — SUCCESS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47610471060): original native event runs reveal large complete-omission fractions, especially in BCC/CAMS. Operational event categories do not identify physical or causal error mechanisms.
- [v5.98 original 84-row discrepancy inventory — SUCCESS as forensics, NOT 84/84](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47674354959) and [v5.99 float32 equality-boundary forensic — SUCCESS as forensics, NOT 84/84](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47675645719): strict legacy 2040/2050 SSP source replay remains **81/84**. Three AWI source rows differ due to sensitivity at exactly tied archived float32 prediction/P95 values; changing *only those tied predictions* by one float32 ULP reproduces older source metrics, without proving how the unarchived original pre-cast forecasts were computed. **The original strict `forecast > P95` definition and mismatch gate are unchanged.**

Detailed evidence: [v5.92 uncertainty](docs/E1_V592_THREE_GCM_PAIRED_YEAR_BOOTSTRAP_RESULTS_2026-12-05.md), [v5.94 incremental correction](docs/E1_V594_BIAS_CORRECTION_INCREMENTAL_EFFECT_RESULTS_2026-12-05.md), [v5.96 run taxonomy](docs/E1_V596_THREE_GCM_REAL_HISTORICAL_HOT_RUN_FAILURE_RESULTS_2026-12-05.md), [v5.98 old source mismatch](docs/E1_V598_LEGACY_84ROW_AWI_SOURCE_MISMATCH_FORENSICS_2026-12-06.md), and [v5.99 original float32 source boundary](docs/E1_V599_AWI_P95_FLOAT32_TIE_SOURCE_FORENSICS_2026-12-06.md).

## Important negative baseline result — CI verified

The [same-condition Persistence comparison #47036284405](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405) is **successful** (original CSV [artifact #15684699105](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405/artifacts/15684699105)). At the original **0 K** operating point, Persistence has **higher three-day heat-event Recall than FNO 1× and FNO 4× in all three source GCMs**. Mean event-day Recall is **83.01% vs 76.30%** (Persistence vs FNO4×, AWI), **85.77% vs 69.80%** (BCC), and **79.11% vs 60.24%** (CAMS). Mean FPR for FNO4× also exceeds Persistence by **+1.45, +1.23, +0.39 pp**. All 12 correlated year–SSP conditions show an FNO4× Recall deficit; these are **not 12 independent GCMs**.

This changes the interpretation: **4× extreme-tail weighting improves FNO relative to 1×, but does not establish superiority to a simple original forecast baseline**. [Detailed source-matched Results, source pipeline and limitations](docs/E1_V568_CI_VERIFIED_PERSISTENCE_FNO_BASELINE_2026-12-02.md). The v5.65↔v5.68 source-equivalence status remains **FAILED (81/84)**. The baseline's forecast construction and lead-time comparability still require independent review before causal interpretation.

## Selected findings

At the **unshifted forecast threshold** (0 K), raising the FNO training extreme-tail weight from 1× to 4× improved event-day Recall but increased the false-positive rate across all three simulated GCM members.

| Independent GCM | FNO 4× − FNO 1× event Recall | FNO 4× − FNO 1× FPR |
|---|---:|---:|
| AWI | **+3.69 percentage points** | +0.28 pp |
| BCC | **+7.62 pp** | +1.37 pp |
| CAMS | **+15.19 pp** | +1.37 pp |

These values come from [CI-reproduced direct-native evaluation](docs/E1_V568_CI_REPRODUCED_DIRECT_NATIVE_FIXED_GRID_RESULTS_2026-12-02.md) and are consistent in direction with the separately [source-audited v5.65 reconstructed analysis](docs/E1_V566_VERIFIED_EVENT_DAY_FPR_TRADEOFF_RESULTS.md). They are **descriptive within-GCM averages**, not population confidence intervals or generalization claims across dozens of independent climate models.

In a prespecified **372-row sensitivity analysis**, additive forecast-temperature perturbations from **−1 K to +1 K** produced substantial Recall–FPR operating-point changes. For the 4× FNO at 0 K, mean Recall/FPR were **76.30% / 5.54% (AWI)**, **69.80% / 4.45% (BCC)** and **60.24% / 2.74% (CAMS)**. These *forecast perturbations* probe sensitivity; they are **not estimates of climate warming**, optimized thresholds, or an independent Historical calibration.

A particularly instructive reproducibility finding: **three of 84 strict original-source comparison records differ** for AWI. A single threshold-equal `float32` forecast value moved up by one representable step reproduces the difference in each case—illustrating how ≥3-day event logic can amplify near-threshold numerical changes. This counterfactual identifies a sufficient mechanism but does not establish the historical cause; the original 84/84 equivalence gate remains **failed**. [Technical forensics](docs/E1_V568_AWI_ONE_ULP_P95_BOUNDARY_FORENSICS_2026-12-01.md).

## Literature-backed research positioning

The [Introduction and 2024–2026 related-work review](docs/E1_V568_INTRODUCTION_LITERATURE_POSITIONING_2026-12-02.md) evaluates existing FNO downscaling, SFNO climate emulation, idealized warming tests, and recent historical-only OOD work. The defensible research contribution is **persistent-event detection and false-alarm evaluation under frozen-Historical CMIP6 source shifts**, together with reproducible threshold-boundary forensics—not a claim to invent FNO or to be the first climate OOD study.

## Original v5.46 AWI source-metric verification — new independent evidence

The [original-source per-seed audit #46984305441](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46984305441) **completed successfully** and archived [all 28 direct v5.46-v5.68 AWI Recall/Precision comparisons](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46984305441/artifacts/15661820172). Exactly **25/28** archived original v5.46 AWI per-seed metrics agree with v5.68; the remaining three are precisely the previously identified source-mismatching arms. This independently shows the discrepancies are **not artifacts introduced solely by the later v5.65 reconstructed confusion counts**. A [full scientific audit explanation](docs/E1_V568_AWI_V546_ORIGINAL_DIRECT_METRIC_CROSSCHECK_2026-12-02.md) includes all original and direct metric values. The older raw Kelvin predictions are not archived in this comparison, so the historical numerical cause remains unresolved and the strict three-GCM source equivalence gate remains **81/84, FAILED**.

## One-step-ahead baseline timing — source-code verified

The original AWI, BCC and CAMS prediction readers pair **daily TAS on native day t** with the **next day t+1** target for both the frozen FNO and Persistence. Persistence carries TAS(t) forward, while FNO applies frozen Historical-trained weights to that same input. The resulting **≥3-day heat-event Recall/FPR** is scored *retrospectively* over a sequence of one-day-ahead forecasts, **not** as a three-day-advance warning. See the [lead-time/source parity audit and pending exact archived-lag CI](docs/E1_V568_PERSISTENCE_FNO_LEAD_TIME_INFORMATION_PARITY_2026-12-02.md) and [one-day source-array verification workflow](.github/workflows/e1-cmip6-v568-one-day-information-parity.yml). Results remain simulated, descriptive and **81/84 cross-version source equivalent (FAILED)**.

## New v5.69 true 1-, 3-, and 5-day forecast horizons — source-backed extension

Two archived GitHub Actions runs have **succeeded**: [three-GCM common-target Persistence](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47159944970) (12 correlated GCM/year/SSP cells × 3 horizons) and [one AWI 2040 SSP245 original-frozen autoregressive FNO pilot](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47160137193) (six weight/seed arms × 3 horizons, **no teacher forcing**). All comparisons use the same **87 target days** (June 6–Aug 31). Persistence Recall degrades with longer lead for AWI/BCC/CAMS. In the **single AWI pilot only**, lead-5 FNO 4× Recall is **44.88%** vs **39.67%** for Persistence, **but** FNO 4× FPR is **20.10%** vs **13.04%**, and FNO RMSE is higher. Do **not** interpret that pilot as three-GCM superiority. [Full archived comparative results and limitations](docs/E1_V569_CI_VERIFIED_MULTILEAD_PERSISTENCE_AND_AWI_FNO_PILOT_2026-12-03.md). Main older strict source-equivalence remains **81/84 FAILED**.

## v5.70 four-condition AWI multistep FNO — CI verified; BCC/CAMS underway

[AWI all-four-condition 1/3/5-day source-backed frozen FNO CI #47169702386](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386) **succeeded**, archiving 84 matched forecast-condition/model/lead records. At **5-day** lead, AWI FNO 4× averaged **44.519%** event-day Recall vs Persistence **42.017%** (difference **+2.502 pp**), **but** FPR was **20.602%** vs **14.075%** (**+6.526 pp**) and RMSE was **3.310 K** vs **3.245 K**. All four correlated year×SSP conditions showed the same Recall-crossover sign and increased FPR, but constitute **only one independent GCM**. [Complete v5.70 source table, original SHA and claims limitations](docs/E1_V570_CI_VERIFIED_AWI_FOUR_CONDITION_RECURSIVE_RESULTS_2026-12-03.md). A separate [BCC/CAMS original frozen CI workflow](.github/workflows/e1-cmip6-v571-bcc-cams-recursive-four-case.yml) is being evaluated; do not claim three-GCM recursive FNO confirmation until both additional GCMs pass. Strict older zero-offset cross-version original source equivalence **81/84 (FAILED)**, unchanged.

## v5.71 three independent GCM frozen recursive FNO results — heterogeneous lead dependence

[AWI v5.70](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47169702386) and [BCC/CAMS v5.71](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47179835521) original-frozen source workflows all **succeeded**. Their 252 combined original condition/model/lead/seed records cover exactly the same **87 target days** at true 1/3/5-day leads with no teacher forcing. **Five-day FNO 4× minus Persistence Recall: AWI +2.502 pp; BCC −14.856 pp; CAMS −6.976 pp.** AWI's crossover was accompanied by **+6.526 pp FPR**, while BCC and CAMS still have lower FNO RMSE but worse Recall than Persistence at five days. This demonstrates **GCM-dependent differences between mean temperature skill and persistent extreme-event detection**, not universal FNO superiority. Full results and nuanced scientific limits: [three-GCM source comparison](docs/E1_V572_THREE_GCM_TRUE_MULTILEAD_FNO_HETEROGENEITY_2026-12-03.md); [independent three-source synthesis CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47222570086) (separate CI validation status should be checked). The older strict cross-version audit remains **81/84 (FAILED)**.

## v5.73 RMSE–extreme-event fidelity mismatch across GCMs (new)

Using the original CI-successful AWI, BCC and CAMS frozen autoregressive 1/3/5-day archives on the **same 87 target days**, the matched **FNO 4× versus Persistence** comparison shows **32/36 correlated year×SSP×lead contrasts with lower FNO RMSE yet also lower persistent-event Recall**. Specifically, AWI 8/12, BCC 12/12 and CAMS 12/12; this is a *descriptive inventory* within **n=3 independent GCMs**, not 36 independent samples. At five days, FNO 4× predicted-to-reference qualifying event area ratios are **1.196 AWI**, **0.801 BCC**, **0.859 CAMS**, suggesting different detection/overforecast operating characteristics; source-native CSI is lower than Persistence in all three GCMs. This is **not yet a causal attribution** of threshold proximity, weather bias, forecast variance or event run-length errors. [Detailed original-area audit and limitations](docs/E1_V573_THREE_GCM_RMSE_EVENT_RECALL_DISCORDANCE_2026-12-03.md) · [Source-matched diagnostic CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47225706398) (check its actual conclusion). Original historical strict equivalence remains **81/84 (FAILED)**.

## v5.72/v5.73 joint CI verified; v5.74/v5.75 daily mechanism tests underway

The independent [three-GCM 252-row joint audit (v5.72)](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47222570086) and [matched RMSE–Recall/event-area diagnostic (v5.73)](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47225706398) have both **SUCCEEDED**. The finding that FNO 4× has lower RMSE but worse persistent-event Recall in **32/36 correlated GCM×case×lead contrasts** is source-backed and descriptive (**3 independent GCMs, not 36**).

To move from metric discordance toward candidate explanations, [v5.74 AWI original-frozen daily mechanism CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435134365) and [v5.75 separate BCC/CAMS original-frozen CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435332210) now test *true five-day* daily TAS errors on a common 87-day target window: signed bias conditional on true P95 exceedance, errors within ±1 K of original Historical cell/month P95, daily exceedance misses, and predicted/reference per-pixel temporal standard deviation. They restore independent frozen source-specific checkpoints and require 24 one-step archive replay checks per GCM. **No mechanism results or causal claims before source CI passes.** [Predeclared v5.74 diagnostic protocol](docs/E1_V574_AWI_FIVE_DAY_NATIVE_DAILY_MECHANISM_PROTOCOL_2026-12-04.md). Historical cross-version equivalence **81/84 remains FAILED**.

## v5.74–v5.76 five-day daily error mechanisms — three original GCM jobs verified

[AWI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435134365) and [BCC/CAMS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47435332210) original frozen FNO **true five-day** daily error runs have all **SUCCEEDED**, with independent Historical source and 24 one-step archived checkpoint replay checks per GCM. Native daily results reveal a plausible explanation for lower RMSE yet worse persistent-event Recall: BCC/CAMS FNO 4× **underpredicts truly P95-hot days more than Persistence** (−2.605 vs −2.081 K; −2.801 vs −2.566 K, respectively), **damps temporal SD** (forecast/reference 0.796/0.795 vs Persistence 1.024/1.018), and **misses more actual daily P95-hot areas** (63.03% vs 48.82%; 75.19% vs 67.24%). AWI differs: FNO 4× has less hot-tail negative bias, fewer misses, but more daily false-hot detections. These are descriptive associations, **not causal attribution**. [Full source results and limitations](docs/E1_V576_THREE_GCM_FIVE_DAY_P95_BIAS_AND_TEMPORAL_VARIANCE_2026-12-04.md); [independent three-GCM audit workflow](.github/workflows/e1-cmip6-v576-three-gcm-five-day-daily-mechanism-audit.yml) (check its conclusion). Old strict original-equivalence **81/84 FAILED**, unchanged.

## v5.76 audited; v5.77 original-frozen event-run diagnostics in CI

[The independent three-GCM lead-five native-daily v5.76 audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47438105126) **SUCCEEDED**, independently validating 84 original native model diagnostic records and nine GCM/model averages. A new original-frozen [v5.77 AWI](.github/workflows/e1-cmip6-v577-awi-five-day-event-duration.yml) and [v5.77 BCC/CAMS](.github/workflows/e1-cmip6-v577-bcc-cams-five-day-event-duration.yml) **five-day event-duration and threshold-margin experiment** is implemented and awaiting its own CI result: a true ≥3-day hot run may disappear, fragment into shorter streaks, or remain contiguous; tests quantify these possibilities separately and compare native P95 margins in fixed (0,1], (1,2], >2 and [−1,0] K bins. [Registered protocol and limitations](docs/E1_V577_FIVE_DAY_NATIVE_EVENT_RUNS_THRESHOLD_DISTANCE_PROTOCOL_2026-12-04.md). **Do not report v5.77 mechanism outcomes before source-backed CI success**. Historical strict cross-version original source equivalence still **81/84 FAILED**.

## v5.77 actual native event-run test CI passed; v5.78 joint audit submitted

All original-frozen [AWI v5.77](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467435) and [BCC/CAMS v5.77](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467451) true five-day event-run/P95-distance tests have **SUCCEEDED** following a synthetic test-fixture correction. At 5-day lead, the percentages of **true qualifying ≥3-day event runs entirely missed** (Persistence vs FNO4×) are AWI **32.05% vs 35.09%**, BCC **31.09% vs 52.62%**, CAMS **39.05% vs 56.07%**. Fractions retaining at least three forecast-hot consecutive days *inside the true run* are AWI **36.19% vs 40.10%**, BCC **38.12% vs 27.96%**, CAMS **23.37% vs 21.89%**. In BCC/CAMS FNO4× hot-day misses persist even on *true target days more than 2 K above Historical P95*, so the deficit cannot be attributed solely to marginal threshold crossings. The true-run interior metric is different from original event-day Recall/FPR; window edges are censored, and **any uncovered event day does not necessarily mean fragmentation**. Three independent GCMs, four correlated conditions per GCM; noncausal descriptive evidence only. [All source metrics and boundary conditions](docs/E1_V578_THREE_GCM_CI_SOURCE_VERIFIED_EVENT_RUN_LENGTH_AND_P95_2026-12-04.md) · [independent three-source audit](.github/workflows/e1-cmip6-v578-three-gcm-event-run-joint-audit.yml) (verify actual CI conclusion). The pre-existing strict original cross-version source equivalence **81/84 remains FAILED**.

## v5.78 original three-GCM event-run audit passed; v5.79 fixed perturbation sensitivity underway

[Independent source-backed v5.78 three-GCM joint event-run/P95 audit #47479372091](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47479372091) has **SUCCEEDED**, validating 84 original native lead-five episode/threshold-distance source rows (3 independent GCMs, four correlated year/SSP future cases each). The previous BCC/CAMS strong event omission finding is therefore independently archived and verified, but **not causally attributed**.

A new **predeclared sensitivity—not calibration** evaluates whether original FNO4× true-five-day event detection changes after adding fixed **+0.5 K**, applying **1.1× anomalies about the original Historical-only training mean**, or both *only after* the original frozen five autoregressive steps. No future SSP truth is used to fit either fixed number. This does **not isolate variance** (historical-mean scaling can also change mean bias), does not establish causality or guaranteed forecast improvement. [Exact design and limitations](docs/E1_V579_FIXED_HISTORICAL_MEAN_SHIFT_AMPLITUDE_SENSITIVITY_PROTOCOL_2026-12-04.md). Check independent runs [AWI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489761647) and [BCC/CAMS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489776217) before using numerical outcomes. Legacy strict cross-version source equivalence **81/84 FAILED**.

## v5.79 original-source fixed five-day perturbation results verified, v5.80 joint audit

Original-frozen [AWI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489761647) and [BCC/CAMS](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489776217) **v5.79 fixed five-day postprocessing sensitivity jobs SUCCEEDED**. A deliberately **unfitted +0.5 K** postprocess shift raised FNO4× event-day Recall by **+8.90 pp AWI, +8.68 pp BCC, +8.60 pp CAMS**, but also raised FPR by **+6.34, +4.56, +4.20 pp**, respectively. A fixed **1.1× anomaly amplification about the original Historical training mean** increased Recall even more, but sharply raised FPR and generally worsened RMSE. These are **not calibrated improvements, variance-isolation or causal findings**: fixed parameters are not fitted with future truth, and the Historical-mean-centered transform also changes mean level. Full source results: [v5.79/v5.80 report](docs/E1_V580_CI_VERIFIED_SOURCE_V579_FIXED_PERTURBATION_RESULTS_2026-12-05.md). An [independent v5.80 three-GCM source join](.github/workflows/e1-cmip6-v580-three-gcm-fixed-intervention-joint-audit.yml) must be checked separately for its actual conclusion. **Historical strict source equivalence remains 81/84 FAILED**.

## v5.80 original 156-row audit passed; v5.81 leave-one-GCM-out policy transfer

[Independent v5.80 original-source three-GCM fixed perturbation audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494034811) **SUCCEEDED** (156 source prediction records, 15 GCM model/intervention means). Next, [v5.81 true leave-one-GCM-out selection workflow](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494929077) tests whether choosing one of four **already fixed** FNO4× output adjustments using the *other two GCMs' SSP* results transfers to the held-out third GCM. Selection maximizes training-source **Recall − FPR** subject to a training-source RMSE increase cap of +0.10 K. Preliminary original-artifact local folds all select **+0.5 K**, but heldout FPR increases in all three models, so this **is not demonstrated operational improvement**. This is **SSP source-model transfer, NOT Historical-only calibration**, not independent-year validation or causal mediation. [Exact protocol and original-source status](docs/E1_V581_LEAVE_ONE_GCM_OUT_FIXED_FNO_POLICY_TRANSFER_2026-12-05.md); v5.81 CI conclusion must be independently checked. Old strict source equivalence is still **81/84 FAILED**.

## v5.81 SSP-source L1GCMO and v5.82 independent Historical source preflight

The independent [v5.80 three-GCM 156-record fixed postprocessing audit](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494034811) **SUCCEEDED**. A [v5.81 leave-one-GCM-out policy](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494929077) is submitted to select among the four already fixed FNO4× output transformations using only the *other two GCMs' SSP-source labels*, then evaluate the untouched heldout GCM. **This is not Historical-only calibration** and its independent CI must be checked before claiming success.

The new **v5.82 real-data source-integrity gate** requires full, consecutively sampled **1960–1969** Historical daily TAS for correction-fitting and separately held-out **1970–1979** full Historical daily TAS, with strict native Gregorian/noleap time checks, source SHA256, original frozen-source identity and no overlap with the original **1980–2004 train / 2005–2014 checkpoint-selection** cohorts. Only **synthetic preflight unit tests** have been submitted; **no real v5.82 Historical daily exports or calibration results exist yet**, and the backwards pre-training Historical periods would not establish prospective chronological or future SSP validation. [Source coverage gate and scientific limitations](docs/E1_V582_INDEPENDENT_HISTORICAL_CONTIGUOUS_CALIBRATION_DATA_GATE_2026-12-05.md). The original strict cross-version source equivalence remains **81/84 FAILED**.

## v5.81/v5.82 confirmed; v5.83 launched REAL BCC Historical full-daily source pilot

Independent [v5.81 leave-one-GCM-out original frozen FNO transfer CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494929077) **SUCCEEDED**. This selects a fixed adjustment using the *other two GCMs' SSP results*: it is **not Historical-only calibration**, prospective independent-year testing, or evidence of operational improvement. Independent [v5.82 full Historical daily native-calendar preflight synthetic tests](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47495862245) also **SUCCEEDED**, but **no real Historical dataset** was verified by those tests.

The new [v5.83 BCC actual-source export CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47549861519) now attempts to obtain the real original BCC-CSM2-MR `historical/day/tas` **1960–1969 and 1970–1979** contiguous full native noleap 23×23 daily TAS fields (**3,650 + 3,650 = 7,300 days**), checks them against immutable v5.1 Historical catalog/source identity and v5.82 source integrity gates, and archives source data for later Historical correction experiments. **Check v5.83 actual CI and artifacts before claiming export success. There are no fitted corrections or real independent calibration results yet.** These earlier Historical periods are backward relative to original 1980–2014 frozen model development, so not prospective chronological validation. [Full source plan, code and limitations](docs/E1_V583_REAL_BCC_PRE1980_NATIVE_HISTORICAL_SOURCE_EXPORT_2026-12-05.md). Legacy strict 84-row equivalence remains **81/84 FAILED**.

## v5.83 REAL BCC 7,300-day Historical export succeeded; v5.84 frozen lead5 inference underway

The original [BCC v5.83 REAL 1960–1979 Historical-native daily TAS source](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555089655) now **SUCCEEDED** and independently passed original v5.1 source/catalog native-calendar and full contiguous-day provenance gates. Artifact **15946334877** contains exactly **3,650 + 3,650 actual noleap Kelvin daily TAS days** at the fixed 23×23 BCC native grid. The first attempt failed because its midnight-only CF timestamp comparison rejected daily native dates; commit `bb3507e2` instead checks exact decoded native dates **without weakening 3,650-day continuity**, and the new real export succeeded. These are **real model-simulated Historical fields**, not observed station temperatures.

A [new v5.84 original frozen FNO4× true lead-five Historical inference run](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555274435) has been started to produce full real 87 target days/year, 10 summers in each disjoint 1960–1969 and 1970–1979 decade, with original Historical-only frozen checkpoint SHA gates and original historical P95. It has **not been declared successful until CI and archive source verification**. v5.85 then predefines a **one-scalar add-K bias per original FNO seed**, fitted solely on the 1960s source forecast error and applied with no adaptation in 1970s Historical evaluation of RMSE/Recall/FPR/CSI/event-run omissions. [Dedicated synthetic-only v5.85 tests](.github/workflows/e1-cmip6-v585-bcc-independent-historical-bias-tests.yml) do **not constitute real calibration**. Both new decades precede the original frozen 1980–2014 training/selection chronology; no prospective climate or future SSP skill is claimed. [v5.84 exact experiment plan](docs/E1_V584_BCC_REAL_HISTORICAL_FROZEN_FNO_BASELINE_2026-12-05.md). Legacy strict 84-record equivalence **81/84 FAILED**.

## v5.83–v5.85 REAL independent BCC Historical source, original frozen prediction and heldout correction verified

A real full native Historical BCC source, not a synthetic test, has been **downloaded and independently verified**: [v5.83 CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555089655) acquired **3,650 + 3,650 daily TAS days** for 1960–1969 and 1970–1979 on the 23×23 BCC grid. The original-source checkpoint-replayed [v5.84 frozen FNO4× five-day forecast CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555274435) **SUCCEEDED**, producing original 87 June6–Aug31 true-five-day native TAS forecasts per year and each seed for both separate decades. **No SSP data were read** in v5.83/v5.84.

In [v5.85 first actual separated Historical calibration/holdout CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47555746233), one global additive bias was **fitted separately per original FNO4× seed using only 1960s forecast/truth residuals**, frozen and evaluated **once on independent 1970s Historical truth**. All original source and full heldout scoring validations **SUCCEEDED**. On the 1970s native BCC test, the seed-averaged **temperature RMSE** was **4.319 K** for 5-day Persistence, **4.162 K** for original frozen FNO4× and **4.116 K** after 1960s-fitted bias correction. Yet **three-day-qualified event Recall** was **21.77% / 20.62% / 19.45%**, and completely omitted true event-run rates **62.86% / 73.41% / 73.68%**. This is new genuine out-of-fit **Historical-source** evidence of RMSE–extreme-event misranking; FPR and CSI change in opposite directions (see [complete source-verified v5.85 metrics and seed heterogeneity](docs/E1_V585_BCC_REAL_HISTORICAL_INDEPENDENT_SCALAR_BIAS_HOLDOUT_RESULTS_2026-12-05.md) and manuscript Table 12). **Do not call it cross-GCM replication, causal mediation or prospective future SSP evaluation**: BCC is one model member, and both new Historical decades PRECEDE the 1980–2014 original frozen training/selection years. Previously explored 2040/2050 SSP outputs are not newly untouched tests. The old cross-version strict equivalence audit remains **81/84 FAILED**.

## Full manuscript draft — 2 December 2026

The [**complete English working paper**](manuscript/CLIMATE_SHIFT_FNO_FULL_MANUSCRIPT_WORKING_DRAFT_2026-12-02.md) now combines an abstract, literature-backed Introduction, source-locked Methods, two result tables, multi-GCM event-detection Results, Discussion, figure captions, Data and Code Availability, author/declaration placeholders, and a working bibliography. It distinguishes **CI-reproduced direct-native exploratory results** from the older source-reconstructed audit, whose strict cross-version equivalence remains **81/84, FAILED**. **Working draft only; not submitted or independently Historical-calibrated.**

## Manuscript development

A consolidated, evidence-linked **[Results + Discussion + Supplementary Methods working draft](docs/E1_V568_CONSOLIDATED_RESULTS_DISCUSSION_SUPPLEMENTARY_METHODS_DRAFT.md)** is now available. It covers persistent extreme-event Recall/FPR trade-offs across three CMIP6 source members, the prespecified 372-row temperature-perturbation experiment, weighting–operating-point interactions, scientific reproducibility and the unresolved three AWI source-equivalence differences. **Draft only: not submitted, not independently Historical-calibrated, exact source equivalence 81/84 (failed).**

## Figures and results

The figure-generation pipeline produced **two PNG + SVG publication-style figures** from the same immutable, CI-reproduced 372-row dataset:

| Figure | What it illustrates | Source |
|---|---|---|
| **Recall–FPR operating curves** | Three GCMs, FNO 1× and 4×, five forecast offsets | [Figure generation job and files](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46960248752) |
| **Extreme-tail weighting: detection benefit vs false-alarm cost** | Within-GCM difference between 4× and 1× across the offset grid | [Figure artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46960248752/artifacts/15649257723) |

**Explore the primary evidence:**

- [372-row frozen-model exploratory analysis — successful GitHub Actions run](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850) · [Original result artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850/artifacts/15555207262)
- [Source-locked chart-generation code](scripts/render_cmip6_v568_direct_native_figures.py) · [Automated figure workflow](.github/workflows/e1-cmip6-v568-direct-native-figures.yml)
- [Full results, statistics, source provenance and manuscript-ready captions](docs/E1_V568_CI_REPRODUCED_DIRECT_NATIVE_FIXED_GRID_RESULTS_2026-12-02.md)
- [Original three-GCM weighted confusion audit — verified v5.65](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588)
- [Strict direct-native/source equivalence — intentionally failed (81/84)](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46749310322)

## Research workflow

1. **Freeze the models and provenance.** Historical-only training and checkpoint selection precede any future SSP testing. Reuse the archived frozen checkpoints instead of fitting models on future conditions.
2. **Evaluate distribution shift.** Read native 91-day summer windows for three GCMs, 2040/2050, and SSP245/SSP585. Compare source-frozen FNO runs against persistence.
3. **Measure event fidelity, not RMSE alone.** Apply historical monthly-local TAS P95 and ≥3-day qualification, then evaluate area-weighted TP, FP, FN, TN and event continuity.
4. **Probe decision sensitivity without future-label optimization.** Sweep a fixed ±1 K forecast perturbation grid and report Recall–FPR trade-offs. Do not call this independently calibrated.
5. **Audit reproducibility and limitations.** Verify source archive/checkpoint hashes, validate repeated conditions and seed identities, and publish differences instead of weakening tolerances to force a passing result.

## Reproduce the latest published-in-repository figures

The **simplest reproducible route** is the [GitHub Actions figure workflow](.github/workflows/e1-cmip6-v568-direct-native-figures.yml), which restores the archived successful sensitivity experiment and renders PNG/SVG files. A standalone command for a local checkout with those two CSV files is:

```bash
python -m pip install 'numpy>=1.24,<3' 'matplotlib>=3.7,<4'
python -m scripts.render_cmip6_v568_direct_native_figures \
  --raw-csv path/to/v568_372_direct_native_exploratory_NOT_84ROW_EQUIVALENT.csv \
  --means-csv path/to/v568_three_GCM_direct_native_descriptive_means.csv \
  --output-dir outputs/v568_figures
```

The analysis pipeline is [`scripts/run_cmip6_v568_direct_native_exploratory.py`](scripts/run_cmip6_v568_direct_native_exploratory.py). Its [GitHub workflow](.github/workflows/e1-cmip6-v568-direct-native-exploratory.yml) pins the original source run IDs and produces an explicitly **exploratory, not 84/84 equivalent** artifact. For complete experiment reproduction, use the original archived model artifacts and workflow inputs; the README does not imply raw CMIP6 data are bundled in the repo.

## Current scope and next steps

**Completed:** three-GCM frozen-source exports; earlier original-source confusion/FPR audits; independent CI execution of 372 direct-native fixed-offset rows; automated publication-style figure generation; precise numeric forensics of the three AWI threshold-edge differences.

**In progress / not claimed:** exact v5.65↔v5.68 84/84 source equivalence (**81/84**); independent, leakage-free Historical threshold calibration; expanded independent GCM replication; externally observed-weather validation; manuscript submission or publication.

The **12 year×SSP combinations and 84 frozen source rows are repeated/correlated observations, not 12 or 84 independent GCMs**. Results concern simulated native daily-mean TAS, not measured human heat exposure, `tasmax`, deployed alerts, or a verified causal effect of the FNO architecture itself.

---

**For detailed methodology, older experiments, scientific checks, and the full project chronology:** [Research history archive](docs/RESEARCH_HISTORY_THROUGH_V568.md).

**Project focus:** climate-data science · out-of-distribution ML evaluation · scientific computing · reproducible model validation · extreme-event risk analytics.
