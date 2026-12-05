# v5.81 — Leave-one-GCM-out transport test of fixed FNO postprocessing

**Evidence status:** The independent [v5.80 original three-GCM 156-record source audit #47494034811](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494034811) **SUCCEEDED**. The new [v5.81 leave-one-GCM-out source CI #47494929077](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494929077) was **queued** when this document was written. Fold outcomes below were computed by an independent local aggregation of the three original v5.79 source-record archives, and should be labelled preliminary until the v5.81 CI is verified.

## Why this is NOT Historical-only calibration

The original Historical cohorts have sparse, not contiguous, daily pairs in 2005–2014, and those same validation years helped select the Historical-frozen checkpoints. Consequently they cannot simply be repurposed as an independent fitting sample for five-day sustained-event forecast calibration. A genuine Historical-only calibration must obtain contiguous Historical validation periods untouched by both checkpoint selection and correction fitting or reserve a new time block, then lock all decisions prior to SSP evaluation.

Instead this experiment explicitly uses **SSP outcomes from two GCMs to select a single global fixed adjustment**, and then evaluates its performance in the third **unseen GCM** without using that GCM's outcomes for selection. This tests limited **source-model transfer**, not Historical-only calibration, independent-year time transfer, causal mediation, or prospective skill. The GCM holdouts share evaluation years/scenarios and geography.

## Selection policy, locked before holdout

Candidate original frozen FNO4× output transforms: unchanged, +0.5 K, 1.1× anomalies around the *original Historical training mean*, and both adjustments. Candidate strengths were fixed in v5.79 and were not refitted. For each left-out GCM:

1. Average each candidate's **Recall − FPR** (Youden's J) across the other two GCMs, averaging three original FNO seeds within each of four correlated year×SSP conditions first.
2. Restrict to candidates with **mean training-GCM RMSE ≤ mean untouched-FNO training-GCM RMSE + 0.10 K**.
3. Select the eligible candidate with maximal training-GCM Youden J; stable ties prefer unchanged FNO.
4. Freeze that candidate and report its difference from original unchanged FNO **only in the left-out GCM**. No target-GCM outcome is used by the policy choice.

## Preliminary local leave-one-GCM-out results

All three held-out GCM folds select the already-fixed **+0.5 K** arm, and the following *left-out source* comparison results are recovered directly from original source archived scores:

| Left-out GCM | Training GCMs | Selected arm | Heldout ΔRecall (pp) | Heldout ΔFPR (pp) | Heldout ΔRMSE (K) |
|---|---|---|---:|---:|---:|
| AWI | BCC, CAMS | +0.5 K | +8.898 | +6.335 | +0.0967 |
| BCC | AWI, CAMS | +0.5 K | +8.676 | +4.559 | −0.0177 |
| CAMS | AWI, BCC | +0.5 K | +8.603 | +4.204 | +0.0609 |

**Interpretation:** All three original-source GCM transfer folds favor the same already-specified fixed perturbation under the chosen two-GCM scoring policy, but each incurs an **increased false-positive rate** in held-out evaluation, and two of three have worse temperature RMSE. This does **not** show an operational improvement or causal mechanism; it shows that a predeclared FPR-aware selector can prefer a modest shift to a more aggressive amplitude change when sources and objective are held fixed.

This is based on **n=3 independent GCMs**, not independent year×SSP cases/pixel-days/seeds. With so few independent GCMs, no p-value, inferential interval or general transfer guarantee is justified. The choice of objective (J) and RMSE allowance also remains a modelling decision that needs stakeholder-driven costs and independent evaluation in other models/regions.

## Source integrity and verification

- AWI original [v5.79 CI #47489761647](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489761647)
- BCC/CAMS original [v5.79 CI #47489776217](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47489776217)
- Three source-independent original [v5.80 audit #47494034811](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47494034811)
- [v5.81 exact selection algorithm](../scripts/evaluate_cmip6_v581_leave_one_gcm_out_fixed_policy.py)
- [v5.81 source and holdout gate workflow](../.github/workflows/e1-cmip6-v581-leave-one-gcm-out-fixed-policy.yml)
- Original strict cross-version source equivalence remains **81/84 FAILED**, and is not repaired by any subsequent separate original-source experiment.

## Next stage

Obtain a *genuinely distinct Historical or other pre-declared source/time calibration cohort* with **consecutive** daily temperature fields and at least five days of lead-in. Separate parameter tuning from test model/years. A robust correction must quantify full RMSE, Recall, FPR, CSI, missed events and retained runs with a frozen operating rule. Do not describe this leave-one-GCM-out SSP-source policy as Historical-only correction.
