# E1 v5.67 — Three-GCM true event-day Recall–false-positive-rate operating point figures

Source: successful immutable original native-grid event-day [v5.65 weighted TP/FP/FN/TN/FPR run #46237399588](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588). Contains original source-checked 84 Persistence, frozen FNO1× and frozen FNO4× arm/seed records, 12 correlated GCM×year×SSP condition pairs and original non-event-day denominator derived from 91 native summer days and original Historical latitude cos weights.

**Two figures**, zero new training, fitting or forecast:
1. Original FNO1× and FNO4× absolute **weighted TPR versus FPR** pairs connected by arrows. Outline marker=1×, filled=4×. Marker shape encodes one of the four correlated 2040/2050×SSP245/585 conditions, color indicates one of 3 independently simulated GCM members. X-axis genuine original three-day event-day FPR=FP/(FP+TN), not 1−Precision; y-axis original three-day event-day TPR/Recall.
2. Signed fourfold-weight detection gain ΔRecall versus FPR cost ΔFPR (percentage points). Four correlated condition markers per GCM, larger X is descriptive within-GCM mean. Do not draw inferential CIs or binomial p-values.

The original source mask is the native-grid simulated daily-mean TAS ≥3 consecutive-day historical month-local P95 event mask. It does not imply raw ≥P95 daily heat detection, observed tasmax, operational weather warnings, regional spatial heatwave tracking or causal generalization across all Fourier neural operators. Independent GCM unit n=3; 12 scenario conditions are correlated. Preserve evidence provenance, native 91-day fixed windows and original three-seed weighting.
