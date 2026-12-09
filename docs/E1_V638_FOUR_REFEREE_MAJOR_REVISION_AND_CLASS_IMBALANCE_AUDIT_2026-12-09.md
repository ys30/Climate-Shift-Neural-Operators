# E1 v6.38 — Four simulated referee reports and corrective experiments (2026-12-09)

**Scope:** independent critical review of the focused [Historical-first candidate](../manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md) and its verified original v6.26/v6.27/33/34 historical statistical archives. These are **simulated reviewer comments**, not authentic external peer review. Verdict: **MAJOR REVISION**, with one potentially fundamental design limitation.

## Referee 1 — Climate study design and generalization

**Major objection:** Historical 1970–1979 assessment occurs *before* 1980–2004 FNO training. This is a backward-chronological historical distribution-transfer benchmark. The decade was also inspected for source QC, so calling it a blind holdout or prospective climate validation is false. Two GCMs are insufficient for population-wide climate generalization.

**Required:** Reframe title, abstract and conclusions around earlier-Historical transfer and event-fidelity negative controls; do not claim climate warming response, future SSP skill or forward-chronological robustness. For a stronger future shift study, prospectively freeze an unseen 2060s SSP source/model/member protocol before accessing future TAS outcomes; alternatively run a new genuine forward-time Historical assessment from preexisting training years, if eligible data/checkpoints can be independently authenticated. New training would need separately designated models rather than retroactively relabeling v6.13 checkpoints.

**Current correction:** Focused title already says *Early-Historical*; Methods now explicitly notes the reversed chronology and absence of future validation. Status: **partly addressed, fundamental evidence gap open**.

## Referee 2 — Machine learning controls and benchmark fairness

**Major objection:** The model is a small two-epoch FNO (single fixed seed), and its event offset was chosen under **FNO FPR ≤ Persistence FPR** on 1960s calibration data. This is an explicit low-false-alarm operating policy, not a neutral optimization of FNO Recall. The 1970s Recall comparison is valid for that preselected policy, but it cannot imply universal model inferiority, architectural incapacity or a causal smoothing mechanism. Further, an earlier draft's motivation could be read as asserting an unverified FNO RMSE advantage on this cohort.

**Required:** Describe policy selection as a conditional operating-point comparison; independently report 0 K uncalibrated choice (which here coincides with calibrated) and avoid selecting alternative offsets after seeing 1970s labels. A predeclared alternate cost-based policy needs separate validation. Clarify checkpoint training sufficiency, seed variability and whether the original 1970s per-lead RMSE comparison supports any statement about continuous-error skill.

**Current correction:** Manuscript Abstract no longer presupposes lower RMSE, and Discussion explicitly notes FPR policy dependence, one seed and two epochs. Status: **partly addressed; additional seeded/architectural controls needed for general model conclusions**.

## Referee 3 — Statistics, event rarity and effective sample size

**Major objection:** The contingency table counts 87 overlapping launches × 5 forecast days × 24×36 (CESM2) or 16×32 (CNRM) cells per source-year. These units are highly dependent spatially and temporally. Ten annual blocks per GCM cannot justify treating launch counts or GCM-year repeats as independent models; serial correlation across years and several simultaneous metrics complicate interval interpretation. Precision depends strongly on event prevalence and predicted-positive fraction, not only on the model's intrinsic detection ability. A 95% lower bound barely above zero on CNRM Precision is not evidence of cross-source advantage.

**Required:** Export source-verified **truth-positive prevalence, number of event-positive units, predicted-positive precision denominators and per-year Recall/FPR/Precision**. Keep year-paired bootstrap **descriptive**, not a hypothesis test over an GCM population. Consider block-length sensitivity and independent source-model replication if sufficient underlying data can be obtained. Do not conflate event-day Recall with the proportion of entire distinct heatwave episodes completely missed.

**Implemented in v6.38, pending CI:** `scripts/audit_cmip6_v638_historical_prevalence.py`, tests, dedicated workflow [here](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v638-historical-event-prevalence.yml). It refuses unverified v6.26/v6.27 archived JSON bytes and does not read future TAS. Status: **audit code submitted; source-data result not yet confirmed**.

## Referee 4 — Reproducibility and submission structure

**Major objection:** The original AWI/BCC/CAMS exploratory SSP source equivalence is still 81/84 and cannot be quietly ignored. Meanwhile, raw model checkpoints and Actions artifacts may expire. Source hash correctness for archived counts is **not** full forecast-array or training rerun reproducibility. The focused draft lacks final literature, archival DOI, verified training manifest and author declarations.

**Required:** Keep the two experimental cohorts in separate articles/supplements. Archive checkpoints, original source-manifest snapshots, exact year-level confusion and associated code permanently; explicitly preserve 81/84 SSP failure status in the earlier manuscript. Tighten bibliography, true hardware/training reproducibility and figure provenance before submission.

**Current:** Separate focused draft exists, v6.33 and v6.34 archive statistical audit CI succeeded, but no permanent archival DOI or new SSP verification. Status: **partly addressed**.

## Verified CI outcome (post-review update)

The original-source historical prevalence audit [run #48376259566](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48376259566) **COMPLETED SUCCESSFULLY**. Output artifact ID **16321041729**, `e1-v638-original-Historical-event-prevalence-retrospective-NO-SSP`, includes the JSON summary and 20 year-level prevalence and metric rows. An earlier independent v6.38 run [#48376241595](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48376241595) also passed. Revised v6.37 manuscript guard [#48376296127](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48376296127) passed after text correction.

CI confirms source SHA linkage and reproduction of all old v6.27 bootstrap statistics, then checks nonzero event-positive denominators and lower FNO Recall in all original Historical years. These are **source-verified original archived confusion diagnostics**; this report does not state new numeric prevalence estimates until the output artifact's per-year values have been independently inspected. No 2060s SSP TAS values were opened.

## Editorial synthesis and stop/go gate

**Decision: MAJOR REVISION / NOT READY TO SUBMIT.** The most defensible present contribution is a **negative Historical event-detection baseline benchmark under one preselected FPR policy**, not proof that neural operators cannot generalize under future climate change.

Immediate next milestones:
1. Verify v6.38 original-year prevalence CI and use its archive to write a descriptive class-imbalance paragraph and denominator table without inventing numbers.
2. Perform genuine model seed/architecture sensitivity (or explicitly reduce claims further if budget not available). Avoid retroactively tuning on the 1970s labels.
3. Audit full-event omission and 1–5-day lead-specific RMSE only with original authenticated forecasts or explicitly labeled alternative analysis.
4. Source-independent prospective SSP test remains blocked pending verified future target access history and original source hashes.
5. Decide journal only after the research claim and novelty are narrowed or additional validation is established.

**Provenance:** Original [v6.26](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699), [v6.27](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766), [v6.33](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368279528), [v6.34](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48369505105), [v6.37](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48375325752).
