# E1 v6.29 — Source-free prospective SSP gate implementation (9 Dec 2026)

## Purpose

Turn the v6.28 manuscript-level future-test plan into executable guardrails that **cannot silently treat previously inspected future SSP data as fresh validation**. The guard is not a climate simulation, source-access authorization, or evidence of prospective generalization.

## Files

- `scripts/freeze_cmip6_v629_prospective_ssp_gate.py`: deterministic metadata-only protocol record and SHA256 references.
- `tests/test_cmip6_v629_prospective_ssp_gate.py`: assert the blocked status, locked 2060–2069 scenarios and fixed Historical operating policy; verify that a nonempty candidate inventory cannot automatically authorize reading projected temperature.
- `.github/workflows/e1-cmip6-v629-prospective-no-read-freeze.yml`: CI tests and uploads a manifest indicating **blocked**, without installing climate-array dependencies or accessing SSP temperatures.
- Input inventory `data/metadata/v601_new_SSP_untouched_source_candidates.json`: zero verified candidate entries as of this freeze.

## Explicit policy recorded in CI output

New GCMs: **CESM2 r10i1p1f1 gn** and **CNRM-CM6-1 r1i1p1f2 gr**. Frozen fixed 1980–2004 Historical-trained v6.13 coarse FNO, 8×8 pooling to 24×36 and 16×32 respectively. Frozen 1980–2004 monthly coarse P95; >=3 consecutive exceedance days in common five-day recursive windows, 87 launches per JJA summer. Compare against same-origin same-lead Persistence at the original 1960s-selected 0 K FNO offset for both GCMs. Candidate future target: 2060–2069 inclusive, SSP245 and SSP585. Primary goal: within-GCM future versus retrospective Historical *difference in FNO-minus-Persistence Recall*, including complementary FPR, Precision, CSI, event omission and lead-specific RMSE. No future outcome may select calibration, offset, architecture, checkpoint or metric.

**Important:** This is a predeclared research intention, not a complete executable prospective test. For 2060s target access a separate acceptance must establish an original consistent native source/member/variant, calendar/season boundaries, genuine target noninspection, checkpoint compatibility, finite missingness, lead-in days, historical versus future base-rate interpretation and source SHA provenance. The already-inspected 1970s Historical source does not become a blind comparator. Additional recalibration or a different P95 policy requires an explicit separately labeled protocol before outcome access.

## Status and scientific meaning

Until independently source-verified 2060s SSP245 and SSP585 paired datasets for these GCM members can be entered into an audited inventory, the correct output is:

`BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE`

The CI success, if it occurs, only proves that the **blocking guard itself passes**. It is not a successful SSP evaluation. No new projected TAS grid has been opened in the v6.29 guard, no model inference run, and no new climate generalization result established. If the candidate inventory becomes nonempty, this version raises an error, forcing an explicit new source-audit workflow rather than auto-approving a dataset.

Historical results continue to be supported by original [v6.26 CI #48112916699](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48112916699) and [v6.27 CI #48113724766](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48113724766). Older three-GCM 84-row equivalence is still 81/84, not verified. The user-facing manuscript remains a working draft.
