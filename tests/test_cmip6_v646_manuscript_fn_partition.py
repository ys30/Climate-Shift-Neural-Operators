"""v6.46 source-verified false negative categories and paper claim safeguards."""
from pathlib import Path
P=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md")
HEADER="## Supplementary Results: direct separation of local-threshold and streak-continuity event misses (v6.46)"
def sec():
    s=P.read_text(encoding="utf-8")
    assert s.count(HEADER)==1
    return s.split(HEADER,1)[1].split("## 5. Conclusions",1)[0]

def test_distinct_original_1970s_and_new_2005_2014():
    s=sec()
    for x in ("1970s primary evidence","2005–2014","600 per-lead",
              "exhaustively and disjointly","forecast/event-mask behavior",
              "not percentages of all weather days","no models were trained"):
        assert x in s.lower() if x=="no models were trained" else x in s

def test_verified_real_numerators_and_proportions():
    s=sec()
    for x in ("91.41%–92.52%","7.48%–8.59%",
              "92.73%–93.52%","6.48%–7.27%",
              "131,417","121,025","10,392",
              "65,046","60,832","4,214",
              "48388303538","48388731798"):
        assert x in s

def test_no_unjustified_causal_mechanism():
    s=sec()
    assert "does not establish that physical or neural-network smoothing causes this bias" in s
    main=P.read_text(encoding="utf-8").split("## 3. Results",1)[1].split("## Supplementary Results:",1)[0]
    assert "−11.5262" in main and "−13.7061" in main
