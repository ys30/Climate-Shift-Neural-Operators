# E1 v6.36 — Evidence-cohort separation audit of the working manuscript (9 December 2026)

## Verified prerequisites

- [v6.33 original v6.26/v6.27 statistical JSON replay](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48368279528): **success**.
- [v6.34 original Historical supplementary CSV/Markdown export](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48369505105): **success**, with a downloadable run artifact containing the numerical tables.
- [v6.35 manuscript historical-section evidence guard](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/48372929040): **success**.

These successful results authenticate archived statistics and manuscript claims, **not** a source-byte replay of original TAS arrays or prospective SSP skill.

## Identified publication risk and correction

The 2 December working manuscript retained an AWI/BCC/CAMS future-projection headline and Abstract, despite adding newer CESM2/CNRM-CM6-1 Historical results after Conclusions. Treating these as one combined five-GCM or common-horizon sample would be invalid.

| Design element | Original AWI / BCC / CAMS study | Later CESM2 / CNRM study |
|---|---|---|
| Source period | Inspected 2040/2050 SSP245/SSP585 projection outputs | 1960s offset calibration, 1970s Historical assessment |
| FNO | Historical checkpoints with standard vs 4× tail weighting | Separate fixed v6.13 two-epoch Historical FNO checkpoints |
| Spatial grid | Original native source grid | Fixed 8×8 pooled grid (24×36; 16×32) |
| Forecast time | One-day forecast stitched into a 91-day retrospective event series | Five-day recursive trajectories, 87 overlapping launch windows/year |
| Event denominator | Native-cell cosine-latitude-weighted event area | Unweighted coarse-grid forecast-day/cell confusion |
| Statistical claim | Correlated exploratory source-year-SSP comparisons, 81/84 older cross-version match | 10 paired Historical calendar years per GCM; 10k bootstrap |
| Independence | Targets inspected retrospectively, not a newly blind SSP test | Prior Historical quality-control inspections, assessment predates training years |
| Interpretation | Exploratory projection-scenario analysis | Retrospective within-source Historical transfer check |

**Neither cohort may be pooled** to claim a five-GCM population result, a prospective 2060s generalization test, or a common metric level/horizon.

## Changes committed to working manuscript

1. **Evidence gate:** explicitly labels both source cohorts, both non-blind designs, and the unresolved 81/84 source cross-version discrepancy.
2. **Abstract:** adds a separately flagged Historical evidence sentence with the 11.53 / 13.71 percentage-point Recall deficits, not presented as an SSP result.
3. **Methods §2.8:** describes the distinct source, grid, forecast horizon, calibration chronology, event denominator and strict no-pooling condition.
4. **Conclusions:** includes separately framed Historical result and avoids conflating estimated magnitude with SSP-shift effects.
5. **Formatting:** fixes two source Markdown escaped newline separators that previously rendered as literal `\\n\\n`.
6. **Regression checks:** `tests/test_cmip6_v636_manuscript_cross_cohort_consistency.py` and `.github/workflows/e1-cmip6-v636-manuscript-cross-cohort-claims.yml` enforce explicit claims, chronology, limitations, legacy 81/84 and prior manuscript historical-section tests.

## Remaining publication blockers

- **The working draft is still NOT submitted** and still presents the exploratory AWI/BCC/CAMS future results as its principal experimental cohort. Editors/reviewers may prefer that the source-verified Historical CESM2/CNRM result become the principal paper and the 2040/2050 exploration move to a separate exploratory supplement.
- Genuine independent **2060s SSP245/SSP585 original TAS test** is blocked by access-history and source authorization; its time coordinates alone have been validated.
- Original old 84-record cross-version equivalence remains **81/84**.
- Some previous sections include extra exploratory subsections and older technical-provenance wording requiring editorial pruning; journal formatting and citation metadata are not yet final.
- Historical paired-year CIs do not account for across-year serial correlation or infer a GCM population.

**Do not claim manuscript publication readiness solely because text-level evidence consistency CI passes.**
