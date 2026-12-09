# E1 v6.47 — Conditional temperature bias and P95 exceedance margins on truth-qualified hot-event days (2026-12-09)

## Scientific objective

The original v6.46 2005–2014 Historical source checks established that **approximately 91–94% of FNO qualified-event false-negative day/cell units** fell in the class where forecast temperature was not strictly above the local training-only monthly P95 on that same target day; only the remainder were locally above threshold but lacked a continuous 3-day predicted run. v6.47 tests the **magnitude and sign** of FNO/Persistence temperature errors conditioned on **truth-qualified three-day event days** and separates target-day misses that are locally below P95 from misses caused by discontinuous hot forecasts. This is descriptive, not proof that the FNO has a physical smoothing mechanism or universal systematic cold bias.

## Executable source-locked experiment

Code: `scripts/evaluate_cmip6_v647_conditional_event_temperature_bias.py`, `tests/test_cmip6_v647_conditional_event_temperature_bias.py`, and [real v6.47 CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48393503128).

The original v6.03/04/11 source manifest, original v6.17 1980–2004 Historical train-only P95, original 12 v6.39 model checkpoints and v6.40 120-row annual confusion/MSE summaries are re-authenticated. The study is limited to **2005–2014 Historical**, already inspected. No model fitting, no original 1970–1979 TAS, no future SSP TAS, no retuning. Two GCMs × three fixed seeds × two epoch budgets × ten summers × five leads = **600** original arm/lead/year rows.

Within each of the five lead days, the source computes conditional sums on four **truth-qualified-event day/cell** groups: (i) all truth event-positive units, (ii) FNO event-mask FNs, (iii) FNO FN with same-day prediction ≤ P95, (iv) FNO FN with same-day prediction > P95 but event-run length ≤2. For each it stores count, FNO signed forecast error, Persistence signed forecast error, reference temperature margin relative to training-only P95, FNO and Persistence prediction margins relative to P95, and FNO squared error. Conditional means must be computed **only by sum/count**, not an unweighted mean of annual conditional means. The FN group sums must equal the two disjoint FN type sums. Separate sums are provided for four *observed* true-event margin classes [0,0.5), [0.5,1), [1,2), [2,∞) K.

The strongest source-replay gate loads the fully authenticated [v6.46 600-lead source artifact](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48388303538) and checks **all preexisting source FNO/Persistence confusion, threshold-margin and RMSE fields match identically for each row**, in addition to v6.40 full-year totals and unchanged native chunk hashes. No new quantitative conclusion is authorized if this fails.

## Conditional-summary and uncertainty analysis

Code `scripts/audit_cmip6_v647_conditional_bias.py`, tests `tests/test_cmip6_v647_conditional_bias_source_audit.py`, and [source replay CI](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/workflows/e1-cmip6-v647-conditional-bias-source-audit.yml). It revalidates the original 600-row class counts, exact conditional FN and P95 margin sum partition, and computes **12 models × four categories = 48 arm summaries; 12 × five leads × four categories = 240 lead summaries; and 12 × four event-temperature margin bins × four conditioned temperature metrics = 192 intensity summaries**, with 10,000 calendar-year paired bootstrap draws per source GCM.

The bootstrap draws the **same year index** across all seed/epoch/lead arms *within* a source GCM, preserving pairing; it does not model interannual serial dependence, spatial coupling, repeated overlapping forecasts or GCM population effects. Undefined rare-category samples are explicitly counted and excluded; >10% undefined resamples cause an error.

## Interpretive boundary

The main v6.26/v6.27 Historical-primary cohort is **1970–1979** and keeps its own original seed/epoch and uncertainty calculations. v6.47 follows up previously inspected **2005–2014 Historical** validation years and cannot be pooled with the original 1970s. Conditional differences based on the target-class label are valid **descriptive error diagnostics**, not a treatment effect of a model architecture or evidence of a forward-chronological blind SSP test.

**At workflow submission, no v6.47 numerical bias values have yet been independently checked; this record is a frozen experimental protocol, not a result.** After both CIs pass, report the actual source-derived conditional FNO error and P95 prediction-margin ranges and only then add a separate manuscript Supplementary Results subsection. Next design question: whether a predeclared alternative warning policy can mitigate missed events while respecting a scientifically justified FPR budget; selecting an offset on these previously inspected source years would be retrospective tuning, not independent validation.
