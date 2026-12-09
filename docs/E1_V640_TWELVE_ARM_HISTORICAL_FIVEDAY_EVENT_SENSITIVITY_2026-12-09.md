# E1 v6.40 — Actual twelve-arm five-day extreme-event sensitivity on 2005–2014 Historical (2026-12-09)

## Verified input versus pending results

Original v6.39 source-locked Historical-only training CI [#48383106380](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48383106380) **succeeded**, verifying twelve new source-authenticated trained checkpoints, all seed/epoch-arm identities, and checkpoint SHA256 fingerprints. The next five-day scoring experiment is implemented in `scripts/evaluate_cmip6_v640_multiseed_historical_fiveday.py`, with strict contract tests `tests/test_cmip6_v640_multiseed_historical_fiveday.py` and live [v6.40 GitHub Action #48384057086](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48384057086). Do not report a new numerical seed effect until CI/artifact analysis succeeds.

## Frozen study

| Dimension | Fixed protocol |
|---|---|
| Sources | CESM2 r10i1p1f1 gn and CNRM-CM6-1 r1i1p1f2 gr |
| Training | **1980–2004 Historical JJA**, 25 summers, unchanged |
| Evaluation | **2005–2014 Historical JJA**, ten *already-inspected* years per GCM |
| Models | 12 **new v6.39** checkpoints: 3 seeds (11,23,37) × 2 epoch budgets (2,6) × 2 GCMs |
| Grid | Fixed 8×8 pooled source grid: CESM2 24×36, CNRM 16×32 |
| Input / targets | 87 identical per-year forecast origins, 5 recursive target days per origin; Persistence repeats exactly the same origin field |
| Event rule | Original 1980–2004 train-only **monthly coarse-cell P95**, original threshold array SHA verified for each month; strict >P95 and ≥3 consecutive hot days within each launch |
| Offset | 0 K fixed *without selecting a better seed or epoch from this evaluation cohort* |
| Metrics | Pooled Recall, Precision, FPR by confusion counts, 10 per-year source rows per model arm, 5-day RMSE against same target |
| Inference scope | **Exploratory Historical training sensitivity**, not a blind or prospective out-of-distribution SSP test |

The v6.39 checkpoint file SHA256 and original v6.03/04/11/17 climate source and threshold manifests are validated before scoring. This workflow **does not open 1970s TAS**, which were used by the distinct v6.26 original Historical paper results, and does not read any ssp245/ssp585 future TAS.

## Why 2005–2014 first?

The immediate reviewer question is whether frozen model training seed and epoch budget alter five-day event-detection conclusions. Using all twelve **already trained** models on the previously inspected 2005–2014 Historical data tests this question without retroactively selecting a training configuration on the 1970s study's distinctive archived target cohort. The same 2005–2014 decade already served as v6.39 one-day RMSE diagnostics. **This is not fresh blind testing**: the study design, 0 K operating point and model architecture all have development history. Do not merge these data with 1970s v6.27 paired-year intervals.

The manuscript's original two-epoch seed11 **1970s** lower FNO Recall finding is not automatically replicated by any **2005–2014** result. There may also be substantial shifts in event prevalence and rates between decades due to distinct climate contexts.

## Completion gate

When original CI completes, its JSON and CSV outputs should contain exactly **12 GCM/seed/epoch arm summaries** and **120 GCM/seed/epoch/year results**, with per-arm checkpoint hashes and per-year original source TAS chunk SHA lists. Review each arm's FNO minus Persistence Recall **sign**, FPR, and lead-aggregated RMSE before adding any new manuscript quantitative result. No new per-seed CIs or cross-GCM population hypothesis tests are yet predeclared.

The older three-GCM SSP legacy 81/84 exact cross-version provenance mismatch is separate and still unresolved. Real independently prospective 2060s SSP evaluation remains blocked under v6.29/v6.30 source-access rules.

## Next step

1. Confirm v6.40 CI outcome; fix any code/shape/source errors without changing the frozen model or threshold protocol.
2. Reconcile all 120 original year-arm results and report GCM-specific **seed × epoch** effect distributions, without selecting a winning model from the evaluation target.
3. Only then decide whether a separately predeclared new Historical evaluation cohort would legitimately address robustness and forward chronology.
