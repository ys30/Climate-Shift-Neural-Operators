# E1 v5.68 — Leakage-free threshold/calibration sensitivity: preregistered protocol

Status: **PROTOCOL ONLY — NOT RUN; NO NEW RESULTS**. This follows the verified v5.65 source-weighted three-GCM event-day FPR audit and the submitted v5.67 original FPR–TPR visualization. Do not label any outcome successful until an independent workflow and source integrity check complete.

## Scientific question

Can a decision rule selected only using held-out **Historical** data recover some of the 4× hot-tail FNO's event-day sensitivity benefit at a comparable true event-day false-positive rate, without refitting on any future SSP evaluation targets?

The v5.65 source-based FPR reconstruction is valid at the **existing frozen operating points**, but aggregate TP/FP/FN/TN and Recall/Precision **cannot** establish a new threshold curve. Exact threshold sensitivity requires the original continuous, daily, per-cell predicted TAS arrays (and original target TAS, Historical-local monthly P95, original native grid and latitude weights). No threshold-shift claims may be derived by rescaling confusion summaries.

## Lock and data provenance

- Audit sources: v5.65 successful run #46237399588; original FNO1×/FNO4× frozen Historical checkpoint SHA inventory (54 checkpoints across three GCMs); AWI/BCC/CAMS native-grid summer forecast archives. Preserve exact provenance and all scenario labels.
- 3 independent GCM members: AWI, BCC, CAMS. Four 2040/2050 × SSP245/585 cases per member are correlated evaluation conditions, not n=12 independent replications.
- Targets: native single-cell simulated daily-mean TAS run-qualified **at least 3 consecutive days** above Historical-only month-local P95 in the original 91-day summer window. All metrics use cos(latitude) cell weights, and the **same** true-event denominator for both model arms.
- Verify the raw unthresholded predictions and original masks reproduce original v5.65 FNO1×/FNO4× 3-day qualified-event TP, FP, FN, TN and predicted positive area, within numerical tolerances **before** introducing a new operating point. Missing original arrays = BLOCKED, not imputation.

## Leakage-free experimental design

1. Reserve an explicit Historical-only training, calibration and temporal test partition per GCM. Calibration dates must not overlap either FNO fitting dates or future SSP evaluation; freeze chronological split and seed list in a machine-readable manifest before tuning. Historical test must be untouched until selection is frozen.
2. Define a small predeclared rule family, e.g. additive predicted-TAS offset delta in kelvin applied before applying the **unchanged Historical-local monthly-P95 threshold** and regenerating full 3-day runs. Use a fixed offset grid declared before inspecting the future SSP results. Offset is a detection-rule sensitivity experiment, not retraining or probabilistic calibration.
3. Choose an offset separately per GCM/model using Historical calibration only, either (A) meeting a prespecified area-weighted FPR budget and maximizing event-day Recall, or (B) minimizing a fixed, declared cost-weighted false-alarm/missed-event loss. Choose one primary criterion in advance. Ties resolve toward smaller absolute offsets, then toward the conservative lower-FPR choice.
4. Recompute qualified masks, event-day confusion matrices and actual episode metrics on withheld Historical test and all four future year–SSP cases **without optimizing on those cases**. Threshold selection must be performed once per frozen calibration split and never revised on future outcomes. Report both untuned 1×/4× and Historical-selected 1×/4×, with absolute TPR/FPR operating points and within-case paired differences.
5. Report failure to meet Historical budget, saturation, rare-event denominators and missing provenance; do not silently drop model/scenario cases. Preserve 1× versus 4× training-seed pairing where source identifies it.

## Required verification gates

- No future SSP forecast TAS or future labels may enter offset selection or model fitting. Tests should assert disjoint dates and input paths, deterministic tie breaking, frozen rule-grid hashes and absence of SSP data in the calibration loader.
- Reconstruction gate: with offset exactly 0 K, native weighted three-day qualified event-day counts must reproduce archived v5.65 counts. Distinguish event-day FPR = FP/(FP+TN) from false discovery rate = 1−Precision.
- Split/run re-identification: a decision threshold can change day continuity and whether an episode qualifies. **Regenerate 3-day runs after each offset**; never shift old binary masks or extrapolate aggregate scores.
- Track actual strict qualifying predicted episode splitting, intra-reference cold interruptions and reference-hot-day coverage separately; matching-only ±1-day candidate multiplicity remains a different diagnostic.
- Persist source-run IDs, checkpoint SHAs, calibration dates, selection parameters, original and modified native mask checksums, all seed-level and per-GCM case metrics, toolchain versions, and a provenance manifest with explicit PASS/BLOCKED state.
- Summaries are descriptive at the independent GCM level (n=3). No pixel-, day-, year-, SSP- or seed-level pseudoreplicated population p-values or confidence intervals.

## Figures / interpretation

- Two-point v5.67 frozen raw FPR–TPR arrows remain the primary **existing evidence**.
- If v5.68 is executed, add dashed Historical-selected operating-point paths on the exact same native FPR–TPR axes, visually distinguish calibration and future test, and display separate GCM panels to avoid treating 12 correlated conditions as independent samples.
- A better Historical-tuned FPR–Recall tradeoff in future SSP is a **conditional, model- and climate-source-specific empirical result**, not evidence of general calibration transfer or the intrinsic causal properties of all Fourier neural operators.

## Execution status / next action

1. Verify v5.67 workflow result and retrieve its original two-figure artifact.
2. Inventory *continuous* daily forecast archives across all three original GCMs; check identical original grid/time and checkpoint SHA for the already verified baseline.
3. Only if original continuous arrays and disjoint Historical calibration partitions are available, implement the preregistered threshold grid and automated source replay. Otherwise publish a BLOCKED provenance report and do not substitute reconstructed aggregates.
