# v6.52 — Deposit preparation, journal declarations, and reviewer response (10 December 2026)

**Editorial status: HOLD / Major Revision.** This is a submission-readiness document, not evidence that a journal submission or Zenodo DOI occurred.

## 1. Permanent-archive submission preparation

A source-integrity checked **temporary** staging archive was built at [CI #48409073142](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48409073142). Its contents are code, 1970s source-verified confusion and alert statistics, original v6.13 primary-model checkpoint bytes, v6.39 multi-seed checkpoints, v6.47/v6.48 supplementary outputs and figures, original SHA256 inventory, Git revision and a runner snapshot. The original CMIP6 TAS source arrays are **not** in the archive.

The machine-readable `deposit/v652_zenodo_metadata_DRAFT_NOT_FOR_AUTOMATIC_PUBLICATION.json` is **not** a production Zenodo deposit payload. It contains no claimed DOI, has **no invented author/ORCID**, and intentionally leaves license, access-right and publication authorization unresolved.

Before actual DOI publication: verify the original CMIP6 upstream dataset access, attribution and redistribution rights; obtain authors' intended display names, ordering and affiliations; decide a suitable license for **derived data and code** without assuming that upstream climate-array licenses are interchangeable; review potential private/unlicensed information in every ZIP member; capture checksum-verified source archive bytes; select the correct Zenodo deposit record type and format; obtain approval before depositing or publishing. Prefer a distinct DOI for the research dataset and a separate software release DOI where citation policy requires it, with accurate `related_identifiers`. **No GitHub release or API publication has been performed in this v6.52 step.**

Zenodo's official documentation explains GitHub-release integration and `.zenodo.json`/CITATION.cff metadata. The template is stored **under deposit/** rather than as a root-level `.zenodo.json`, so it cannot inadvertently be interpreted as approved publication metadata.

## 2. Journal declaration drafts — require author approval

**Data availability (draft):** This study analyzes independently accessible CMIP6 Historical simulated near-surface temperature from two original GCM/ensemble/grid sources, with trained and evaluated time periods stated explicitly in Methods. Full native source TAS arrays are not redistributed. Derived original 1970–1979 retrospective event-confusion tables, checkpoint fingerprints and supplementary 2005–2014 diagnostics have a SHA256-verified working archive at the repository's CI logs. A permanent DOI has **not yet been issued**. This statement must be updated with the real DOI and climate-data-access identifiers when deposited.

**Code availability (draft):** The source code, frozen threshold policy, original audit scripts and test suite are at [ys30/Climate-Shift-Neural-Operators](https://github.com/ys30/Climate-Shift-Neural-Operators). A temporary SHA256-verified ZIP incorporates original primary checkpoints, source result tables, supplementary figures and commit. A clean Linux Python 3.11 test run confirmed source-compatibility and checkpoint hashes, but the archive does not yet have a wheel-hash-locked environment or a complete independent TAS-based primary model inference replay.

**Author contributions, funding, acknowledgements, competing interests, and AI assistance declarations:** **NOT COMPLETED**. No authors, funders, absence-of-conflicts statements, journal or license may be inferred from GitHub username or chat context. These require the submitter's factual review and the target journal's policy.

## 3. Reviewer response — FPR matching and negative benchmark scope

**Reviewer concern.** An FNO whose 1960s temperature correction is chosen under the one-sided `FNO FPR <= Persistence FPR` constraint cannot be characterized as an equal-FPR comparison. Lower FNO event Recall in the original 1970s assessment may be related to its lower alert propensity; a decision-theoretic or exactly matched-FPR model ranking is not supported.

**Response.** We agree. The source replay of the original 1960–1969 five fixed offsets [v6.51 CI #48599721554](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48599721554) exactly reproduced both 0-K selections: CESM2 2.0647% FNO versus 2.2342% Persistence calibration FPR, and CNRM-CM6-1 1.3749% versus 2.1109%. Three of the five offsets satisfied each GCM's FPR ceiling; **none had an exactly equal FPR**. We now consistently call the result **FPR-ceiling-constrained**, not **FPR-matched**, explain the operating-point dependency in Methods/Discussion, and report original 1970s predicted positives and false-positive counts [v6.50 CI #48408505747](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48408505747). No 1970s target data were used to retune the original 1960s policy. This resolves **wording and provenance**, but **not** the request for a genuinely matched-FPR comparison or external decision-cost analysis. Those remain open; we do not claim superior utility or universal superiority of Persistence.

**Chronology concern.** We agree that assessment 1970–1979 is earlier than training 1980–2004. The manuscript now calls it a retrospective earlier-Historical transfer benchmark rather than forward-time forecasting. The 2005–2014 multi-seed sensitivity experiments are explicitly previously inspected and separated as supplementary material. The study cannot support future SSP transfer.

**Adjacent SFNO extremes literature.** The literature now identifies [Baiman et al. (2025), arXiv:2509.10639](https://arxiv.org/abs/2509.10639), examining SFNO learning of extreme-weather events across saved training checkpoints; it is adjacent, not a replication of our 3-day source-CMIP6 event and one-sided FPR-policy design. [WeatherBench 2](https://doi.org/10.1029/2023MS004019) is also acknowledged. A complete 2026 novelty/related-work review remains outstanding.

## 4. External reference verification log (limited scope)

| Reference | Checked original source | Status |
|---|---|---|
| Li et al. 2021, *Fourier Neural Operator for Parametric Partial Differential Equations* | ICLR/OpenReview/ML Anthology | Confirmed |
| Eyring et al. 2016, CMIP6 experimental organization, DOI 10.5194/gmd-9-1937-2016 | Copernicus GMD | Confirmed |
| Rasp et al. 2020, WeatherBench, DOI 10.1029/2020MS002203 | AGU/Wiley JAMES | Confirmed |
| Rasp et al. 2024, WeatherBench 2, DOI 10.1029/2023MS004019 | AGU/Wiley JAMES | Confirmed |
| Baiman, Barnes and Mahesh 2025, arXiv:2509.10639 | arXiv | Confirmed as *preprint* only; journal status not assumed |

Five verified foundational/nearby citations are **not a comprehensive literature review**, and direct novelty priority is not established.

## 5. Status gates

| Item | v6.52 result |
|---|---|
| Original primary fixed model, class-prevalence, predicted-positive and FPR source audit | PASS |
| Safe deposit metadata draft with no invented author/license/DOI | COMPLETE |
| Journal Data/Code Availability and reviewer-response text | DRAFT, AUTHOR REVIEW REQUIRED |
| Third-party DOI and publicly persistent archive | **NOT DONE** |
| Full wheel-hash-locked Linux reproduction | **NOT DONE** |
| Exact FPR-matched or independent decision-cost comparison | **NOT DONE** |
| Future SSP target validation | **NOT DONE** |
| Complete scholarly review and journal-specific declarations | **NOT DONE** |
| Formal journal submission | **NOT DONE** |

**Decision:** do not convert the staging artifact into a published research record without author-approved metadata and rights checks. Prioritize these factual publication gates rather than extending the already inspected evaluation data.
