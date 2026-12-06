# E1 v5.99 — AWI legacy 84-row source-replay floating-point boundary forensics

**Status:** original-source numerical boundary sensitivity reproduced in the pinned real GitHub Actions CI **SUCCESS [#47675645719](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47675645719)** (the initial run #47674988531 failed a nonfinite-input unit-test exception-message order and was corrected without changing scoring logic). Successful artifact ID **15998284827**, named `e1-v599-original-AWI-3-P95-float32-equality-tie-FORENSIC-ONLY-NOT-STRICT-84row-PASS`. **The old strict 84-row replay remains 81/84, NOT 84/84.**

## Distinguish strict original result from diagnostic counterfactual

The earlier old SSP original source replay **still fails strict 84/84 equivalence**, with 81/84 rows under the unchanged source rule. [v5.98](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47674354959) independently verified the exact three AWI failing identities.

I obtained the **original v5.68 AWI native frozen forecasts** from successful exporter [#46744098211](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46744098211) (artifact ID 15541095627), the original v5.46 AWI recorded per-seed Recall/Precision from [#46176510328](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46176510328) (artifact ID 15275947475), and the original v5.65 reconstructed 84-row confusion from [#46237399588](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588) (artifact ID 15299838602).

### Exact archived float32 forecast/P95 equality points

Every one of the three failed native `float32` forecast arrays contains **exactly one** forecast temperature value equal to the matching immutable original train-only monthly P95. Forensic indices are **zero-based**, ordered (day index in the 91-day original summer, native latitude index, native longitude index):

| GCM/year/SSP | FNO historical multiplier/seed | Forecast exactly equals P95 | Old strict direct-minus-reconstructed weighted confusion | After increasing ONLY this tied prediction by one float32 ULP |
|---|---|---|---|---|
| AWI 2040 SSP245 | FNO4× seed11 | (63,8,11) | TP −1.67363033, FP −0.83681516, FN +1.67363033, TN +0.83681516 | TP/FP/FN/TN agree to floating precision |
| AWI 2040 SSP585 | FNO1× seed33 | (47,1,0) | FP −0.89376900, TN +0.89376900 | TP/FP/FN/TN agree to floating precision |
| AWI 2050 SSP245 | FNO1× seed33 | (36,8,20) | FP −3.34726066, TN +3.34726066 | TP/FP/FN/TN agree to floating precision |

These discrete area differences are explained by how **three-day qualified predicted event runs** extend or split when a single boundary day equals the threshold. One boundary pixel/day may change more than one qualified event-day. Original native latitude weights are `cos(latitude)`.

Across the entire AWI 28-row source cohort, **six** archived predicted pixel/days exactly equal the P95 threshold, distributed across six frozen model/seed-case combinations. **Three** affect any qualified-event TP/FP/FN/TN count; three do not. This sharpens the issue: the original 81/84 discrepancy is *not* a broad failure of model reproducibility, but a small threshold-boundary sensitivity in a subset of exported float32 forecast arrays.

### Earlier source values confirm no algebraic v5.65 copy mismatch

For each failed record, original archived per-seed v5.46 Recall/Precision match v5.65's reconstructed ratios exactly:

| AWI / source case | Original v5.46 Recall = v5.65 | Original v5.46 Precision = v5.65 |
|---|---:|---:|
| 2040 SSP245, FNO4× seed11 | 0.8187959950053325 | 0.7539355507461609 |
| 2040 SSP585, FNO1× seed33 | 0.7455528179123091 | 0.7784927824205140 |
| 2050 SSP245, FNO1× seed33 | 0.7515892434890539 | 0.8000648193155528 |

The remaining plausible source explanation is that the older original scoring and the later native float32 export sat on opposite sides of an exactly tied threshold after rounding/casting, **or** differed in an equivalent boundary-handling detail. The original unarchived high-precision forecast values have not been demonstrated available. A one-ULP counterfactual is a **sufficient numerical explanation**, not proof of what original v5.46 used internally.

## Crucial scientific integrity boundary

- **Do not** change the canonical definition `forecast > fixed P95` to `forecast >= P95` to force a PASS.
- **Do not** relax original rate or area tolerances.
- **Do not** silently replace original source or stored result scores.
- **Do not** assert strict old 84/84 source replay has been achieved: the strict archive remains **81/84**.
- **Do not** use the new 1970s Historical retrospective findings to infer prospective 2040/2050 SSP forecasting skill.
- The forensic job **reads already-used 2040/2050 SSP targets** for source consistency; it does not refit future-target models or select thresholds.

## Reproducibility

- Forensic implementation: `scripts/audit_cmip6_v599_awi_float32_p95_equality_forensics.py`.
- Unit tests: `tests/test_cmip6_v599_awi_float32_p95_equality_forensics.py`.
- Original pinned 28-row v5.99 CI [successful #47675645719](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47675645719).
- Exact original exporter: [#46744098211](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46744098211).
- Pending source-policy research: compare archived model float32 rounding with reproducible pre-cast higher-precision model output from the same frozen checkpoints, without using SSP targets to modify original model selection or scoring.

**Manuscript wording:** Three discrepant legacy AWI forecast rows were traced to the sensitivity of qualified-event masks to an exact archived float32 forecast/P95 boundary. One-ULP counterfactual replay reproduces earlier source confusion counts, while the unchanged strict threshold definition continues to yield 81/84 matched rows. The actual original pre-rounding source mechanism remains unverified.
