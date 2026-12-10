"""v6.49 editorial integrity: primary cohort, detached supplement and reference gates."""
from pathlib import Path
MAIN=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V649_SUBMISSION_CANDIDATE_2026-12-09.md")
SUPP=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_SUPPLEMENT_V649_2026-12-09.md")
REVIEW=Path("docs/E1_V649_THIRD_SIMULATED_PEER_REVIEW_AND_SUBMISSION_DECISION_2026-12-09.md")

def test_primary_original_numbers_and_splits_are_preserved():
    s=MAIN.read_text()
    for value in ("1980–2004","1960–1969","1970–1979",
      "26.6178","38.1440","29.1220","42.8281",
      "−11.5262","−13.7061",
      "[−13.9307, −7.8388]","[−15.5961, −11.1831]",
      "375,840","222,720","0 K","NOT READY FOR FORMAL SUBMISSION"):
        assert value in s
    assert s.count("## 1. Introduction")==1
    assert s.count("## 2. Methods")==1
    assert s.count("## 3. Results")==1
    assert s.count("## 4. Discussion")==1
    assert s.count("## 5. Conclusions")==1
    assert s.index("## 3. Results")<s.index("## 4. Discussion")<s.index("## 5. Conclusions")
    assert s.count("### 3.5 Separate exploratory") == 1
    assert len(s)<28000  # v6.50 authentic alert table and v6.51 calibration evidence add necessary methods detail

def test_supplement_not_misrepresented_as_primary_evidence():
    s=MAIN.read_text();t=SUPP.read_text()
    assert "CLIMATE_SHIFT_FNO_HISTORICAL_SUPPLEMENT_V649_2026-12-09.md" in s
    assert "not prospective validation" in s.lower() or "not prospective" in s.lower()
    assert "They must not be pooled" in s
    for key in ("v6.39–v6.42","v6.43","v6.44–v6.45",
                "v6.46","v6.47","v6.48","2005–2014",
                "not a blind forward test"):
        assert key in t
    assert "## Supplementary Results:" not in s
    assert len(t)>20000

def test_no_fake_submission_or_unverified_reference_completeness():
    s=MAIN.read_text();r=REVIEW.read_text()
    for doi in ("10.5194/gmd-9-1937-2016","10.1029/2020MS002203",
                "openreview.net/forum?id=c8P9NQVtmnO"):
        assert doi in s
    assert "bibliography not yet comprehensive" in s
    for n in ("36,994","25,091","0.98430","1.12657",
              "3c19e0dba09c223ba29831f516250fc71af63c37cc68b80b41e0ea04dd87c9f5",
              "48398187772","### 3.1 Original 1970s event-class prevalence"):
        assert n in s
    for claim in ("MAJOR REVISION","HOLD FORMAL SUBMISSION",
                  "81/84","1970–1979 predates","event prevalence",
                  "GitHub Actions binary artifacts"):
        assert claim.lower() in r.lower()
