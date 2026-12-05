# E1 v5.77 original frozen source event-run results / v5.78 joint source-audit protocol

**Independent GCM source jobs: SUCCESS** — [AWI #47470467435](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467435) and [BCC/CAMS #47470467451](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467451). The repaired [unit-test run #47470467471](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47470467471) also succeeded. Original source Artifacts are AWI **15914157375**, BCC **15913031131**, CAMS **15912812012**, each containing 28 original five-day condition/seed rows and an original immutable-source provenance manifest. All **24 source one-day original frozen FNO checkpoint replay checks per GCM** passed the fixed **0.001 K** tolerance (maximum observed difference 3.0517578125×10⁻⁵ K).

An **additional** independently triggered three-source aggregation and SHA check is defined in [v5.78 CI](../.github/workflows/e1-cmip6-v578-three-gcm-event-run-joint-audit.yml). Do not claim that additional CI succeeded before checking its actual outcome. The older v5.65↔v5.68 strict 84-row source equivalence remains **81/84 FAILED**.

## Registered question and exact estimands

All original Historical-only frozen one-day FNO 1× and 4× models with three seeds are run autoregressively (no future teacher forcing) at a **true five-day forecast lead** in each of three independent CMIP6 GCM members. All models predict identical native **87 target days June 6–August 31**, four **correlated** 2040/2050×SSP245/585 conditions per GCM. Original training-only cell/month Historical P95 defines a hot day; a reference event run consists of at least three consecutive hot days at a native grid cell. All runs are explicitly **censored to this 87-day evaluation window**.

Two separate run-level estimands must not be confused:

1. **Fully omitted event:** a true qualifying run with **zero** predicted hot days anywhere inside its reference-run dates.
2. **Interior 3-day retention:** a true qualifying run with at least **one three-day continuous sequence of predicted hot days inside the same reference-run dates**.

A third statistic **any forecast gap inside the true run** measures imperfect coverage, **not necessarily fragmentation** (it also flags a forecast that simply starts late or ends early). This limitation prevents incorrectly describing all gap runs as model-generated breakup. Normal original event-day Recall/FPR are kept separately.

All event run fractions are weighted by original native latitude cosine, then averaged across original FNO seeds within each correlated case, then across four cases within a single GCM.

## CI-backed numerical results: original archived source means

**Table 1.** Reference event runs completely omitted by the true lead-5 forecast, versus strict interior retention of ≥3 forecast hot days (percent of source-weighted qualifying true runs).

| GCM | Model | True event fully missed (%) | True event with interior ≥3-day forecast hot streak (%) | Any gap in true run (%) |
|---|---|---:|---:|---:|
| AWI | Persistence | 32.05 | 36.19 | 94.26 |
| AWI | FNO 4× | 35.09 | 40.10 | 81.15 |
| BCC | Persistence | 31.09 | 38.12 | 92.81 |
| BCC | FNO 4× | 52.62 | 27.96 | 90.38 |
| CAMS | Persistence | 39.05 | 23.37 | 95.43 |
| CAMS | FNO 4× | 56.07 | 21.89 | 90.90 |

A **true event fully missed** and **event with a single internal gap** are distinct. AWI FNO4× improves strict interior 3-day retention (+3.91 percentage points), but entirely omits somewhat more true runs than Persistence (+3.04 pp). BCC FNO4× fully omits far more true runs (+21.53 pp) and retains fewer interior ≥3-day streaks (−10.16 pp). CAMS similarly has more fully omitted true runs (+17.02 pp) and worse interior 3-day retention (−1.48 pp).

**Important:** the fractions are not mutually exclusive complements, nor do the `any gap` fractions represent unique one-day breakup events. Outcomes outside reference event interiors and false alarms are captured separately in the original event-day FPR.

**Table 2.** Wrong-side-of-P95 forecasts conditioned on exact true temperature distance from the original Historical threshold (percent of corresponding source-area-day bin).

| GCM | Model | True (0,1] K above P95 | True (1,2] K above P95 | True >2 K above P95 | True [−1,0] K below P95 |
|---|---|---:|---:|---:|---:|
| AWI | Persistence | 63.79 | 55.14 | 47.15 | 27.53 |
| AWI | FNO 4× | 61.25 | 54.17 | 46.13 | 32.85 |
| BCC | Persistence | 52.09 | 47.96 | 45.73 | 17.87 |
| BCC | FNO 4× | 60.64 | 65.32 | 67.66 | 31.11 |
| CAMS | Persistence | 71.82 | 64.19 | 63.21 | 20.67 |
| CAMS | FNO 4× | 78.43 | 74.12 | 71.03 | 17.58 |

In BCC and CAMS, the frozen FNO 4× systematically has **greater false-negative hot classifications** than Persistence at all three positive threshold-distance bands, including **well above P95 (>2 K)**. This suggests that losses are **not restricted to borderline temperatures near P95**. The original source-specific previous diagnostic also found more negative true-hot-day temperature bias and lower temporal variability for these FNO 4× forecasts. These remain **associations**, not a causal attribution to damping.

In AWI, FNO4× has modestly fewer misses across the three positive threshold bands but more false-hot classification just below threshold; consistent with its slightly better Recall and materially higher FPR. BCC's near-negative threshold bin also has more false-hot classification, showing that a model can miss more true hot events yet simultaneously produce more false alarms near the threshold: the two error directions are not mutually exclusive.

### Findings robust to source structure versus overclaims

- **Supported:** the three original source jobs passed independently, and original frozen model native-date forecast source conditions were verified. FNO 4× hot event omission and interior-run retention differ materially between AWI/BCC/CAMS at a true five-day lead, with strong missed run burden in BCC and CAMS. P95-margin wrong-side classification differences persist even for truly hot temperatures more than 2 K above P95.
- **Not supported:** event discontinuities cause the full loss of event Recall; changes in forecast amplitude **causally** produce missed events; 12 correlated year–SSP conditions constitute n=12 independent GCMs; source strict equivalence is fixed (still 81/84 FAILED); or the independent v5.78 aggregation has passed without its final run result.
- **Additional limitation:** true-event runs touching the common evaluation window boundary are truncated, and predictions outside the true-event interior are not used in the strict run-match test; average lengths from separately predicted and reference episodes are not evidence of matched event-duration contraction.

## Next design

For causal mechanism evaluation, store native original true/forecast TAS **full daily arrays** and run a **predeclared counterfactual** altering only one forecast property at a time (e.g., mean bias, per-pixel temporal variance) using **untouched held-out GCM/year evaluation**. Such postprocessing is **not** part of v5.77 and must never be tuned and evaluated on the same future SSP cases without disclosure.

## Reproduction

- [Original source event-duration and threshold-distance code](../scripts/analyze_cmip6_v577_event_run_threshold_distance.py).
- [v5.78 three-source independent original artifact audit](../scripts/synthesize_cmip6_v578_three_gcm_event_runs.py).
- [v5.78 GitHub Actions](../.github/workflows/e1-cmip6-v578-three-gcm-event-run-joint-audit.yml).
