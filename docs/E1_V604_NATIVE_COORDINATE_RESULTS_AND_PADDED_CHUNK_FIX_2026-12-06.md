# E1 v6.04 — Verified native time coverage and right-edge Zarr padding diagnosis

The original [v6.04 source-locked native time-coordinate CI #47695982595](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47695982595) succeeded; its original artifact ID is 16008368726. It opened only native time-coordinate chunks, no temperature values.

| Native GCM candidate | Original Historical | SSP245 | SSP585 | Both 2060–2069 SSPs complete? |
|---|---|---|---|---|
| ACCESS-CM2 r1i1p1f1 gn | blocked on final Zarr time-chunk length | 2015-01-01–2100-12-31 | **2201-01-01–2300-12-31** | **No** |
| CESM2 r10i1p1f1 gn | 1850-01-01–2015-01-01 (noleap) | 2015-01-01–2101-01-01 | 2015-01-01–2101-01-01 | **Yes** |
| CNRM-CM6-1 r1i1p1f2 gr | blocked on final Zarr time-chunk length | 2015-01-01–2100-12-31 | 2015-01-01–2100-12-31 | **Yes** |

**Critical interpretation:** ACCESS SSP585 actual coordinate values are 2201–2300, so the selected source member cannot provide a paired 2060s evaluation. Do not alter original calendar metadata or transplant time axes. Different ACCESS members remain separately unverified.

## Native Historical time-chunk padding fix

Original ACCESS and CNRM historical Zarr metadata report logical array length 60,265 and time chunk size 30,133. Zarr v2 may encode the final physical time chunk at its full size (30,133 elements), including the unused right-edge slot. The original decoder wrongly required final decoded length to equal the logical remainder (30,132). The revised decoder allows either logical length or the declared full chunk length **only for the final chunk**, discards only the unused trailing element, and still demands contiguous native dates, finite coordinate values and exact yearly lengths. A malformed short nonfinal chunk is rejected.

- Source fix: [commit 19bc284](https://github.com/ys30/Climate-Shift-Neural-Operators/commit/19bc2845199a1dfe2d3c9dc3356d9dd4b291f1cb).
- Regression tests: [commit 2c28998](https://github.com/ys30/Climate-Shift-Neural-Operators/commit/2c289981e56d97870302fded5926d2ec9a81c9d3).
- Correction CI: [#47702157247](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/47702157247), pending verification at note publication. Do not claim corrected Historical dates verified until it succeeds.

**Scope:** This is source-data calendar qualification only. It does not prove native TAS chunk validity, independent SSP target blindness, model checkpoint compatibility, new FNO training or SSP forecast skill. Original cross-version 81/84 strict replay remains unresolved.
