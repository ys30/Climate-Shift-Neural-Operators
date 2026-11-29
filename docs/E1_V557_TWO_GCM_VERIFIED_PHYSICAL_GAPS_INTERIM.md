# E1 v5.57 — Verified two-GCM source-frozen within-event cold gaps (interim)

This document records **only** verified physical forecast run-gap outcomes from AWI v5.53 ([successful run 46217927662](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46217927662), [archived data](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46217927662/artifacts/15292083032)) and BCC v5.54 ([successful run 46220082678](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46220082678), [archived data](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46220082678/artifacts/15294247583)). **CAMS v5.55 is not yet accepted** and this is NOT the planned v5.56 independent three-GCM audit.

All numerical contrasts below are **FNO 1× minus Persistence, in percentage points**, with 4 repeated year×SSP evaluations *per GCM*. They arise from independently rederived native same-pixel daily-mean TAS forecast/true P95 exceedance masks under the original Historical-only frozen model/checkpoint definitions. Each successful run independently reverified all 28 source persistence/FNO 1×/4× seed arms against the original matching-robust episode records and original Historical-only monthly-local threshold reference.

| Independent GCM | Year/SSP | Strict qualifying-run split excess (pp) | Physical within-true-run forecast-cold-gap excess (pp) | ±1-day relaxed candidate multiplicity contrast (pp) |
|---|---|---:|---:|---:|
| AWI-CM-1-1-MR | 2040/SSP245 | +2.218 | +6.557 | −2.183 |
| AWI-CM-1-1-MR | 2040/SSP585 | +1.994 | +7.791 | −2.400 |
| AWI-CM-1-1-MR | 2050/SSP245 | +3.183 | +7.926 | −3.314 |
| AWI-CM-1-1-MR | 2050/SSP585 | +2.844 | +6.949 | −1.651 |
| BCC-CSM2-MR | 2040/SSP245 | +8.121 | +15.998 | +4.344 |
| BCC-CSM2-MR | 2040/SSP585 | +7.231 | +14.998 | +3.110 |
| BCC-CSM2-MR | 2050/SSP245 | +3.040 | +10.593 | −6.542 |
| BCC-CSM2-MR | 2050/SSP585 | +3.192 | +12.968 | −1.053 |

## Interpretation

1. The strict matching-invariant physical split of a true qualifying hot episode into multiple qualifying forecast runs is higher in standard FNO than Persistence for **8/8 correlated model–year–SSP cases across these TWO independently simulated climate models**.
2. The within-true-episode cold-gap fraction is also higher for standard FNO in **8/8 correlated cases**; this metric can include sub-3-day forecast-hot fragments and is a distinct, more direct temporal-interruption diagnostic.
3. Candidate multi-link counts with ±1 day shift are a **graph construction metric, NOT a physical forecast segmentation measure**. The BCC relaxed candidate contrast changes sign across year–SSP cases (2 positive / 2 negative), and the AWI contrasts are negative in all four, despite the strictly physical split and gap contrasts staying positive. Therefore apparent reversal in candidate 'fragmentation' does not erase actual forecast-cold interruptions.
4. These two members are independently simulated climate-model sources, but their four time/scenario evaluations, grid cells and neural seeds remain correlated. No GCM population inference, statistical p-values or causal architecture conclusions are justified.
5. No result in this interim note proves spatial connected heatwave-system tracking, observed weather extremes or tasmax skill; the source data concern simulated daily-mean TAS and same-pixel runs.

## Further work

Reproduce CAMS independently using source-verified v5.48 [successful run 46208969647](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46208969647) prior to accepting any v5.55 cold-gap values, then run v5.56 full three-GCM immutable-input audit. If CAMS precision reproduction disagrees, document the discrepancy rather than relaxing the original source gate. This interim result should not be cited as an accepted three-GCM physical-episode effect.
