# E1 v5.95 — Real three-GCM Historical P95 event-margin diagnostic: verified results

**GitHub Actions SUCCESS:** [#47607686219](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47607686219). Exact artifact: `e1-v595-three-real-GCM-fixed-original-Historical-P95-event-margin-diagnostic-NOT-tuned`.

## Identical original prediction sources and fixed definition

AWI, BCC, CAMS real 1970–1979 Historical daily source (10 independent, disjoint 87-target-day June–August summers in each GCM); original Historical-only 1980–2004 monthly-local daily-mean TAS P95; original frozen FNO4× seed 11/22/33; one scalar offset per seed, fitted using 1960–1969 only; native lead = 5 days, with **no teacher forcing** between target and source. Duration-qualified event days belong to each grid cell's **≥3-day** run of TAS above its own original monthly P95. The native threshold, coordinates and models have not been tuned or changed.

The v5.95 audit partitions **observed TAS minus local P95**, not predicted TAS margin, into fixed predeclared Kelvin intervals `(-∞,-2), [-2,-1), [-1,-0.5), [-0.5,0), [0,0.5), [0.5,1), [1,2), [2,+∞)`. Each bin contains source-day-gridpoint pairs from the original actual native field. All area-weighted TP/FP/FN/TN totals in every one of the 210 original (GCM, model, seed, year) records reconstitute the v5.92 annual archive. The CI explicitly confirms exactly **168 aggregate** and **1,680 annual** binned results. No threshold fitting or operating-point selection was performed on 1970s truth.

## Hot event prevalence by observed positive margin

The following percentages are shares of all true **qualified ≥3-day hot event-days**, area weighted, within a given GCM's original 1970s holdout. These fractions are fixed across all FNO seeds/models because truth and P95 are the same.

| GCM | True event-days 0–0.5 K above P95 | 0.5–1 K | 1–2 K | >2 K | Total within 1 K |
|---|---:|---:|---:|---:|---:|
| AWI | 31.2% | 26.2% | 30.4% | 12.2% | **57.4%** |
| BCC | 38.6% | 21.3% | 21.3% | 18.8% | **59.9%** |
| CAMS | 24.3% | 22.1% | 28.3% | 25.4% | **46.4%** |

Thus many observed qualified event-days lie close to the native P95 threshold, but **not all** of them: 40%–54% lie more than 1 K above P95.

## Within-true-event event-day recall: original FNO4× vs 1960s-adjusted FNO4×

Within each observed positive-margin bin, compute TP/(TP+FN) on the same duration-qualified true-event days, averaged over the original three FNO seeds. Values are **descriptive**, not GCM-population statistical tests.

| GCM | True margin above fixed P95 | Original frozen FNO Recall | 1960s-adjusted FNO Recall |
|---|---|---:|---:|
| AWI | 0–0.5 K | 22.84% | **14.37%** |
| AWI | 0.5–1 K | 24.60% | **16.32%** |
| AWI | 1–2 K | 28.75% | **20.03%** |
| AWI | >2 K | 32.60% | **22.79%** |
| BCC | 0–0.5 K | 31.40% | **29.33%** |
| BCC | 0.5–1 K | 21.69% | **20.74%** |
| BCC | 1–2 K | 13.52% | **12.92%** |
| BCC | >2 K | 5.29% | **5.07%** |
| CAMS | 0–0.5 K | 7.06% | **5.86%** |
| CAMS | 0.5–1 K | 7.88% | **6.77%** |
| CAMS | 1–2 K | 7.10% | **5.78%** |
| CAMS | >2 K | 7.34% | **6.42%** |

Original source records show corrected-vs-raw true-event TP decreases in **all four positive-margin bins** within each GCM. The reduced Recall is therefore **not confined solely to targets at the P95 decision threshold**. In contrast, negative-margin and many non-qualified warm-day bins show fewer false positives after correction, consistent with the simultaneous reduction of FPR found in v5.94.

## Mechanistic cautions and revised manuscript positioning

1. **Truth-stratified** margin bins are not a deployable forecasting decision rule: true future target TAS is unavailable at prediction time. This is a **post hoc error diagnostic**, not an implementable risk score.
2. The three models differ substantially: AWI raw FNO Recall rises from 22.84% near the threshold to 32.60% for >2 K hot days; **BCC falls to 5.29%** for >2 K hot days; CAMS stays near 7%. This pattern suggests that a universal near-threshold explanation is insufficient; model-specific multiday persistence, bias, dynamics and distribution shift may contribute. These possibilities remain hypotheses rather than identified causes.
3. A lower area-weighted FPR and lower event-day Recall can represent an operating-point change; neither implies that predictive probabilities are calibrated, nor that scalar bias correction invariably worsens CSI. In v5.94, BCC CSI **improved** relative to its own original FNO even though it remained worse than Persistence.
4. Single-threshold stratification cannot disentangle temporal-run breaks from amplitude-only errors. A deeper analysis should distinguish (a) predicted hot days with wrong amplitude, (b) broken three-day runs, and (c) displaced event timing, preserving original annual and GCM identities.
5. Original neural model training occurred **1980–2004**, checkpoint selection **2005–2014**, scalar fitting **1960–1969**, evaluation **1970–1979**. These earlier Historical periods are a retrospective diagnostic, not prospective SSP generalization.
6. The older original 84-row cross-version replay remains **81/84** exact matches, so full old-version source equivalence has not been proven.

## Reproducibility

- CI: [successful v5.95 #47607686219](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47607686219)
- Script: `scripts/diagnose_cmip6_v595_three_gcm_fixed_p95_margins.py`
- Predeclared protocol: `docs/E1_V595_FIXED_HISTORICAL_P95_EVENT_MARGIN_DIAGNOSTIC_PROTOCOL_2026-12-05.md`
- Artifact: `v595_168_native_margin_model_band_records.csv`, `v595_1680_native_margin_yearwise_confusion_records.csv`, `v595_three_GCM_fixed_P95_margin_audit_manifest.json`
- Original 1970s yearwise source confusion: [v5.92 #47604077600](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600).
