# v6.51 — Submission availability text and reproducibility ledger (10 December 2026)

## Draft Data Availability statement (not a claim of permanent deposit)

The analyses use **CMIP6 Historical** simulated near-surface temperature fields for **CESM2** and **CNRM-CM6-1**, downsampled to fixed 24×36 and 16×32 coarse-grid fields, respectively. Historical-only model training used **1980–2004** summertime temperature data; the original retrospective event assessment considered **1970–1979** and was calibrated on the earlier **1960–1969** period. The earlier assessment years *precede* model training and had been inspected for source data quality; these are not untouched forward-chronological observations. The separately reported **2005–2014** supplementary evaluation years were also inspected during model development. No 2060s SSP target-temperature forecast generalization was established.

The original model-specific source identifiers, data validation and checksum procedures, coarse-grid transformations and model-training routines are contained in the code repository. Underlying CMIP6 source temperature arrays are **not redistributed** in the present manuscript archive and require independent data-provider access under applicable terms. A public permanent DOI for the complete derived results and checkpoint bundle has **not yet been issued**; current GitHub Actions artifacts are temporary and should not be represented as durable, publisher-deposited datasets.

## Draft Code Availability statement

Code for the original 1970s source-verified evaluation, 1960s pre-assessment FPR-constrained offset selection, source-hashed outputs, uncertainty analysis and the 2005–2014 supplementary diagnostic experiments is available at [ys30/Climate-Shift-Neural-Operators](https://github.com/ys30/Climate-Shift-Neural-Operators). A SHA256-verified *staging* bundle of the working paper, original primary v6.13 model weights, twelve v6.39 separately trained sensitivity weights, original archived metrics and supplementary figures was built in [CI #48409073142](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48409073142). It is **NOT a permanent release or DOI**. Exact Git source revision and per-file SHA256 checks are part of that archive.

A CI runner `pip freeze` is included for forensic reproducibility, **not** as a portable hash-locked or guaranteed identical runtime specification. The underlying CMIP6 temperature datasets are **not contained** in the ZIP. Full independent raw-temperature replay depends on those datasets, original Zarr codecs and provider access.

## Exact machine-readable original source ledger

| Component | Source CI | Scope | What is verified |
|---|---|---|---|
| v6.13 primary checkpoints | [#47878039126](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47878039126) | 1980–2004 Historical only | Both primary checkpoint SHA256 equal original training manifest |
| v6.24 calibration grid | [#48112015067](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112015067) | 1960–1969 Historical only | Five fixed temperature offsets per GCM, 1970s not scored |
| v6.25 frozen policy | [#48112541235](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112541235) | 1960s only | 0 K selected under a **one-sided FPR ceiling (FPR-ceiling)**, not exact FPR match |
| v6.51 policy replay | [#48599721554](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48599721554) | Source-only archive | Original v6.25 decisions precisely recomputed, 3/5 feasible in each GCM |
| v6.26 primary 1970s | [#48112916699](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699) | 1970–1979 Historical | Archived qualified-event confusions, 0 K frozen |
| v6.27 bootstrap | [#48113724766](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766) | 1970s source statistics | Ten-year paired resampling |
| v6.38 source prevalence | [#48376259566](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48376259566) | 1970s source | Authentic observed-positive rate |
| v6.50 predicted alerts | [#48408505747](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48408505747) | 1970s source | Predicted-positive and false-positive integer counts |
| v6.50 staging ZIP | [#48409073142](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48409073142) | Working paper & models | In-ZIP file SHA256, original primary checkpoints, does **not** confer DOI |

## Fresh Linux reproduction check — completed

[GitHub Actions run #48600244854](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48600244854) **SUCCEEDED**. It built a clean Linux Python 3.11.18 environment, passed its six source/unit-test modules and `pip check`, and SHA256-verified both original v6.13 primary FNO checkpoint files **without deserializing untrusted model objects**. The run archived a resolved package-version snapshot and SHA256 of its exact `pip freeze` contents (artifact **16431072325**). Observed key resolved versions on that GitHub runner: NumPy **2.4.6**, PyTorch CPU **2.15.0+cpu**, Matplotlib **3.11.2**, cftime **1.6.6.1**, numcodecs **0.16.6**.

This establishes **fresh-runner source-test compatibility and original checkpoint-byte integrity**, *not* a full original FNO training/inference rerun or a portable supply-chain-verified `--require-hashes` dependency lock. The original CMIP6 TAS arrays were not downloaded; no SSP target data was read. New Python package versions differ potentially from the historical original training environment, so exact numerical replay on independent machines is still an open verification goal. The run stores an environment snapshot, not the original 2026 execution environment.

## Deposit and journal submission gates

- [x] Exact primary original event prevalence and predicted alert counts checked.
- [x] Primary frozen v6.13 checkpoint hashes checked against the source training manifest.
- [x] A source-hashed *temporary staging ZIP* created and verified.
- [x] Calibration source independently confirms one-sided FPR ceiling and no exact FPR-matched candidate.
- [x] Fresh Linux Python 3.11 source smoke tests and original primary checkpoint SHA verification.
- [ ] A portable wheel-hash-locked environment (the fresh-runner `pip freeze` is not sufficient).
- [ ] Permanent research-data publication (e.g., Zenodo) **and actual issued DOI**, with explicit dataset licences/provenance.
- [ ] Complete scholarly literature and DOI metadata audit, not just five background references.
- [ ] Peer-reviewed scope check of backwards-Historical transfer, non-independent overlapping events and only two GCMs.
- [ ] Author-approved final metadata: journal, affiliations, acknowledgements, funding, conflict-of-interest statements, author contributions and submission declarations.
- [ ] Independent, predeclared validation if any future SSP generalization is claimed; do not retroactively call 2005–2014 blind.

**Submission gate: HOLD.** The 1970s finding is reproducible at the original archive-statistics level and retains meaningful warning-policy limitations. No journal submission, DOI publication or forward-chronological proof has been claimed.
