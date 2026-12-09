# E1 v6.50 — Original 1970s alert denominators, citation proximity and source-hashed archive staging (2026-12-09)

## Verified original primary scoring data — gap closed

The actual 1970s v6.26/v6.27 source-archive confusion records were replayed by [GitHub CI #48408505747](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48408505747) using `scripts/audit_cmip6_v650_original_1970s_alert_counts.py`. That validation re-executed the original v6.33 byte-authenticated 10,000 year-block bootstrap replay and then reconstructed every TP/FP/FN/TN and original total, *not* inferred from rounded displayed rates.

| GCM | Original 1970s truth positive | Total scored | FNO TP | FNO FP | FNO predicted positive | Persistence TP | Persistence FP | Persistence predicted positive |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| CESM2 | 36,994 | 3,758,400 | 9,847 | 92,310 | 102,157 | 14,111 | 107,857 | 121,968 |
| CNRM-CM6-1 | 25,091 | 2,227,200 | 7,307 | 34,598 | 41,905 | 10,746 | 54,458 | 65,204 |

Predicted-positive fraction: CESM2 FNO **2.718098%**, Persistence **3.245211%**; CNRM FNO **1.881510%**, Persistence **2.927622%**. Original *truth* event-positive fractions: CESM2 **0.98430183%** and CNRM **1.12657148%**. The model source is retrospective and uses overlapping forecast origin/day/coarse-cell units, not independent warnings or physical episodes. These authentic alerts and false positives now appear in the [compact primary candidate Section 3.1](../manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V649_SUBMISSION_CANDIDATE_2026-12-09.md).

### Evidence flow

- [v6.26 archived original fixed 1970s result](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699)
- [v6.27 10,000 paired-year bootstrap](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766)
- [v6.38 original event prevalence](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48376259566)
- [v6.50 original predicted positives and full TP/FP/FN/TN](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48408505747)

## Source-verified publication background and novelty boundary

In addition to FNO (Li et al., ICLR 2021), CMIP6 experimental design (Eyring et al., GMD 2016) and WeatherBench (Rasp et al., JAMES 2020), the compact manuscript now discusses two closely relevant studies verified via first-party paper records:

- **Rasp et al. (2024), *WeatherBench 2: A Benchmark for the Next Generation of Data-Driven Global Weather Models*, JAMES 16, e2023MS004019**. Publisher https://doi.org/10.1029/2023MS004019. It establishes standardized data-driven model/system comparisons, but not the original two-source, backwards-Historical, 3-day local-P95 event design.
- **Baiman, Barnes and Mahesh (2025), *How does an AI Weather Model Learn to Forecast Extreme Weather?*, arXiv:2509.10639**. Original https://arxiv.org/abs/2509.10639. This is **particularly near**: its SFNO checkpoint analysis includes heatwaves and changes in extreme-event learning. Therefore our manuscript cannot claim that the general AI extreme-event failure/training phenomenon is new. The narrower contribution is the *specific frozen FNO versus Persistence, FPR-constrained, multi-day local-P95 event comparison* and source-verified conditional diagnostics. This is an arXiv preprint, not asserted to be an accepted journal article.

A final complete related-work search and reference metadata review remain required.

## Staged reproduction bundle: successful, not permanently archived

[v6.50 source-provenance staging CI #48409073142](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48409073142) **SUCCEEDED**, archive artifact ID **16337681024**. It builds `E1_v650_submission_reproducibility_STAGING_NOT_DOI.zip` and independently verifies every in-archive file's SHA256 fingerprint against `reproduction/SHA256_MANIFEST.json`. It includes original v6.26/v6.27 primary result, v6.38 original event prevalence, v6.50 original alert counts, **both v6.13 original primary-model checkpoints with SHA256 equality against their source training manifest**, v6.39 twelve sensitivity-trained checkpoints, v6.47 source conditional diagnostics, v6.48 figure PNG/SVG files, Git-tracked scripts/tests/working manuscript/docs and source commit. The CI captures its **runner pip freeze**, which is *not yet a controlled, portable dependency lockfile*. The staged archive explicitly says that original full native TAS temperature arrays are **not included** and still need documented source data access and licenses.

**Do not call this a Zenodo dataset or DOI.** GitHub Actions archive artifacts expire. A separate durable deposit with DOI, complete machine-executable environment and data access/licensing statement is still required. This experiment has still **not** run a prospective SSP generalization assessment. Older SSP source cross-version equality remains **81/84**, failed and excluded.

## Remaining submission blockers (after v6.50)

1. Independent permanent public archival deposit + DOI, original TAS source provenance/data license/access statement, and portable exact dependencies.
2. Comprehensive reference coverage, including peer-reviewed and current SFNO/heatwave forecast evaluation studies and the strongest adjacent works.
3. Fair FPR-matched operating-point comparisons/decision-cost justification; the frozen original 1960s rule makes lower Recall conditional on a specified alarm ceiling.
4. Original 1970s target decade predates 1980–2004 training and was not fully blind; cannot be presented as future-chronological skill.
5. Authors/affiliations/funding/competing interests/data ethics/journal formatting and independent external methodological review.

**Decision: third simulated review MAJOR REVISION; HOLD FORMAL SUBMISSION.** There is no need to expand exploratory 2005–2014 model runs solely to add more figures before closing these material editorial and reproducibility issues.
