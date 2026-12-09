"""v6.48 immutable source-derived Figure 2/3 caption and numeric scope guard."""
from pathlib import Path
PATH=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md")
HEADING="## Supplementary Results: editorial figures and lead-dependent event-day underprediction (v6.48)"

def test_frozen_lead_biases_and_figures():
    manuscript=PATH.read_text(encoding="utf-8")
    assert manuscript.count(HEADING)==1
    section=manuscript.split(HEADING,1)[1].split("## 5. Conclusions",1)[0]
    for number in ("−0.595 to −0.529","−1.580 to −1.353",
      "−0.663 to −0.591","−1.769 to −1.576",
      "−0.401","−1.064","−0.463","−1.247"):
        assert number in section
    for name in ("Figure 2 caption","Figure 3 caption",
      "2005–2014","1970s","not independent","48395431493",
      "no new weather TAS","not** an overall-temperature"):
        assert name.lower() in section.lower()

def test_original_primary_historical_result_preserved():
    manuscript=PATH.read_text(encoding="utf-8")
    original=manuscript.split("## 3. Results",1)[1].split("## Supplementary Results:",1)[0]
    assert "−11.5262" in original and "−13.7061" in original
