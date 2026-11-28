# E1 v5.43 — Three independently simulated GCM original-frozen matched-episode audit

This is an auditable 3-GCM **native-grid single-pixel episode** diagnostic from three already successful, separately sourced original frozen runs:
- AWI v5.40: Actions run 46123378926
- BCC v5.41: Actions run 46167917947
- CAMS v5.42: Actions run 46169026651

Before accepting results, require each GCM source to confirm original 18 Historical-only checkpoint hashes, no SSP fitting, and exact archived three-day **event-day** Recall/Precision reproduction. For 2040 and 2050 SSP245/585, require 4 cells × (1 Persistence + 3 frozen FNO 1× seeds + 3 frozen FNO 4× seeds) = 28 rows per GCM, 84 original seeded episode rows overall. The independent climate-model replication unit is GCM (n=3), not pixels, years, pathways, seeds or the 12 GCM–year–SSP cells.

Extract per-cell 3-seed FNO means (do not create a pseudo-ensemble model or an averaged forecast episode) and compare to each GCM's native Persistence using episode Recall and Precision, predicted fragmentation rate and signed episode duration/onset bias. Episode Recall and Precision are area-weighted matched distinct maximal ≥3-day same-pixel daily-mean TAS P95 runs. One-to-one greedy maximum positive same-pixel temporal overlap, with no tolerance, predeclared by AWI v5.40. Report unmatched cases, source counts and undefined rates. Report mean signed/absolute duration bias *only among interior one-to-one matched episodes*; any event touching day 1 or 91 is excluded from duration and onset bias. Duration bias has selection bias since completely missed episodes cannot be assigned a signed duration error.

The 12 contrasts are descriptive and repeated within three GCMs. Explicitly count exceptions. Do not convert descriptive direction counts into p-values or claim general heatwave-object, daily tasmax, observed exposure, or independent climate projections.
