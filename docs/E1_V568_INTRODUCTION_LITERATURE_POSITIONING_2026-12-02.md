# E1 v5.68 — Introduction, current literature positioning and publication gap

**Working manuscript draft, 2 December 2026.** This is a **source-checked positioning exercise**, not a claim of priority, a completed systematic review, journal acceptance, or a full architecture comparison. The study currently uses three independent CMIP6 GCM members and its v5.68 cross-version source audit remains **81/84**; the directly replayed 372-row experiment is separately CI-reproduced.

## 1. Draft Introduction

Assessing climate-related risk requires models that represent not only typical atmospheric conditions but also persistent high-temperature events. General circulation models and Earth system models underpin climate assessment, yet their computational demands can limit rapid, application-specific scenario analysis. Learning-based emulators and neural operators have become attractive complements because they can approximate complex mappings at lower computational expense. Their suitability nevertheless depends on the particular quantity, time resolution and decision context being emulated rather than on mean forecast accuracy alone (Tebaldi et al., 2025).

Fourier neural operators (FNOs) are one promising modeling family. In climate downscaling, Yang et al. (2024) demonstrated a neural-operator approach capable of zero-shot evaluation at unseen spatial upsampling factors. That study addresses **resolution transfer**, which is not identical to extrapolation under altered future-climate distributions. More recent neural-operator climate emulators have placed greater emphasis on stability and physically meaningful climate statistics: LUCIE, for example, uses a spherical Fourier neural operator and evaluates long-term climate variability and extreme-event statistics (Guan et al., 2025). Such demonstrations make it especially important to test whether global or aggregate fidelity also translates to temporally coherent event detection under climate shift.

A rapidly developing body of work highlights the limits of treating good in-distribution skill as evidence for reliability under novel forcing or unseen climate regimes. Chen et al. (2026) examined NeuralGCM across weather, interannual variability and idealized out-of-distribution uniform-warming experiments, demonstrating meaningful responses while documenting specific biases. Rucker et al. (2026) benchmarked regional temperature trends and extremes for ACE2 and NeuralGCM and found important remaining failures, including heat-extreme trend representation in the U.S. Southwest. Recent preprints similarly emphasize explicit distribution-shift testing and historical-only training protocols: Navarro et al. (2026) study climate foundation models under no-analog forcing shifts, while Stanley-Clamp et al. (2026) analyze climate-emulation OOD behavior and propose seasonal changes as a proxy testbed. These studies show that climate-related generalization is not an unstudied topic; the question is **which failure modes and evaluation endpoints remain insufficiently characterized**.

For event-oriented users, a forecast of daily-mean temperature can be close in average error while making different decisions about whether three or more consecutive days qualify as unusually hot. Evaluation with a reference threshold therefore introduces discontinuities: small changes near the threshold can split, remove or create multiple event days. Such behavior has implications for Recall, false positives and the apparent value of training losses that upweight extremes. It also means that comparing only event Recall can conceal substantial increases in false-alarm burden. The present study focuses on this operationally interpretable diagnostic of model-to-model climate prediction, not an operational warning service.

Here we evaluate frozen historical-trained FNOs using three distinct CMIP6 GCM sources, comparing 2040/2050 summer daily-mean TAS targets under SSP245/585. We combine native-grid cosine-latitude-weighted event-day confusion metrics with a three-day qualifying event definition, contrasts between standard (1×) and high-tail-weighted (4×) frozen FNO configurations, and an independently executable, prespecified five-point *forecast-temperature* perturbation grid. This design asks three connected questions: **(i)** does increased extreme-tail training weight improve persistent-event detection and what is its false-alarm cost; **(ii)** how much do these conclusions depend on the chosen fixed forecast operating point; and **(iii)** can numerical threshold-edge sensitivity affect strict reproduction of original frozen-source event metrics? We emphasize transparent source provenance and report correlated within-GCM conditions descriptively rather than claiming twelve independent climate-model replicates.

The intended contribution is a **focused evaluation protocol and empirical case study** for persistent-event fidelity under simulated future-climate conditions, not a new climate emulator architecture, a proof of transferable global climate skill, or a first demonstration that climate ML suffers OOD degradation. The reported offset grid is a *prediction perturbation sensitivity diagnostic* and must not be interpreted as a physically simulated 1 K warmer climate. Before definitive publication claims, the unresolved three AWI source comparison records and the small three-GCM ensemble must be addressed or scoped explicitly.

## 2. Relevant related work and what it does *not* establish

| Work | Verified publication status | Main contribution | Relationship to this project |
|---|---|---|---|
| Yang et al. (2024), *Fourier Neural Operators for Arbitrary Resolution Climate Data Downscaling* | JMLR 25(420), 1–30 | FNO zero-shot resolution generalization in downscaling | Operator background; resolution transfer differs from long-term climate shift and three-day event-day FPR |
| Tebaldi et al. (2025), *Emulators of Climate Model Output* | *Annual Review of Environment and Resources* 50, 709–737 | Review of emulator capabilities and fit-for-purpose assessment | Motivation for event-specific validation |
| Guan et al. (2025), *LUCIE: A Lightweight Uncoupled Climate Emulator With Long-Term Stability and Physical Consistency* | *Journal of Advances in Modeling Earth Systems*, DOI 10.1029/2025MS005152 | SFNO-based climate emulator; stability, variability and extremes | Strong comparator in literature, though the present study does not benchmark LUCIE directly |
| Chen et al. (2026), *Hierarchical Testing of a Hybrid Machine Learning–Physics Global Atmosphere Model* | *AGU Advances*, DOI 10.1029/2025AV002075 | Hierarchical tests including idealized OOD warming | Climate regime shift evidence; note that idealized physical forcing is **not** the same as perturbing predicted TAS |
| Rucker et al. (2026), *Benchmarking Regional Thermodynamic Trends in an AI Emulator, ACE2, and a Hybrid Model, NeuralGCM* | *Geophysical Research Letters*, DOI 10.1029/2025GL120185 | Benchmarks regional trends/extremes and identifies regional failures | Underscores importance of regional extreme metrics |
| Navarro et al. (2026), *Assessing the Robustness of Climate Foundation Models under No-Analog Distribution Shifts* | arXiv preprint 2603.23043 (verify subsequent publication before submission) | Historical-only OOD foundation-model benchmarks | Strong direct overlap in OOD framing; differentiate on persistent-event Recall/FPR and precision of provenance |
| Stanley-Clamp et al. (2026), *No Epoch Like the Present: Robust Climate Emulation Requires Out-of-Distribution Generalisation* | arXiv preprint 2605.22248 (verify subsequent publication before submission) | Seasonal-shift OOD proxy and physically motivated decomposition | Prior OOD diagnostics; different shifting regime and event definition |

## 3. Defensible gap and positioning

**Do not claim** that neural operators have never been evaluated on climate extremes or distribution shifts: the 2025–2026 literature already covers both.

The *narrower* gap supported by the present review is the need for transparent, **frozen-Historical, native-grid, multi-day event confusion and false-alarm cost analyses** across source GCMs, with model weighting vs fixed forecast operating-point effects separated and numerical boundary sensitivities audited. This is best framed as a reproducible empirical evaluation/protocol contribution, not a fundamentally novel neural architecture.

Potential contributions, in manuscript order:
1. Three-source-GCM historical-frozen comparison of 1× and 4× FNO weighting for **≥3-day qualified event-day Recall and genuine FPR**, using area-weighted confusion denominators.
2. A *prespecified* fixed forecast perturbation analysis showing model-weight benefits and false-alarm burdens shift with the operating point (372 source-native records, CI-reproduced).
3. Threshold-boundary reproducibility forensics demonstrating a sufficient single-ULP mechanism for three cross-version mismatches, without silently declaring equality.
4. Documentation of provenance checks and constraints that distinguish repeated conditions from independent climate members.

**Major publication weaknesses still to address:** three independent GCMs only; no broad operator architectural benchmark; uncertain independent Historical calibration; three of 84 source-equivalence comparisons not exact; scope of daily-mean TAS instead of real observed heatwaves or tasmax; possible mismatch between generalization language and evidence supplied by local additive forecast offsets. Keep claims proportional to the actual experiments.

## 4. Candidate target framing

- *Environmental Modelling & Software*: prioritize methods, auditable benchmark protocol, source provenance, tests and reproducibility. A stronger methodological comparison would be useful.
- *Geoscientific Model Development*: prioritize rigorous climate model evaluation, baseline comparators, fully recoverable workflows and clear GCM limitations.
- A climate/AI application journal: prioritize physically meaningful failure-mode interpretation and adequately sized independent source set; avoid making a novel-architecture claim.

These are *possible positioning options*, not confirmed journal suitability or current aims-and-scope checks.

## 5. Source list (verified source pages)

1. Yang, Q., et al. (2024). *Fourier Neural Operators for Arbitrary Resolution Climate Data Downscaling*. JMLR 25(420):1–30. https://www.jmlr.org/papers/v25/23-0597.html
2. Tebaldi, C., Selin, N. E., Ferrari, R., & Flierl, G. (2025). *Emulators of Climate Model Output*. *Annual Review of Environment and Resources*, 50:709–737. https://doi.org/10.1146/annurev-environ-012125-085838
3. Guan, Y., et al. (2025). *LUCIE: A Lightweight Uncoupled Climate Emulator With Long-Term Stability and Physical Consistency*. *Journal of Advances in Modeling Earth Systems*. https://doi.org/10.1029/2025MS005152
4. Chen, et al. (2026). *Hierarchical Testing of a Hybrid Machine Learning-Physics Global Atmosphere Model*. *AGU Advances*. https://doi.org/10.1029/2025AV002075
5. Rucker, K., et al. (2026). *Benchmarking Regional Thermodynamic Trends in an AI Emulator, ACE2, and a Hybrid Model, NeuralGCM*. *Geophysical Research Letters*. https://doi.org/10.1029/2025GL120185
6. Navarro, M. C. A., Li, G., Wolf, T., & Perez-Ortiz, M. (2026). *Assessing the Robustness of Climate Foundation Models under No-Analog Distribution Shifts*. arXiv:2603.23043. https://arxiv.org/abs/2603.23043
7. Stanley-Clamp, B., Lei, A., Christensen, H. M., & Posner, I. (2026). *No Epoch Like the Present: Robust Climate Emulation Requires Out-of-Distribution Generalisation*. arXiv:2605.22248. https://arxiv.org/abs/2605.22248

Before submission, check final author lists, precise bibliographic details and any peer-reviewed versions. All literature statements above are paraphrases; they are not invented results of a side-by-side benchmark run.

**Project evidence:** [Consolidated manuscript Results/Discussion/Methods](E1_V568_CONSOLIDATED_RESULTS_DISCUSSION_SUPPLEMENTARY_METHODS_DRAFT.md); [CI-reproduced 372-row descriptive result](E1_V568_CI_REPRODUCED_DIRECT_NATIVE_FIXED_GRID_RESULTS_2026-12-02.md). **Original cross-version equivalence remains 81/84, not 84/84.**
