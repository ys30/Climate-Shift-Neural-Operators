# E1 v5.94 — Incremental effect of 1960s-only scalar-bias adjustment

**Source-verified SUCCESS:** [GitHub Actions #47606634224](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47606634224). Original immutable v5.92 annual 1970–1979 contingency [run #47604077600](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47604077600).

## Crucial decomposition

v5.92 contrasted each original and corrected FNO against Persistence. v5.94 instead directly compares **the same original frozen FNO4× seed and the same untouched 1970s target years**, before and after applying its one additive scalar fixed from 1960–1969 alone. Each GCM uses fixed seeds 11, 22, 33, no retuning or refitting. For each original GCM, resample *paired entire years* 2,000 times, keeping matched raw/corrected seed identity and scoring 87 summer target dates per sampled year.

This isolates the **incremental effect of adding the pre-fitted scalar offset** in the fixed retrospective evaluation, NOT a randomized treatment effect or a causal climate response.

## Source-backed corrected FNO minus original uncorrected FNO

| GCM | RMSE Δ K, lower better | ≥3-day qualified event Recall Δ pp, higher better | Event FPR Δ pp, lower better | Event CSI Δ pp, higher better |
|---|---:|---:|---:|---:|
| AWI | **−0.0574** [−0.0730, −0.0435] | **−8.66** [−9.94, −6.23] | **−1.60** [−2.02, −1.22] | −0.54 [−1.32, +0.42] |
| BCC | **−0.0466** [−0.0515, −0.0417] | **−1.17** [−2.12, −0.07] | **−0.89** [−1.02, −0.77] | **+0.42** [+0.17, +0.63] |
| CAMS | −0.0060 [−0.0118, +0.0016] | **−1.14** [−1.72, −0.45] | **−0.26** [−0.32, −0.19] | −0.28 [−0.54, +0.02] |

Brackets indicate exploratory within-GCM 95% percentile intervals from 2,000 paired-year bootstrap draws. No population-wide significance or future SSP generalization claims. Percentage-point increments are multiplied by 100 from original fractional metrics. As always, **crossing zero does not establish equivalence**.

## Corrected interpretation for the paper

- Bias adjustment lowers 1970s retrospective five-day RMSE **point estimates in all three GCMs**. Its paired-year RMSE difference interval excludes zero for AWI/BCC but crosses zero for CAMS.
- The incremental scalar adjustment **lowers qualified ≥3-day event Recall in all three GCMs**; within-GCM exploratory intervals are below zero.
- The same bias adjustment also reduces **false-positive rate** in all three GCMs; reduced recall and reduced FPR together indicate an operating-point shift, not necessarily a strictly worse event classifier.
- **CSI responses are heterogeneous:** AWI and CAMS have slightly negative point changes, with intervals crossing zero; BCC CSI **improves** versus uncorrected FNO with a positive exploratory interval.
- **Crucial distinction:** Even though BCC correction incrementally improves its own FNO CSI, its corrected FNO CSI is still below the native Persistence CSI. Comparing corrected FNO vs Persistence is **not equivalent** to measuring the correction's own incremental effect.
- The central scientific interpretation should focus on **calibration/decision-threshold tradeoffs between mean temperature error and persistent-event detection**, not the scientifically incorrect claim that simple bias correction always reduces CSI.

## Scope, provenance and next work

Original neural-model training: 1980–2004 Historical; original checkpoint selection: 2005–2014. Fitted one-scalar offset: 1960–1969. Untouched retrospective Historical evaluation: 1970–1979. Model members: AWI, BCC, CAMS with distinct original native grid/calendar. All source snapshots trace to original SHA-verified CI artifacts.

Original earlier cross-version 84-row replay still only 81/84 exact. This is not an independent future SSP test. Paired-year intervals are exploratory, and correlated climate years may violate idealized independent-year bootstrap assumptions.

Suggested next checks: fixed-threshold-in-normalized-standardized-space calibration-vs-event metrics, precision–recall tradeoff across thresholds **on fitting data only**, uncertainty of the model-vs-Persistence interaction across more genuinely independent GCM members, and a genuinely prospective predeclared climate-shift validation.
