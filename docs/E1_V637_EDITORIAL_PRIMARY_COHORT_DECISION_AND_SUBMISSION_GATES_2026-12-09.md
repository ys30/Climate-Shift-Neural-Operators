# E1 v6.37 — Editorial decision: Historical-first paper vs mixed exploratory SSP paper (2026-12-09)

## CI status and immediate fix

Original v6.36 cross-cohort manuscript gate [#48373530696](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48373530696) **failed** because its exact-text assertion demanded “must not combine raw denominators” while Methods §2.8 stated “do not combine raw denominators.” The text was corrected to an explicit imperative without weakening its scientific meaning. Replacement v6.36 [#48375159048](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48375159048) **passed**; previous v6.35 and v6.34 also passed. This was a consistency-test wording issue, not a revised science result.

## Editorial alternatives

| Criterion | A: Keep original mixed SSP-primary long draft | B: Historical-primary independent focused manuscript |
|---|---|---|
| Core source | AWI, BCC, CAMS 2040/2050 SSP; unblind retrospective exploratory | CESM2, CNRM-CM6-1 1970s Historical, model-original v6.26/27 and summary-exact-replay v6.33/34 |
| Original source equivalence | 81/84 strict cross-version failure persists | Historical archive JSON original statistical replay complete; cannot certify old SSP source discrepancy |
| Model forecast definition | Native-grid one-step forecasts stitched into event series | 8×8 coarse five-day recursive forecast launches |
| Calibration history | Prespecified offset sensitivity on exposed future cases, not prospective | Fixed offset chosen on 1960s, 1970s reserved from offset selection but QC previously inspected |
| Time direction | Historically trained to simulated future scenarios, yet target cohort was already inspected in later sensitivity work | Assessment decade precedes 1980–2004 training; not forward-time validation |
| Strength | Broader scenario relevance and three legacy climate sources | More auditable, coherent negative benchmark and same-horizon Persistence comparison |
| Primary limitation | 81/84 source mismatch and target exposure make confirmatory framing unsafe | Source count = 2, chronology reversed, computationally limited FNO, small no-independent future period |
| Current submission readiness | Not ready | Not ready; narrower defensible framing |

**Provisional recommendation: B as an editorial candidate, not automatically a publishable scientific study.** It isolates the strongest source-verified result and substantially improves denominator/horizon clarity, but a formal submission should not proceed without reviewer-style scrutiny of the backward-in-time evaluation design and a true prospective or forward-chronological source assessment. If the ultimate intended target is actual future climate-shift generalization, a sufficiently authenticated never-opened 2060s SSP source evaluation or additional time-ordered experiments remain necessary. Do not rebrand the 1970s archive as an independent future holdout.

## Work product

New separate draft: [Historical-first v6.37 manuscript candidate](../manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md). The original [full SSP-oriented exploratory manuscript](../manuscript/CLIMATE_SHIFT_FNO_FULL_MANUSCRIPT_WORKING_DRAFT_2026-12-02.md) remains intact with its corrected evidence scope and v6.36 consistency checks.

The focused draft includes an independently named title and abstract, 1980–2004 training-only coarse-grid P95 definition, the 1960s FPR-budget offset policy, the 1970s two-GCM archived event-rate and bootstrap tables, year-level independence cautions, source-authentication record and clear limits. It does not combine native-grid AWI/BCC/CAMS outcomes or claim that 1970s checks establish 2060s climate shift.

The [v6.37 editorial candidate CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v637-historical-primary-manuscript.yml) enforces the manuscript scope, chronology, original numbers, provenance cautions and preservation of both drafts.

## Required before calling this submission-ready

1. **Priority 0:** Independent scientific review of backward-in-time 1970s assessment after 1980–2004 training. Decide whether to obtain a clean time-ordered new source split/actual novel SSP experiment, or explicitly narrow to earlier-Historical distribution transfer without prospective implication.
2. **Priority 0:** Source preservation: move original artifacts, checkpoints, SHA manifests and 20 year-level confusion matrices to durable release DOI; GitHub Actions artifacts expire.
3. **Priority 1:** Inspect potential imbalance and precision instability from rare event prevalence; clarify whether FPR-constrained 1960s policy might predictably suppress Recall; report alternatives in a *labelled exploration* with no evaluation leakage.
4. **Priority 1:** Assess recurrent lead-dependent temperature skill and event-day Recall versus omitted complete event episodes, avoiding a false causal “smoothing” story.
5. **Priority 1:** Finalize bibliographic verification, manuscript structure/figures, data availability, author declarations and journal selection.
6. **Priority 2:** Restore broader SSP generalization as a separately preregistered study only after independent access-history and future target source approval.

**Progress:** source-audited negative Historical benchmark ✓; focused manuscript first draft ✓; current-science prospective climate generalization ✗; submission-ready ✗.
