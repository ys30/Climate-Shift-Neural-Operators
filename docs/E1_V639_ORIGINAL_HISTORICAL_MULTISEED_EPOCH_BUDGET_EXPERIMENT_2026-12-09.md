# E1 v6.39 — Twelve original-source Historical FNO training arms: 3 seeds × 2 budgets (2026-12-09)

**Purpose:** directly address simulated reviewer criticism that the v6.13 CESM2/CNRM FNOs were fixed at a single seed (11) and only two epochs. Unlike preceding source-free audit/wording work, v6.39 **implements real new Historical FNO fitting** using the immutable original v6.03/v6.04/v6.11 source chain. Training and result claims must wait for CI run completion; this protocol itself is not an experimental result.

## Predeclared design

| Dimension | Fixed values |
|---|---|
| GCM native source | CESM2 r10i1p1f1 gn; CNRM-CM6-1 r1i1p1f2 gr |
| Native to coarse | 8×8 nonoverlapping mean pool; CESM2 24×36; CNRM 16×32 |
| Training years | 1980–2004 Historical JJA; 25 summers, 2,300 within-year daily pairs |
| Descriptive assessment | 2005–2014 Historical JJA; 10 previously inspected summers, 920 pairs |
| Seeds | **11, 23, 37** |
| Training epochs | **2, 6**; no early stopping / best-checkpoint selection |
| Trainable architecture | Residual FNO2d, width 8, 4×4 Fourier modes, depth 2 |
| Optimizer | Adam LR 0.002, batch 12, training-only scalar normalization |
| Total new arms | **2 GCMs × 3 seeds × 2 epoch budgets = 12** |
| Measured here | per-epoch train normalized MSE; one-day validation FNO and same-day Persistence RMSE, pooled/per-year |
| Not measured here | 1970s event Recall/FPR, SSP target skill, alternative detector operating points |

Original v6.13 checkpoint artifacts and 0 K event-policy results remain intact. Every v6.39 arm is a **new model** with its own SHA-256 file fingerprint and explicit seed/epoch manifest. Longer optimization is not silently treated as the old frozen model; it is a sensitivity analysis. Neither the **1970–1979** target assessment nor any **2060s SSP** target grid is opened. The 2005–2014 RMSE target years have already been inspected in prior pilots, so they are descriptive diagnostics, *not untouched model-selection data*.

## Executable implementation

- Training: `scripts/train_cmip6_v639_historical_multiseed_budget.py`.
- Strict contract tests: `tests/test_cmip6_v639_historical_multiseed_budget.py`.
- Source-authenticated CI: `.github/workflows/e1-cmip6-v639-historical-multiseed-budgets.yml`.
- Original v6.03 metadata artifact from run #47694075947; v6.04 native calendar artifact from #47702157247; v6.11 Historical original native summer QA from #47867582252.
- Machine outputs (when original CI completes): twelve `.pt` checkpoints and `v639_new_Historical_multiseed_epoch_budget_one_step_diagnostics_NO_SSP.json`, containing all individual checkpoint SHA-256 values and source chunk provenance.

## Critical analysis caveats

1. The training-time 1980–2004 P95 is unchanged; no new P95 fitting on held-out future targets.
2. **The current 1970s result is still original seed 11, two epochs, v6.13**, not the new 12-arm sensitivity grid. No multi-seed event superiority or deficits are inferred until independently evaluated after a frozen scoring protocol.
3. A new per-seed/epoch 2005–2014 *one-step* RMSE comparison does not measure five-day extreme-event Recall and cannot establish robustness of original event results. If fitting completes, the next correctly labeled stage is same-origin five-day inference on an appropriately frozen **Historical** cohort, with no post-hoc selection of best seed/epoch from 1970s.
4. Twelve arms cover training initialization and budget variation under the same small architecture, not an architecture sweep; training time limits and GPU/CPU effects must be reported.
5. Model sources are simulated climate GCMs, not observed real future temperatures. Any genuine 2060s SSP experiment remains under the v6.29/v6.30 source-access block.

**Submission status:** This experiment directly addresses the reviewer training-budget concern but cannot be considered complete before the original CI and artifact are verified. Even success will not resolve backward-chronological assessment or blind future generalization.
