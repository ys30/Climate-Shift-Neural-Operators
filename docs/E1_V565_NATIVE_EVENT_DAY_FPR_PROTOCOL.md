# E1 v5.65 — Recover source-frozen weighted TP / FP / FN / TN and true three-day event-day false-positive rates

**Original source-only reconstruction** (no new FNO training or forward calls): v5.34, v5.35, v5.36 success artifacts retain **observed and mean predicted 3-day qualifying event-day area weights** under original local Historical monthly P95; v5.46, v5.47, v5.48 success artifacts retain **each seed's original 3-day event-day Recall and Precision**. Original v5.45 (AWI), v5.51 (BCC) and v5.16 (CAMS) Historical-only NPZs contain the authoritative native-grid latitude coordinate and native longitude dimension. These original input artifacts are re-downloaded and provenance-gated, not guessed or inferred from manuscript summaries.

For each GCM/year/SSP and each of seven original Persistence/FNO1×/FNO4× source arm+seed forecasts, compute an **area-weighted** confusion matrix against exactly the original 3-day run-qualified event-day truth:
- `P = observed_event_day_area_weight` from original 3-day duration sensitivity.
- `TP = P × original per-seed event_day_recall`.
- `predicted_positive = TP / original per-seed event_day_precision` (reject zero/undefined precision).
- `FP = predicted_positive − TP`; `FN = P − TP`.
- `native weighted total = 91 days × original native longitude count × sum_lat cos(latitude)`.
- `N = total − P`; `TN = N − FP`; **FPR = FP / N**, NOT `1 − Precision`. **False discovery rate = FP / predicted_positive**.
- Validate TP + FN = P, FP + TN = N, predicted event-day share within [0,1], FP/TN nonnegative and original FNO three-seed mean predicted positive area identical to independently archived v5.34–36 predicted event-day area (within source floating tolerance).

The statistical comparison unit is the **GCM** (AWI, BCC, CAMS): four related 2040/2050 × SSP245/SSP585 target conditions per GCM and original Historical-frozen three seed arms each for FNO1× and 4×. 84 original source records, 54 SHA frozen checkpoints; report case-level FNO4×−1× FPR, Recall, Precision, predicted event prevalence, and three within-GCM descriptive four-condition mean/min/max contrasts. Do not calculate independent-sample p-values or CI from the 12 correlated cases. Native simulated daily mean TAS and three-day qualified event masks are *not* observational daily tasmax or every ≥P95 day.

**Potential caveat to check**: Historical NPZ source files might use field/coordinate shapes that differ. If any source denominator or positive count is not verifiable, fail the job closed rather than substitute guessed grid dimensions or infer FPR from Precision alone. This source-integrity requirement takes priority over showing a numerical FPR.
