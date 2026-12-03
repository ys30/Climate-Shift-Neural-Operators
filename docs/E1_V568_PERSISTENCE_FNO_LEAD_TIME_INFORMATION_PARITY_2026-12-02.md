# E1 v5.68 — Source-level lead-time and information-parity audit

**Scope:** Same-source, one-native-day ahead predictor comparisons for Persistence versus Historical-frozen FNO. This is a source-reader and model-output provenance audit, **not** a proof that we can issue a warning three days in advance and **not** a pass of cross-version 84-row equivalence (still 81/84).

## Data and evaluation time alignment

| Source GCM | Original reader | Frozen FNO evaluation | Persistence construction | Target |
|---|---|---|---|---|
| AWI | [`read_awi_91`](../scripts/evaluate_cmip6_v524_awi_contiguous_summer.py), original source lines 27–79 | [`predict(..., X)`](../scripts/evaluate_cmip6_v524_awi_contiguous_summer.py), lines 81–93 | [native source exporter](../scripts/export_cmip6_v568_awi_cams_native_daily_tas.py) stores `X[:,0]` as Persistence (line 108) | `Y[:,0]`, plus one native day |
| BCC | [`read_bcc_91`](../scripts/evaluate_cmip6_v523_bcc_contiguous_summer.py), lines 27–74 | [`predict(..., X)`](../scripts/evaluate_cmip6_v523_bcc_contiguous_summer.py), lines 76–88 | [native exporter](../scripts/export_cmip6_v568_bcc_native_daily_tas.py) stores `X[:,0]` (line 65) | `Y[:,0]`, plus one native day |
| CAMS | [`real_future_91`](../scripts/evaluate_cmip6_v520_cams_contiguous_summer.py), lines 89–149 | [`fixed_prediction(..., X)`](../scripts/evaluate_cmip6_v520_cams_contiguous_summer.py), lines 151–165 | [native exporter](../scripts/export_cmip6_v568_awi_cams_native_daily_tas.py) stores `X[:,0]` (line 108) | `Y[:,0]`, plus one native day |

Each reader explicitly pairs native source day with **the next daily mean TAS target**, and verifies adjacent time indices `j=i+1`. For AWI/BCC, `fields[:-1,None]` and `fields[1:,None]` give `X` and `Y`; for CAMS, `region[:-1,None]` and `region[1:,None]`. The FNO predicts the same target from `X` and frozen training parameters; Persistence outputs `X` unchanged. Both evaluate 91 dates from **June 2 through August 31**, on each original source grid, using identical fixed Historical monthly-local P95 and 3-day event definitions.

Importantly, **3 consecutive days** refers to the qualifying event duration in a *retrospective series of one-day-ahead forecasts*. It does not mean the model predicts a 3-day trajectory from June 1, issues a 3-day-ahead alert, or has been evaluated under real-time future weather availability constraints. The series uses observed/simulated *preceding source day* TAS at each successive day. A forecaster producing a 3-day forecast on day (t) would need separate multi-step rollout and validation.

## Direct frozen-array lag equivalence test

The [new no-retraining audit script](../scripts/audit_cmip6_v568_one_day_information_parity.py) and its [dedicated CI](../.github/workflows/e1-cmip6-v568-one-day-information-parity.yml) restore **all original AWI/BCC/CAMS exporter runs**. For each of the 12 original source windows it checks:

1. 91 source-aligned target days and 92 original bounded source/target daily fields, verified by the original calendar reader and the original output's month labels.
2. **Exact array identity** `persistence_TAS_K[1:] == reference_TAS_K[:-1]` at each internal native cell. The first reference target is June 2; its June 1 source day is not separately stored as `reference_TAS_K[-1]`, so only the 90 internal adjacent pairs can be asserted from the archived arrays.
3. Six original FNO forecast seed-arm tensors have the same source GCM, native geometry, time targets and finite TAS values as Persistence and reference.
4. The full GCM/2040–2050/SSP245–585 grid and immutable NPZ SHA-256 fingerprints are recorded, without modifying source predictions.

These tests establish exact lag within each source window if/when the workflow passes, **not equal predictive capability**: FNO carries parameters trained on Historical climate data while Persistence has no learned parameters. Both share the same single-day test-time TAS information, but training information and model complexity differ.

## Fair interpretation of baseline results

At 0 K, the previously [CI-reproduced descriptive baseline comparison](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47036284405) (artifact 15684699105) found the one-day Persistence reference to have larger event-day Recall and smaller FPR than FNO 4× in each of the **three independent GCM members**. This is stronger than a Recall-only contrast, but the finding is **conditional on the particular one-day input, trained checkpoints and event-day metric**. It does not imply Persistence is universally better than neural operators, nor that the comparison tests autonomous long-range forecasts.

## Essential caveats

- Strict original source equivalence remains **81/84**, NOT 84/84.
- Analysis remains **native simulated daily mean TAS**, not real observed conditions or operational heat-health alerts.
- Each GCM has four correlated future-condition evaluations; there are only **3 independent GCM sources**.
- Event-day masks are evaluated retrospectively using predictions at every adjacent one-day step. Multi-day warning skill, real-time data latency, or lead times beyond one day have **not been established**.
- Historical-only threshold calibration and operational choice of an alert policy have **not** been run.

**Manuscript recommendation:** refer to the method as **“a same-information-day one-step-ahead hindcast baseline comparison, with a retrospective ≥3-day event-day verification”**, not “three-day-ahead hot-episode forecast superiority.”
