# E1 v5.68 — Independent v5.46 original source metric comparison for three AWI source differences

**Original old direct event-day metrics checked; scientific provenance issue not resolved.** The v5.46 original 28-arm AWI frozen-model archive and the v5.68 direct native 372-row source/seed CSV were compared at the same native 0 K operating point. This comparison does **not** use any v5.65 reconstructed TP/FP/FN/TN values and therefore independently identifies whether the older original metrics recorded the difference.

## Frozen original data

- Archived **v5.46 AWI original frozen evaluation**: [GitHub Actions run #46176510328](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46176510328), artifact **15275947475**, file `e1_cmip6_v546_AWI_matching_robustness.json`. The original experiment flags `original_three_day_event_day_metrics_reproduced=true`; it records each seed's original `three_day_event_day_recall` and `three_day_event_day_precision` separately from alternative event-*matching* policies.
- **v5.68 AWI native frozen daily predictions**: source run #46744129282, used in [independent 372-row direct-native exploratory run #46774366850](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46774366850), artifact **15555207262**.
- Same original AWI source model; same four 2040/2050×SSP245/SSP585 cases; seven persistence or FNO model arms per case; all **28** identities match. Both evaluations classify native cell-local event-day cases using the original three-consecutive-day criterion; original historical percentile reference preserved.

## Original v5.46 versus native v5.68: differences

Differences below are **v5.68 direct minus v5.46 original**, not percentage-point values.

| Source / arm | v5.46 original Recall | v5.68 direct Recall | Δ Recall | v5.46 original Precision | v5.68 direct Precision | Δ Precision |
|---|---:|---:|---:|---:|---:|---:|
| 2040 SSP245 FNO 4× seed 11 | 0.8187959950053325 | 0.8186214894677211 | −0.0001745055376114 | 0.7539355507461609 | 0.7539565896493409 | +0.0000210389031799 |
| 2040 SSP585 FNO 1× seed 33 | 0.7455528179123091 | 0.7455528179123091 | 0 | 0.7784927824205140 | 0.7785743928340895 | +0.0000816104135755 |
| 2050 SSP245 FNO 1× seed 33 | 0.7515892434890539 | 0.7515892434890539 | 0 | 0.8000648193155528 | 0.8003650833451857 | +0.0003002640296329 |

The other 25/28 original AWI arm/seed metrics match direct v5.68 at a strict absolute tolerance of `1e-10` for both Recall and Precision. **There are exactly three anomalous identities**, which are the same three identities previously flagged in the v5.65 reconstructed native weighted confusion audit. This demonstrates the discrepancies are **not created solely by the v5.65 reconstructed confusion algebra**; they are already present in older original source event-day metrics.

The new cross-check alone cannot determine whether the difference arises from CPU/PyTorch version, kernel numerical pathway, Historical original inference, source input, or an unrecorded original execution condition. Original unrounded kelvin forecasts for v5.46 are not present in the supplied original archive. Read-only [single-float32-ULP threshold counterfactual](E1_V568_AWI_ONE_ULP_P95_BOUNDARY_FORENSICS_2026-12-01.md) exactly reproduces the event-day area differences and provides a sufficient mechanism, **not evidence of the actual historical numeric forecast value**.

## Reproducible source-only audit

The [standalone pure-Python comparison script](../scripts/audit_cmip6_v568_against_original_v546_awi_seed_metrics.py) requires the original v5.46 JSON and v5.68 372-row CSV. It refuses extra/missing original arms, source run substitution, nonfinite metrics, and unexpected mismatch identities. Its [GitHub Actions workflow](../.github/workflows/e1-cmip6-v568-awi-original-v546-source-metric-audit.yml) downloads both **successful archived experiments**, recalculates all 28 comparisons, and publishes exact differences with source fingerprints.

This diagnostic **does not** turn the 81/84 stricter v5.65↔v5.68 source equality audit into a PASS; the 372-row direct-native analysis remains separately reproducible but exploratory, with only **3 independent GCMs**.

## Updated manuscript language

> Comparing archived original v5.46 AWI per-seed Recall and Precision directly with source-native v5.68 forecasts reproduced the same three anomalous identities previously found in the v5.65 reconstructed confusion comparison (25/28 agreement; all 28 original arms present). The mismatch is therefore not attributable solely to the v5.65 reconstruction. A single ULP perturbation at a forecast value equal to Historical P95 is sufficient to reproduce each original weighted confusion difference. However, the original v5.46 daily kelvin predictions were not retained in the available archive, preventing a definitive attribution of the historical inference discrepancy. The exact 84-row original source equivalence gate remains failed (81/84 matching records).

**Avoid:** “Resolved original forecasts,” “84/84 pass,” “corrected scientific data,” or “validated numerical cause.” The result is a stronger **historical metric provenance localization**.
