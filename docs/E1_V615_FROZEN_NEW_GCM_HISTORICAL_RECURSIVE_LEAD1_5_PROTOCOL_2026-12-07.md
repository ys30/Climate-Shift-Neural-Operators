# E1 v6.15 — Frozen new-GCM Historical recursive lead 1–5 predeclared evaluation

## Verified evidence through v6.14

Original v6.13 CI #47878039126 succeeded with CESM2 and CNRM-CM6-1 new FNO2d checkpoints trained on native-source **1980–2004 Historical JJA**, downsampled by fixed 8×8 spatial averaging, and evaluated on 2005–2014 Historical JJA. One-day same-grid FNO RMSE was 1.6908 K versus Persistence 1.7932 K for CESM2, and 1.6776 K versus 1.7503 K for CNRM-CM6-1. These were ten-year fixed model predictions, not blinded SSP results.

[v6.14 original paired-year uncertainty CI #47887213697](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47887213697) **SUCCESS**, artifact 16090797570, SHA-validates the original two v6.13 checkpoints and produces per-GCM 10,000 paired calendar-year bootstrap intervals. CESM2 relative one-day RMSE reduction: 5.71% (95% paired-year CI 4.89%–6.50%); CNRM: 4.15% (3.85%–4.41%). Historical 2005 was previously examined, and these intervals do not model interyear temporal dependence or future climate-shift uncertainty.

## v6.15 exact source/model/forecast protocol

- **Freeze original v6.13 FNO checkpoints, architecture, normalization and seed** for both GCMs; verify each original PyTorch .pt file's SHA256 using the exact archived v6.13 manifest and v6.14 source audit before inference.
- Read only two original GCM members' **2005–2014 Historical** JJA TAS. Re-authenticate each individual native Historical compressed chunk against original v6.11 source SHA per year, before exact 8×8 original grid mean pooling.
- For **every year independently**, use exactly **87 June 1–August 26 initialization dates**. Each has *one shared origin field* for all forecasting leads 1, 2, 3, 4 and 5, and the exact calendar-day targets **June 1 + lead through August 26 + lead**; at lead 5 these are June 6–August 31. This common-launch protocol prevents a shifting origin set across lead times.
- FNO performs each successive lead by recursively feeding **its own previous predictions** to the same frozen model. There is **no teacher forcing** with original intermediate target temperatures. Persistence retains the same unaltered original input for each lead. Both models are scored against **the exact same native-calendar day targets and the same 8×8 pooled grid**.
- Original output: 2 GCMs × 10 Historical years × 5 leads = **100 per-GCM/year/lead performance rows**, with RMSE/MAE for FNO and Persistence, explicit original source hashes, and no new model training. The 87 launches within a year and global grid pixels do not constitute 87 independent GCM samples.
- Zero SSP245/SSP585 original TAS chunk reads. No 2060–2069 temperature data, model selection, recalibration, heat P95 fitting or future outcome inspection in this experiment.

## Interpretation

The result can describe how a **fixed, Historical-trained, coarse-grid FNO** compares with same-input Persistence as recursive lead increases. It cannot establish native-resolution heatwave risk, prospective 2060–2069 SSP generalization, blind validation, or a general independent-GCM effect. The 2005–2014 Historical period was already inspected for earlier technical studies; any apparent lead 5 difference is **descriptive until proper year-paired uncertainty** and does not justify changing the frozen architecture or evaluation windows. Neither SSP245 nor SSP585 future TAS temperatures may be opened before an independent preregistered future scenario test.

Implementation: `scripts/evaluate_cmip6_v615_frozen_historical_recursive_leads.py`; `tests/test_cmip6_v615_frozen_historical_recursive_leads.py`; `.github/workflows/e1-cmip6-v615-frozen-Historical-recursive-leads.yml`.

[Original v6.15 CI #47891892361](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47891892361) was queued at documentation creation. Do not claim lead-2 through lead-5 RMSE until this actual source-verified CI and its results artifact complete.
