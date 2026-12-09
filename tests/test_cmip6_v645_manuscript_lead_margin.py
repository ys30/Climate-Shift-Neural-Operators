"""Guard only verified v6.44/v6.45 lead and P95 margin numbers in manuscript."""
from pathlib import Path
P=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md")
HEADING="## Supplementary Results: forecast lead and P95-margin event omission (v6.44–v6.45)"
def test_original_primary_and_separate_lead_supplement():
    d=P.read_text(encoding="utf-8")
    assert d.count(HEADING)==1
    main=d.split("## 3. Results",1)[1].split("## Supplementary Results:",1)[0]
    assert "−11.5262" in main and "−13.7061" in main
    s=d.split(HEADING,1)[1].split("## 5. Conclusions",1)[0]
    for x in ("600","60/60","all 60","2005–2014","1970s primary cohort",
              "three consecutive","overlapping","year-paired",
              "does **not** prove","causal smoothing","No 1970s assessment TAS",
              "48386880675","48387602325"):
        assert x in s
def test_lead_and_margin_ranges_grounded_in_ci():
    s=P.read_text(encoding="utf-8").split(HEADING,1)[1].split("## 5. Conclusions",1)[0]
    for x in ("−26.32 to −17.21","−26.04 to −18.41",
              "−17.99 to −9.64","−17.09 to −11.08",
              "−22.36 to −13.41","−20.43 to −12.74",
              "53.95%–65.66%","60.05%–68.81%",
              "62.05%–65.79%","61.57%–68.84%"):
        assert x in s
