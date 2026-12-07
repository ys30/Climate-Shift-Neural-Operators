# E1 v6.12 — First real new-GCM Historical-only FNO training smoke

## Verified prerequisite

The full memory-bounded original [v6.11 70-cohort JJA source QC #47867582252](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47867582252) **SUCCEEDED**; all 1980–2014 summer native tas fields for the two source GCM members were checked for finite and broad plausible Kelvin values. This establishes source readiness for JJA, not FNO skill or full-year readiness.

## Strict fixed training experiment

| Parameter | Predeclared value |
|---|---|
| GCMs | CESM2 r10i1p1f1 gn; CNRM-CM6-1 r1i1p1f2 gr |
| True original Historical native grids | CESM2 192×288; CNRM 128×256 |
| Coarse-grid training pilot | 24×36 and 16×32 respectively, **8×8 native-cell average pooling** |
| Training period | ONLY 1980-06-01 through 1980-08-31 next-day targets, including September 1 for last lead |
| Independent Historical technical validation | ONLY 2005 JJA, no 2005 gradients or normalization fit |
| Model | Existing repository `climate_shift.models.FNO2d`, one-day residual model x + FNO(x) |
| Model settings | Seed 11; width 8; modes 4×4; depth 2; exactly 2 epochs; learning rate 0.002; batch 12 |
| Normalization | Mean and standard deviation computed exclusively from 1980 Historical input days |
| Comparator | Same-grid and same-date 2005 one-day Persistence |
| Checkpoints | One immutable `.pt` source-identified checkpoint per GCM, SHA256 in manifest |
| Data read contract | Original `historical` TAS chunks only; 1980 and 2005 raw chunk SHA256 must match original v6.11 rows |

The model predicts coarse-grid **one-day TAS field** from the previous coarse-grid TAS field; this is a genuine small FNO training smoke, not a heatwave event forecast and not the full native-grid FNO planned for the paper. Average-pooling changes spatial resolution and extreme-temperature characterization; results should be interpreted only as a code/data/optimization feasibility diagnostic. The training and validation years are disjoint, and model parameters and exactly two epochs are fixed in advance; there is no checkpoint selection or hyperparameter tuning on 2005 or any SSP outcomes.

## Gating and caveats

The source contract requires original v6.03 metadata, original v6.04 time coordinates, and v6.11 complete 70-cohort Historical JJA manifest. It checks source calendar, grid, member identity and each selected actual compressed TAS chunk's SHA256 before the model receives any temperature data.

No SSP245/SSP585 `tas` chunks may be opened; no 2060–2069 SSP forecast target evaluated. No P95 has been fitted and no climate-shift generalization, causal statement or multi-GCM population inference is supported. This is **NOT** 1980–2004 full training, 2005–2014 full validation, native-resolution fitting, or a final manuscript performance number. The old AWI/BCC/CAMS FNO checkpoints are not reused here.

Implementation: `scripts/train_cmip6_v612_new_gcm_historical_coarse_fno_smoke.py`, `tests/test_cmip6_v612_new_gcm_historical_coarse_fno_smoke.py`, and `.github/workflows/e1-cmip6-v612-new-gcm-Historical-only-FNO-smoke.yml`.

Original CI [#47870930025](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47870930025) queued when this protocol was authored. Do not report FNO validation RMSE or success until the original workflow and its result artifact have been independently verified.

After the technical smoke passes, the next substantive experiment should predeclare a proper 1980–2004 training / 2005–2014 validation model-selection design, decide whether to train on native JJA grids or an explicitly justified common coarse grid, and freeze training-only normalization and heat threshold handling **before** any new source SSP target array is viewed.
