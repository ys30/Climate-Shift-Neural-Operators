# E1 v6.13 — Complete Historical JJA training and decade-long Historical validation, new GCMs

## Source-verified prior evidence

The original [v6.12 FNO CI #47870930025](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47870930025) **SUCCEEDED** and produced two source-SHA-verified Historical-only FNO checkpoints (artifact 16081264561). They used one training summer (1980), one technical validation summer (2005), exactly two epochs and original native Historical TAS downsampled by 8×8. At this very small training scale, FNO was not better than Persistence.

| New GCM native source and coarse FNO grid | 2005 coarse Persistence RMSE K | 2005 coarse FNO RMSE K |
|---|---:|---:|
| CESM2 r10i1p1f1 gn, 192×288 → 24×36 | 1.83475 | 1.87268 |
| CNRM-CM6-1 r1i1p1f2 gr, 128×256 → 16×32 | 1.81309 | 1.84622 |

These are **descriptive pretraining pilot observations, not science evidence of model advantage**. Any SSP temperature fields remain unopened; Historical 2005 was already viewed. The [v6.11 RAM-bounded full 1980–2014 JJA QA #47867582252](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47867582252) also succeeded.

## v6.13 predeclared new experiment

New fixed first-iteration FNO training based on exactly **25 Historical JJA summers, 1980–2004**, each with 92 independent within-year day-to-day examples, giving 2,300 training next-day pairs per GCM. The separate **2005–2014** Historical interval contains **10 JJA summers, 920 within-year next-day pairs** per GCM. Never bridge adjacent years and never merge CESM2's original 2015 boundary record into the task.

**Hyperparameters are unchanged from v6.12 despite its FNO lagging Persistence:** seed 11; simple repository FNO2d residual network; width 8; Fourier modes 4×4; depth 2; exactly two training epochs; Adam learning rate 0.002; batch size 12. Keep the original coarse grids: CESM2 24×36; CNRM-CM6-1 16×32, both formed by exact fixed 8×8 averaging of original native Kelvin grid fields. Source-specific normalization uses **only 1980–2004 Historical input days**. Checkpoints are saved with training and validation provenance and SHA256.

Compute same-native-date and same-coarse-grid FNO and Persistence RMSE across 2005–2014 and per year. No validation-driven checkpoint selection is performed; there is one fixed final checkpoint per GCM. Every original Historical source native binary TAS chunk re-read for the 70 annual cohorts is checked against the immutable v6.11 raw-source compressed-chunk SHA list. Original temperature data is processed into smaller coarse grid arrays per summer rather than accumulating 35 high-resolution summers in memory.

## Research status and unavoidable caveats

1. This is a complete **JJA-only Historical** training/validation partition, not full-year training. The 8×8 spatial averaging changes the definition of heat extremes; it cannot support native-resolution heatwave detection, future 2060s SSP regional risk or P95 event results.
2. Historical validation is explicitly **not blind**: the 2005 summer and other validation-era summers were inspected in prior v6.06–v6.12 Persistence source pilots. Hyperparameters were frozen anyway, but any claim of untouched validation or final unbiased skill would be false.
3. Model validation uses only a one-day lead; no one-to-five-day recursive forecasts or event-run performance established.
4. Original SSP245/SSP585 future TAS targets are never opened by this workflow, and no future target tuning is allowed.
5. CESM2 and CNRM-CM6-1 native grids and source physics differ; apparent differences in absolute grid RMSE are not paired multi-GCM causal comparisons.

## Implementation

- `scripts/train_cmip6_v613_full_historical_jja_fixed_coarse_fno.py`
- `tests/test_cmip6_v613_full_historical_jja_fixed_coarse_fno.py`
- `.github/workflows/e1-cmip6-v613-full-historical-jja-coarse-fno.yml`
- [v6.13 GitHub CI #47878039126](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47878039126), queued when this protocol was committed. **No v6.13 training or validation RMSE is claimed before this original CI and artifact can be checked.**

After successful full-period training, the next source-qualified stage is to assess 2005–2014 per-year RMSE with paired-year uncertainty, while preserving the original forecast lead and coarse grid; then independently preregister and train native-resolution or explicitly justified alternate architectures for scientific extreme-event analysis.
