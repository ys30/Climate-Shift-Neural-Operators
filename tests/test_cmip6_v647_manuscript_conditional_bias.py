"""v6.47 manuscript guard for source-verified conditional event-temperature results."""
from pathlib import Path
P=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md")
HEAD="## Supplementary Results: conditional event-day temperature bias and P95 exceedance margins (v6.47)"
def main_and_supp():
    txt=P.read_text(encoding="utf-8")
    assert txt.count(HEAD)==1
    return txt.split("## 3. Results",1)[1].split("## Supplementary Results:",1)[0],txt.split(HEAD,1)[1].split("## 5. Conclusions",1)[0]
def test_primary_results_unchanged_and_new_cohort_distinct():
    main,s=main_and_supp()
    assert "−11.5262" in main and "−13.7061" in main
    for phrase in ("2005–2014","1970s","source-audited","600 source","truth-qualified",
      "fixed P95","overlap","causal","48393811220","48394039140"):
        assert phrase.lower() in s.lower()
def test_science_values_and_provenance_limited():
    _,s=main_and_supp()
    for v in ("−1.264 to −1.117","−1.428 to −1.294","−0.892",
      "−1.035","+0.834","+0.770","−0.430 to −0.283",
      "−0.658 to −0.524","−1.208","−1.330",
      "−2.18 to −1.99","−2.23 to −1.98",
      "do **not** establish","No 1970s original assessment TAS or future SSP target TAS"):
        assert v in s
