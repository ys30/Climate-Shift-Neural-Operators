# E1 v6.25 — Frozen FPR-budget FNO offset policy using 1960s Historical only

## Original source evidence

The original [v6.24 1960s-only frozen FNO P95 offset experiment #48112015067](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112015067) **SUCCEEDED**, original artifact **16189004404**. It read source SHA256-authenticated Historical TAS from **1960–1969 only** for CESM2 and CNRM-CM6-1, reused v6.13 trained frozen FNO and original 1980–2004 train-only monthly P95 archived in v6.17, and calculated five previously fixed forecast offsets [−1, −0.5, 0, +0.5, +1] K with 87 overlapping five-day forecast starts per year. 1970–1979 remained unforecast and unevaluated, and future SSP TAS values were not touched.

### Original 1960s event operating points (pooled 10 years)

| GCM | FNO shift | Recall | Precision | FPR |
|---|---:|---:|---:|---:|
| CESM2 | −1 K | 5.56% | 16.12% | 0.21% |
| CESM2 | −0.5 K | 12.12% | 12.88% | 0.60% |
| CESM2 | **0 K** | **24.96%** | 8.10% | **2.06%** |
| CESM2 | +0.5 K | 39.67% | 3.81% | 7.29% |
| CESM2 | +1 K | 50.83% | 1.99% | 18.28% |
| CNRM-CM6-1 | −1 K | 5.25% | 22.46% | 0.16% |
| CNRM-CM6-1 | −0.5 K | 12.71% | 21.79% | 0.40% |
| CNRM-CM6-1 | **0 K** | **29.48%** | 15.80% | **1.37%** |
| CNRM-CM6-1 | +0.5 K | 46.06% | 6.71% | 5.60% |
| CNRM-CM6-1 | +1 K | 58.64% | 3.12% | 15.92% |

Unchanged same-period Persistence reference: CESM2 Recall **34.30%**, Precision **10.06%**, FPR **2.23%**; CNRM Recall **42.26%**, Precision **14.91%**, FPR **2.11%**.

## Source-locked v6.25 calibration policy

- Use **only** the original verified v6.24 JSON of two GCMs × ten **1960–1969** summers × five original fixed offsets. Require every original integer TP/FP/FN/TN to sum to the expected coarse-grid forecast cells, reproduce all printed rates, and ensure unchanged Historical truth and Persistence counts across offsets.
- For each GCM, **set the FPR budget to pooled 1960s Persistence FPR**. Candidate FNO forecast-only offsets `[-1,-0.5,0,+0.5,+1] K` are feasible if their own pooled 1960s FPR is **no larger** than this same-period Persistence FPR.
- **Among feasible offsets, maximize pooled 1960s FNO Recall**. Tie-break first by smallest absolute Kelvin correction, then lower numerical Kelvin correction. If no feasible offset, report `no_feasible_offset`, with no fabricated fallback. Do **not** scan an additional continuous offset or select based on 2005–2014 previously inspected results.
- Repeat the identical rule on ten **leave-one-calendar-year-out** samples drawn exclusively from the 1960s. Report whether each omitted year changes the selected offset, without examining 1970s FNO predictions.
- Freeze the selected policy as an original-source immutable JSON artifact. **No temperature sources or FNO checkpoints reopened** in this stage, zero 1970s TAS reads, zero SSP TAS reads, no P95 refit and no new model training.
- This policy is **retrospectively defined following previous Historical offset investigations**; even the later 1970s untouched-for-offset-selection internal assessment is not a fully prospective preregistered test. Both 1960s and 1970s precede model training (1980–2004), potentially making temporal calibration transfer nonstationary. A five-offset feasibility result does not rule out other nonuniform detectors, future climates, or alternate thresholds.

## Implementation

- `scripts/select_cmip6_v625_1960s_only_frozen_FPR_budget_offset.py`
- `tests/test_cmip6_v625_1960s_only_frozen_FPR_budget_offset.py`
- `.github/workflows/e1-cmip6-v625-frozen-1960s-only-offset-policy.yml`
- [Original CI #48112541235](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112541235), queued when protocol was first committed. **Do not claim source-verified selected offsets or LOYO stability until this run succeeds and its original artifact is inspected.**
