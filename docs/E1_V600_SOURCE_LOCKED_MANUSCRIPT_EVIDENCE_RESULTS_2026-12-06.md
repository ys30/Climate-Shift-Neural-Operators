# E1 v6.00 — Source-locked manuscript evidence synthesis: verified

**Successful verification:** [GitHub Actions #47689724993](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47689724993). Complete downloadable artifact: `e1-v600-original-three-GCM-Historical-source-locked-manuscript-evidence-NOT-SSP-proof` (ID **16004616346**).

## What this version adds — and does not add

v6.00 **does not** train another model, refit offsets, optimize P95 or add newly independent GCM members. It cross-joins source-pinned, already-successful real-data artifacts from v5.92, v5.94, v5.96 and v5.99, rejecting a source mismatch between the original v5.92 yearwise Historical data and the v5.94 correction analysis by SHA256. It provides a consistent manuscript source-of-truth with 12 cross-method metric contrasts, three original qualified hot-run omission summaries, and a provenance manifest.

The verified Historical experiment is on original 1970–1979 summers for AWI/BCC/CAMS, with seed-specific bias fitted only using 1960–1969. Neural models were trained on 1980–2004 and original checkpoints selected from 2005–2014: **backward Historical extrapolation**, not prospective SSP testing.

## Source-verified complete hot-run omission and exclusive no-nearby forecast class

| GCM | Corrected FNO: zero above-P95 forecast days INSIDE true >=3-day run | Corrected FNO: no interior above-P95 forecast and no qualified forecast within ±2 days |
|---|---:|---:|
| AWI | 65.44% | 57.30% |
| BCC | 73.68% | 69.92% |
| CAMS | 82.58% | 75.33% |

Values are original native latitude-cosine-weighted fractions, with FNO values averaged descriptively over frozen seeds 11, 22, 33. The stricter last-column failure class is a subset of the first-column completely omitted runs; the two are **not** interchangeable.

In combination with independently source-replayed v5.92/v5.94 year-bootstrap contrasts, these results support an **observed mismatch between mean-temperature RMSE skill and retention of multi-day extreme events** in the three selected Historical GCM retrospective tests. This is not proof that FNO has poor future-climate skill in general, that all neural operators exhibit this behavior, or that a particular physical causal error mechanism has been isolated.

## Old future-SSP source forensic stays separate

The earlier 2040/2050 SSP reconstructed-vs-native 84-row source-equivalence question is still **81/84 strict matches**, with all three discrepancies in AWI. The successful [v5.99 forensic CI #47675645719](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47675645719) verified that exact archived float32 forecast/P95 equality points have a one-ULP **counterfactual** that numerically resolves those residuals. The strict greater-than P95 source rule remains unchanged. The actual pre-export float32 rounding mechanism is not proven because unarchived pre-cast forecast values are not available in the audited source artifacts. No retrospective future-target data were used to retrain FNO or select thresholds.

**Critical interpretation:** A successful forensic *explanation* of numerical differences is not a success of the original strict source replay. v6.00 explicitly records `legacy_original_strict_84row_replay_verified=false`.

## Source inventory

- [v5.92 paired 1970s Historical year bootstrap #47604077600](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600).
- [v5.94 same original seed-level corrected vs uncorrected FNO effect #47606634224](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47606634224).
- [v5.96 original Historical true-hot-run four-class taxonomy #47609665698](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47609665698).
- [v5.99 old AWI float32 P95 source numerical forensics #47675645719](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47675645719).

Generated files: `v600_12_source_locked_scientific_metric_contrasts.csv`, `v600_three_GCM_original_hot_run_omission_summary.csv`, `v600_source_locked_manuscript_evidence_manifest.json`. Source-manifest and source-CSV SHA256 values are embedded in the last file.

## Manuscript-ready concise statement

> In three selected original CMIP6 GCM members, five-day historical-only frozen FNO4× temperature forecasts were evaluated on backward Historical 1970–1979 summers with a seed-specific additive correction estimated separately from 1960–1969. Corrected FNO reduced daily-mean temperature RMSE point estimates relative to a matched native Persistence baseline in all three members, but displayed lower duration-qualified (at least three-day) hot-event Recall and CSI point estimates. Bootstrap uncertainty across resampled summers and leave-one-year-out diagnostic checks showed model-dependent strength of these contrasts. A source-verified true-run taxonomy found that 65%, 74% and 83% of actual qualified hot runs had no above-P95 predicted temperature in their interior for corrected FNO in AWI, BCC and CAMS, respectively. These findings concern retrospective Historical extrapolation under fixed native grid and event definitions, and do not establish prospective out-of-distribution SSP generalization. Separate legacy future-SSP source-replay differences remain documented as three threshold-boundary-sensitive AWI records, not a strict 84/84 replay success.

Suggested next nonredundant research: inspect original **pre-float32 model prediction precision** if reproducible from archived checkpoints, and establish a truly independent, predeclared SSP forecast evaluation. Do not tune SSP thresholds using the already-examined future target arrays.
