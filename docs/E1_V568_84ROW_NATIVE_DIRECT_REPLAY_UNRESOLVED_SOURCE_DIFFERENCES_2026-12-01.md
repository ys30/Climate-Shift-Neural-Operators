# E1 v5.68 — Three unresolved AWI direct-vs-reconstructed original source differences

**Date:** 2026-12-01. **Status: STRICT 84/84 SOURCE REPLAY NOT VERIFIED.**
Do not use this report as an attestation, calibration study, or publication-ready
claim of exact v5.65 per-seed reproduction.

## Verified execution provenance

- Original v5.65 successful **derived/reconstructed** weighted confusion matrix:
  [run 46237399588](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588).
- AWI original frozen native daily forecast export:
  [run 46744098211](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46744098211)
  (successful, with original archive and SHA manifest).
- BCC export:
  [run 46737630758](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46737630758).
- CAMS export:
  [run 46744129159](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46744129159).
- Full source mismatch diagnostic:
  [run 46739584034, artifact 15537442567](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46739584034/artifacts/15537442567).
  The diagnostic was generated against the first AWI frozen daily export,
  and its three anomaly identities and amounts were also independently
  reconstructed from the subsequent AWI export artifact.

## Exact 84-row audit finding

The original fixed 91-day source reference event area is reproduced.
Native daily direct forecast/event-mask confusion records match the
reconstructed v5.65 records under the original strict per-rate/per-area
tolerance for **81/84 rows**. All **3 discrepancies occur for AWI**:

| Source GCM / year / scenario | Frozen arm / seed | Direct minus reconstructed TP area | Direct minus reconstructed FP area |
|---|---|---:|---:|
| AWI / 2040 / SSP245 | FNO 4x / seed 11 | -1.673630327766 | -0.836815163884 |
| AWI / 2040 / SSP585 | FNO 1x / seed 33 | 0 | -0.893768995545 |
| AWI / 2050 / SSP245 | FNO 1x / seed 33 | 0 | -3.347260655532 |

- AWI: 25/28 records meet strict criterion.
- BCC: 28/28.
- CAMS: 28/28.
- Mean absolute source reference-positive discrepancy is not the problem:
  maximum direct-minus-reconstructed observed-positive area was near numerical
  roundoff (3.64e-12).
- In the worst case AWI direct-vs-reconstructed Recall differs by
  0.0001745055 (approximately 0.01745 percentage points).
- The direct native AWI exported FNO forecast tensors were inspected and
  **already have dtype float32** even after removal of explicit float32
  casting during export. Thus the hypothesis that only the export
  serialization cast causes these discrepancies is **not supported**.
  Do not enlarge audit tolerances or relabel the 84-row replay as PASS.

## Critical interpretation

v5.65 reconstructs each per-seed confusion matrix from source-archived
per-seed Recall/Precision and reference event-day area (including AWI v5.46
matching source). The v5.68 replay recomputes qualified event masks directly
from newly exported frozen native daily TAS forecasts. The original source
v5.34 aggregate 3-seed metrics are not a substitute for an exact per-seed
v5.46 match. Small differences may arise from prior prediction/evaluation
numerics or provenance differences, but the mechanism remains **unproven**.

## Required scientific resolution

1. Compare the three AWI per-seed v5.46 original matching records directly
   with both the source v5.34 per-seed evaluation and the new v5.68 direct
   event masks (TP, FP, FN, TN, Recall, Precision, predicted-event area).
2. Check exact historical checkpoint SHA, saved source tensor dtype and
   inference reproducibility; verify any pixel/day crossings of P95.
3. If source nonidentity persists, preserve separate evidence streams:
   **v5.65 reconstructed-original** and **v5.68 direct-native**. Label
   comparisons appropriately and do not represent them as bit-identical.
4. Keep the v5.68 372-row **SOURCE-VERIFIED original-equivalence** CI gate
   blocked unless and until the strict original 84-row audit passes.
   A separately labeled exploratory source-native offset grid would require
   an explicit methodology and provenance distinction.

**Statistical scope:** Exactly three independent CMIP6 GCM source members;
four year×SSP evaluations per member and seed arms are correlated.
No 12- or 84-independent-GCM inference or leakage-prone future threshold fit.
