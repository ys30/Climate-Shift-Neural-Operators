# E1 v6.05 — Source-locked CESM2/CNRM Historical–SSP timeline and native grid readiness

## Completed evidence feeding this stage

- Original [v6.03 consolidated metadata CI #47694075947](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47694075947): nine original GCM/experiment Zarr metadata sources, including original TAS array shapes, calendar declarations and native grids.
- Corrected [v6.04 native coordinate CI #47702157247](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47702157247): original daily coordinate chunks only, no future TAS chunks, all three original Historical coordinate streams readable.

## Findings confirmed by original preceding stages

| New source member | Historical coordinate range | SSP245 and SSP585 2060–2069 | Native daily TAS grid | History–future boundary |
|---|---|---|---|---|
| ACCESS-CM2 r1i1p1f1 gn | 1850-01-01–2014-12-31 | SSP245 yes; SSP585 **2201–2300 only** | 144×192 | no 2015 overlap |
| CESM2 r10i1p1f1 gn | 1850-01-01–2015-01-01 | both complete | 192×288 | **2015-01-01 appears in both Historical and SSP** |
| CNRM-CM6-1 r1i1p1f2 gr | 1850-01-01–2014-12-31 | both complete | 128×256 | no 2015 overlap |

The CESM2 extra 2015-01-01 coordinate does **not** imply contamination of original 1980–2004 Historical training or 2005–2014 checkpoint selection if those year blocks are strictly enforced. It DOES require an explicit no-duplicate-date policy for any Historical–SSP concatenation. Since new test years will be 2060–2069, the 2015 boundary is outside the test interval but is still relevant for constructing proper data pipelines.

## Source integrity gate

The v6.05 program joins original v6.03 and v6.04 archives with exact SHA256, GCM/member/grid and experiment identity. It checks TAS declared [time,lat,lon] arrays against the independently decoded original time coordinate lengths and requires the same native calendar and grid across the three experiments. It **cannot** validate array values, model skill, physical temperature consistency or real source access history.

**Checkpoint compatibility:** Original AWI, BCC and CAMS frozen FNO checkpoints were trained using their own Historical model-member spatial grids. CESM2 192×288 and CNRM-CM6-1 128×256 MUST NOT be assumed compatible with those checkpoints. A new within-GCM Historical model training/evaluation protocol is the scientifically safer next step. It must keep train years, checkpoint years and threshold fitting strictly separate from 2060s SSP outcomes.

## Expected formal status

The source-level temporal pair count is **two** (CESM2, CNRM); ACCESS remains source-time ineligible. The result is best labelled 'TIMELINE_READY_BUT_HISTORICAL_TAS_AND_MODEL_TRAINING_UNVERIFIED' rather than 'PROSPECTIVE_SSP_SKILL_VERIFIED'. A GitHub CI Success means the readiness gate software ran correctly, not that a model performed well.

Implementation: `scripts/audit_cmip6_v605_historical_ssp_split_grid_readiness.py`, tests `tests/test_cmip6_v605_historical_ssp_split_grid_readiness.py`, workflow `.github/workflows/e1-cmip6-v605-historical-ssp-native-readiness.yml`.

GitHub [v6.05 run #47740436771](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47740436771) **SUCCESS**. Original source join evidence artifact ID **16025661922**; real output verifies exactly two new paired SSP-time source candidates and the CESM2 2015-01-01 overlap. This is metadata/coordinate readiness only, **not** Historical TAS chunk validation or SSP predictive skill.

## Next research stage after this gate

Run a small, bounded **Historical TAS chunk quality pilot** (1980–2004 plus separately 2005–2014), verifying finite Kelvin, daily temporal alignment and source hash, with absolutely **no** 2060s SSP TAS array reads. Freeze predeclared native-grid architecture and inputs before modeling and consider an initial Persistence-only validation to establish data semantics. Only after that may original model training or a new SSP experiment begin.
