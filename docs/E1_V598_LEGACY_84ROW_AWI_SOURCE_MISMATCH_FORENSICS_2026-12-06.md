# E1 v5.98 — Original 84-row v5.65/v5.68 replay forensic findings (UNRESOLVED)

**Verified *diagnostic* CI**: [#47674354959](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47674354959), evidence artifact `e1-v598-three-old-AWI-source-replay-differences-UNRESOLVED-NOT-84row-PASS`. Original pinned comparison: [v5.68 #46749310322](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46749310322), original diagnostic artifact ID `15543720000`. Original reconstructed weighted confusion source v5.65 SHA256: `214bd93d4693755088405b0acaf54fea8e4d48533b7fde7cc9b24132ed89a6c4`.

**Scientific gate status: 81/84 strict rows match, three remain different. The full original 84-row zero-offset replay is NOT verified.** v5.98 deliberately verifies the **failure inventory**, not source equivalence, does not modify tolerances and cannot change the underlying original source run.

## Exact three rows failing strict source equivalence

Differences are **direct native event-mask computation minus the older source-reconstructed v5.65 count**, in cosine-latitude-weighted native grid-event-day area units. TPR/Precision/FPR differences are dimensionless; one percentage point = 0.01 in those differences.

| GCM / future condition | Original model | Seed | ΔTP | ΔFP | ΔFN | ΔTN | ΔRecall | ΔPrecision | ΔFPR |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| AWI / 2040 SSP245 | FNO4× | 11 | −1.673630 | −0.836815 | +1.673630 | +0.836815 | −0.000174506 | +0.000021039 | −0.000020522 |
| AWI / 2040 SSP585 | FNO1× | 33 | 0.000000 | −0.893769 | 0.000000 | +0.893769 | 0.000000000 | +0.000081610 | −0.000021555 |
| AWI / 2050 SSP245 | FNO1× | 33 | 0.000000 | −3.347261 | 0.000000 | +3.347261 | 0.000000000 | +0.000300264 | −0.000081900 |

All 28 BCC and all 28 CAMS rows pass; 25 of 28 AWI rows pass. For all 84 rows, observed true-positive-area and reference-negative-area totals agree to floating precision: the three differences are **predicted-event assignments within fixed reference truth/denominator**, not an observed-event prevalence mismatch.

Source archives for the three failed rows, from the original forensics:
- AWI/2040/SSP245: `98f4b7930f795c49d77c6d3cbaf14262b8b5c9207a6e87906a9e1069f9b83895`
- AWI/2040/SSP585: `ea4dee973eebc68bfc17d362696ace09454413a67ca70ce31a93507f700c65a1`
- AWI/2050/SSP245: `8c67d9617ef20adafab8ecb83bc60f5b14cd97a272e333e8aa9fd9a59b34a7`

## What the evidence does and does not show

The fixed reference-event denominators and signs of the TP/FN and FP/TN deltas are consistent with a small set of different forecast-qualified event-days, but **do not establish the cause**. Potential causes to investigate include roundoff at fixed P95, checkpoint/frozen forecast dtype or source replay variation, or the older v5.46/v5.65 reconstruction pathway. These are hypotheses, not confirmed explanations.

The source baseline v5.65 obtains confusion cells algebraically from original recorded per-seed **Recall, Precision and observed true-event area**. The v5.68 audit instead directly recalculates 3-day qualified forecast masks from archived native daily arrays. A disagreement can reflect differences in the original recorded ratios or exported forecast arrays. It must be diagnosed against original exact seed-level source material, not silently fixed by rounding or increasing gate tolerances.

**Priority forensic sequence:** identify the precise differing pixels/days in each of the three AWI cases; compare original direct seed-level Recall/Precision from v5.46 with values reconstructed in v5.65; inspect whether a strict `>` P95 decision changes under float32/float64 handling; confirm source-checkpoint and prediction-archive identity; only then consider a scientifically justified rerun with all 84 rows matching exact original source definitions.

## Connection to the present manuscript

The new backward-Historical 1960–1979 source-verified experiments (v5.88/v5.90/v5.91–v5.97) are **separate** from this old future SSP 2040/2050 84-row source-reconstruction discrepancy. New v5.96 events also happened to produce 84 *distinct* event-category rows—this numerical equality does not mean old 84 SSP records were replayed.

The manuscript should avoid asserting that old SSP original weighted confusion was reproduced exactly (84/84), or that the newer Historical-only event findings prove future-SSP generalization. The historical results, original source fingerprints, and all 81 matching old SSP rows remain documented. No source gate is relaxed or bypassed.

## Reproducibility

- `scripts/audit_cmip6_v598_legacy_84row_three_awi_discrepancies.py`
- `tests/test_cmip6_v598_legacy_three_awi_discrepancies.py`
- `.github/workflows/e1-cmip6-v598-old-84row-discrepancy-forensics.yml`
- Output `v598_exact_three_AWI_source_discrepancies.csv` and `v598_legacy_84row_forensic_status_NOT_REPLAY_PASS.json`.
