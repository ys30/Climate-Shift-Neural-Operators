# E1 v6.30 — Archived 2060s SSP source metadata reconciliation and current research progress (2026-12-09)

## Actual work

- Source-only Python audit: `scripts/audit_cmip6_v630_reconcile_archived_source_gate.py`.
- Regression tests: `tests/test_cmip6_v630_reconcile_archived_source_gate.py`.
- CI: `.github/workflows/e1-cmip6-v630-archive-source-gate-reconciliation.yml`.
- The workflow downloads only the original archived v6.05 metadata/time-coordinate report (run [#47740436771](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47740436771)) and v6.29 no-read freeze manifest (run [#48353260293](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48353260293)), hashes both, and rejects changes to model identity, grid, Frozen offset, calibration gate or Historical/SSP overlap.

## Meaning of the results

**Two GCMs have complete 2060–2069 SSP245 and SSP585 time coordinates in the archived preflight**:

| Model member | Native grid | Frozen 8x8 coarse grid | 2060s SSP245 and SSP585 time metadata | Eligibility to claim prospective evaluation |
|---|---|---|---|---|
| CESM2 r10i1p1f1 gn | 192x288 | 24x36 | Both complete | BLOCKED |
| CNRM-CM6-1 r1i1p1f2 gr | 128x256 | 16x32 | Both complete | BLOCKED |
| ACCESS-CM2 r1i1p1f1 gn | 144x192 | not an approved frozen test | SSP585 2060s absent in archived source | BLOCKED |

CESM2 Historical and SSP share 2015-01-01; any later source concatenation requires deduplication. **No future SSP TAS bytes or target scores were opened by v6.30.** The old v6.05 metadata was already visible; a new CI pass merely validates consistency with the archived report.

## Gate result versus science result

The expected source gate is `v630_METADATA_READY_TWO_GCMS_BUT_FUTURE_SOURCE_ACCESS_BLOCKED`, with two timeline-ready members and **zero independently prospective-ready members**. No architecture-level generalization success/failure, SSP-era event Recall, climate change effect or causal model-smoothing claim is established by metadata-only evidence.

Prior authenticated Historical finding remains: with the 1960s-selected 0 K operating point, 1970–1979 retrospective CESM2 FNO minus Persistence event Recall was −11.5262 pp (95% same-year bootstrap [−13.9307, −7.8388]), and CNRM-CM6-1 was −13.7061 pp ([−15.5961, −11.1831]); both lower in all 10/10 years. See [v6.27 original-source report](E1_V627_FROZEN_1970S_EVENT_TRADEOFF_PAIRED_YEAR_RESULTS_2026-12-08.md). These are within-GCM retrospective estimates, not prospective 2060s results.

## Research phase status

1. **Complete:** Historical FNO training and verification, multi-lead, event detection and 1970s internal frozen policy retrospective with bootstrap.
2. **Complete:** 2060s paired SSP coordinate and grid metadata source checks for two new GCMs.
3. **Implemented:** v6.29 and v6.30 source-free blocking audits, with independent source-access evidence still required.
4. **Pending:** establish externally defensible noninspection attestation and authenticate exact future source bytes; only then proceed to future TAS evaluation under a separately frozen analysis manifest. The existing empty v6.01 candidate inventory is not populated by merely knowing calendar metadata.
5. **Still unresolved:** original older 84-row exact source cross-version equivalence remains 81/84.

**Operational interpretation:** A successful source-only CI is a successful audit, not a successful climate model experiment. Its evidence should remain in Methods/Provenance, not be promoted to Results about future climate prediction.
