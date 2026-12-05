# E1 v5.77: True five-day FNO event-run fragmentation and P95 threshold distance

## Experimental status

The preceding [v5.76 independent 3-GCM source synthesis](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47438105126) **SUCCEEDED**. The older cross-version strict 84-row source equivalence **still FAILED (81/84)**.

This next experiment has been implemented but should **NOT** be cited as a new physical result until original-source CI produces inspected outputs. Track [AWI v5.77](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v577-awi-five-day-event-duration.yml) and [BCC/CAMS v5.77](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v577-bcc-cams-five-day-event-duration.yml) separately.

## Motivation

Across three independent GCMs, previous original frozen-FNO true five-day forecast diagnostics found an association between reduced temporal variation of predicted daily-mean TAS and poorer persistent hot-event detection, especially in BCC and CAMS. It is not yet established whether **run fragmentation**, **full run omission**, **hot-duration contraction**, **threshold-near misses**, or other errors dominate. The present study tests these distinctions directly from original native 87-day recursive forecast arrays.

## Immutable-source and sample design

- The native 91-day AWI, BCC and CAMS 2040/2050×SSP245/585 source archives, **original 18 frozen Historical-only checkpoints per GCM**, original Historical normalization and monthly local P95, 87 shared June 6–August 31 verification targets.
- The five-day forecast uses native simulated TAS exactly **five days before target**, with frozen one-step FNO applied five times **without teacher forcing**; Persistence uses the same origin-day TAS. A *three-day event duration* is not the same as a *three-day prediction lead*.
- Three original frozen FNO seeds (11/22/33) each for 1× and 4×, plus Persistence; 28 source rows per GCM, 84 rows overall only once all three independent GCM source jobs pass.
- Original source-array lag exact identity and 24 original one-step frozen-FNO prediction checks with maximum numerical mismatch 0.001 K per GCM; source SHA256 recorded per case.
- Independent GCM sample **n=3**. Year–SSP combinations, seeds, native pixels and consecutive days are correlated, not independent climate-model replicates.

## Predeclared event-run diagnostics

Define a raw hot day using original train-only Historical monthly cell-local P95 and native simulated daily mean TAS. For each **native pixel** separately, define contiguous hot runs over the same 87 target days. All runs are **window censored** at June 6/August 31; no linkage to days outside the common target support.

For a **true hot run lasting at least three days**, evaluate the five-day forecast **restricted to the interior of that exact run**. This strict overlap diagnostic does not reward a forecast event that occurs only before or after the true event. With cosine-latitude weighting, output:

1. Fraction of original true runs with **no predicted hot day** anywhere inside.
2. Fraction of true runs with **at least one predicted non-hot gap** (run fragmentation / incomplete hot overlap).
3. Fraction of true runs containing **at least one predicted contiguous three-day hot sequence within the true run**.
4. Fraction of true runs predicted hot on **every** true-run day.
5. Native area-weighted mean duration of independently qualifying (≥3-day) true and predicted runs, including their respective counts.

The source definition permits a three-day forecast run extending outside the true event to be counted in the normal original *event-day Recall* but not in the strict interior-run match. **Keep these metrics distinct.** A forecast run may also detect an event that does not overlap any true event; false alarm metrics from the original confusion matrix must therefore be retained.

## Predeclared P95-margin diagnostics

Group each native true TAS daily target by its distance from the cell/month Historical P95 (K):

- positive `(0,1]` K;
- positive `(1,2]` K;
- positive `(2,+∞)` K;
- negative `[-1,0]` K.

Within each bin compute area-weighted proportion of forecast temperatures landing on the **wrong side** of the same fixed P95 threshold, as well as signed forecast error, and target-bin area fraction. These bins are fixed **before** observing the diagnostic results. Do not tune them to maximize observed FNO/Persistence separation. If any required source bin is empty, the analysis must fail closed and revisit the design transparently.

## Scientific quality and scope limits

- Compare **same native target dates, source origin, original P95, and original event minimum duration**; no future SSP training, no post-hoc operating threshold optimization, and no teacher forcing.
- Original full-summer strict source-equivalence audit **81/84 remains failed** independently of successful later frozen-source replay.
- The new metrics can demonstrate **patterns compatible with event fragmentation or threshold crossing**, but observational model errors do **not causally attribute** event miss to an individual mechanism. Demonstrating causality would require predeclared counterfactual transformations or independently tested interventions, with an untouched held-out climate model/year.
- Do not claim a three-GCM v5.77 finding until both original AWI and BCC/CAMS CI jobs pass, their source archives are inspected, and joint descriptive summaries are independently checked.

## Reproducibility

- [Native source experiment](../scripts/analyze_cmip6_v577_event_run_threshold_distance.py)
- [Boundary/fragmentation synthetic tests](../tests/test_cmip6_v577_event_run_threshold_distance.py)
- [AWI frozen original source workflow](../.github/workflows/e1-cmip6-v577-awi-five-day-event-duration.yml)
- [BCC/CAMS frozen original source workflow](../.github/workflows/e1-cmip6-v577-bcc-cams-five-day-event-duration.yml)
