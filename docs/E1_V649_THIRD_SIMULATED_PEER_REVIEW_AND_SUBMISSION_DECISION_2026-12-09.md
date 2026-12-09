# E1 v6.49 — Third simulated peer-review round and submission decision (9 December 2026)

**Review type: adversarial simulated editorial and methods review, NOT independent external peer review.** The paper is a *retrospective negative event-detection benchmark* using original 1970–1979 CMIP6 Historical source simulations. The detailed 2005–2014 sensitivity branch is now a distinct Supplement; its newly trained checkpoints, target years and uncertainties are never pooled with 1970s primary evidence. These reviewers evaluate the actual v6.49 draft, source-provenance documentation and predeclared failure gates rather than invent new experiment results.

## Editorial outcome: **MAJOR REVISION — HOLD FORMAL SUBMISSION**

A more focused and reproducible working manuscript has emerged, and v6.39–v6.48 address the narrow seed/budget and forecast-error concerns. Yet forward-chronological validity, class-imbalance calibration fairness, unique-event versus overlapping-launch interpretations, permanent source archiving and a defensible scholarly review remain material publication weaknesses. No referee below endorses a claim of future warming/SSP generalization.

### Reviewer 1 — Climate-model experimental design and chronology

**Strengths.** Exact CESM2/CNRM member/grid identities; 1980–2004 training-only monthly P95; calibration years 1960–1969 and separately assessed 1970–1979; no SSP claims; no mixing of historical and three-GCM exploratory SSP cohorts.

**Major concern 1.1 (unresolved):** The target **1970–1979 predates** training **1980–2004** and was exposed to source QC. It is a legitimate retrospective stress transfer, **not** a forward-time generalization, blind holdout, or future climate shift. A retrospective robustness result can be publishable with a carefully delimited claim, but reviewers will demand rigorous train/test rationale. A forward-chronological untouched cohort would make a much stronger paper and cannot simply be manufactured from 2005–2014 because those years were already inspected.

**Major concern 1.2 (unresolved):** Only two related synthetic GCM trajectories, both summertime pooled TAS, no observation, no broad multimodel climate ensemble. Interpret heat events as local coarse-grid simulated TAS persistence, not human health or high-resolution meteorological heatwaves.

**Action:** Keep retrospective title/abstract/Discussion. Make a chronology diagram in true calendar order; add a separate frozen prospective protocol **only after** acquiring uninspected source targets. Require clear original CMIP6 dataset license/access and model member/experiment checksums in a permanent archive.

### Reviewer 2 — Statistical methods, metrics, and class imbalance

**Strengths.** Real original 20 summer-level pairs and source-hash bootstrap replay; matching launch/target information; explicit Recall/FPR/Precision; 10k year resampling; later whole-year circular 2/3-year sensitivity.

**Major concern 2.1 (unresolved):** Overlapping five-day launches repeat targets, and adjacent spatial cells are coupled. Scoring **375,840 CESM2** or **222,720 CNRM** day/cell/launch units per summer is not observing that many independent event episodes. Original assessment contains 10 years per GCM, which remains too little for population-level inference. Avoid describing 20 GCM-years as 20 independent climate-model trials.

**Major concern 2.2 (partially addressed):** A 1960s calibration rule requires **FNO FPR <= Persistence FPR** and selected **0 K**. This imposes a conservative FNO operating point; the reported lower Recall and lower FPR cannot be framed as unconditional superiority of Persistence. Show a fair alarm-budget-matched full operating curve or user-cost constrained comparison in independently selected data, without tuning on 1970s or 2005–2014 targets. v6.47 temperature bias cannot substitute for this.

**Major concern 2.3 (partially addressed):** v6.38 computed event-positive denominators and prevalence, but the main draft still omits the **verified prevalence and predicted-positive counts**. These belong in Table 1 with exact source audit, not just in expiring CI artifact. Conditioning on truth-qualified events makes bias descriptions vulnerable to selection/collider concerns.

**Action:** Add authenticated 1970s prevalence, predicted positive prevalence, annual effective grouping and significance limitations. Confirm the FPR-constrained calibration rationale is fully justified and not post hoc.

### Reviewer 3 — AI model / architecture / evaluation interpretability

**Strengths.** New independent *model checkpoint fits* for 3 seeds and two epoch budgets; archived SHA, 12/12 lower Recall (2005–2014 only), 36/36 block-CI signs, 60/60 lead signs. Clear distinction between **aggregate RMSE advantage on 2005–2014** and absent proof of the same advantage in 1970s primary.

**Major concern 3.1 (partially addressed):** The original paper uses a tiny **width-8, depth-2, 2-epoch FNO**. Even three fixed seeds at 2/6 epochs do not establish fully trained convergence, comparable compute budget, or modern neural operator competitiveness. Main title must remain 'frozen FNOs' not all FNOs.

**Major concern 3.2 (partially addressed):** v6.46 found **~91–94%** of 2005–2014 event FNs are same-day forecast nonexceedances; v6.47 found negative *truth-event-conditioned* temperature bias, increasing with lead. These are useful mechanistic *descriptors*, **not** direct proof of spectral smoothing, globally cold forecast bias, or cause of specific heat-event misses. The model's conditional bias is partially defined by threshold-event selection; a more causal conclusion requires matched control days and frozen interventions.

**Action:** One appropriately labelled supplement and **only 1 concise paragraph** in main text. Figure 2/3 are supplementary unless journal convention permits; do not label the 2005–2014 supplementary diagrams as main evidence for the original 1970s claim.

### Reviewer 4 — Reproducibility, literature, editorial readiness

**Strengths.** v6.26/v6.27 original outputs and v6.33/v6.34 statistical replay; source-checked training and v6.39–v6.48 follow-ups; source scripts and CI checks; v6.49 main/Supplement now separate.

**Major concern 4.1 (unresolved):** GitHub Actions binary artifacts **expire**. Journal readers cannot reproduce results from links that disappear. Create an immutable archived release/Zenodo DOI with original model weights, original source manifests, executable dependency lock, figures, machine-readable 1970s source results, full 2005–2014 supplement, and original provenance audit.

**Major concern 4.2 (unresolved):** The manuscript's core bibliography is still *incomplete*: three explicitly verified foundational references **Li et al. ICLR 2021**, **Eyring et al. GMD 2016**, and **Rasp et al. JAMES 2020** are present. A complete related-work search has not been finished, so no priority/novelty claim of absence of near-duplicate study is verified.

**Major concern 4.3 (unresolved):** Authorship/affiliations, funding, competing interests, original source data access, AI use disclosure, exact journal formatting and non-template statement are missing. Absence of this material prohibits labelling the package submission-ready.

**Action:** Prepare transparent data availability and code availability with a DOI after archive, check reference metadata and inline citation mapping, and obtain a genuine external domain review before journal upload.

## Issue / evidence / status matrix

| Gate | Current evidence | v6.49 decision |
|---|---|---|
| Original 1970s paired-year Recall CI and FPR data | v6.26/v6.27 original; v6.33 source replay | **PASS retrospective archived-stats provenance only** |
| Original 1970s model inference independently replayed from raw TAS | Later CI replays source JSON but does not retrain/reinfer original primary | **OPEN** |
| Year 1970s truly untouched, forward-chronological validation | 1970s precedes training; QC inspected | **FAIL for prospective claims** |
| FPR-matched operating curves / calibrated event warning utility | Only FPR-constrained 0-K policy | **OPEN** |
| Event prevalence / true and predicted positive denominator in main Table 1 | v6.38 archival audit, not in compact main | **OPEN** |
| 2005–2014 3 seed × 2 epoch × 2 GCM robustness | v6.39–v6.42 passes | **PASS descriptive, separate cohort only** |
| Conditional event RMSE/bias/FN mechanism analysis | v6.43–v6.48 passes | **PASS diagnostic, no causality** |
| Legacy AWI/BCC/CAMS SSP cross-version equality | Only 81/84 | **FAILED; excluded from present work** |
| Bibliography completeness | 3 publisher/conference-verified references | **OPEN** |
| Long-lived artifact archive + DOI + exact dependency snapshot | Ephemeral GitHub Actions artifacts | **OPEN** |
| Journal-specific final declarations | Not specified | **OPEN** |

## Post-review corrective action: original 1970s event prevalence closed, remaining alert counts open

After the simulated third review, [original source CI #48398187772](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48398187772) successfully authenticated the v6.38 original 1970s event-class prevalence archive (SHA256 `3c19e0dba09c223ba29831f516250fc71af63c37cc68b80b41e0ea04dd87c9f5`). The revised main draft **Section 3.1** now reports the genuine original source scoring denominators:

- CESM2: **36,994 event-positive / 3,758,400 scored units = 0.98430183%**; FNO 9,847 TP, Persistence 14,111 TP, **4,264 additional FNO missed event-day units**.
- CNRM-CM6-1: **25,091 / 2,227,200 = 1.12657148%**; FNO 7,307 TP, Persistence 10,746 TP, **3,439 additional FNO misses**.

This **closes the missing original event prevalence and positive denominator editorial item**. The full original predicted-positive alert counts, overlapping episode clustering, permanent data DOI, and the operating-point matching concern remain **OPEN**; no source-uncertified guessed numbers were inserted. The status remains **MAJOR REVISION — HOLD FORMAL SUBMISSION**.

## Editorial recommendation

This negative-result paper has a genuine methodological message: **low continuous-temperature RMSE does not guarantee multi-day event Recall at a fixed alarm policy** (supported in the *separate inspected Historical supplementary cohort*). But all comparisons are retrospective and metric/policy dependent. To avoid endless experimentation on inspected target data, freeze the v6.49 main and Supplement after exact-number/claim checks, then prioritize **(1) original 1970s prevalence audit in manuscript, (2) bibliography and matched-operating-point related work, (3) permanent archive, (4) journal metadata, and (5) independent human reviewer sign-off.** Do not upload as a formal submission before resolving these blockers.
