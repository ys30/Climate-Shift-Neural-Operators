"""Editorial QA: separate source-authenticated Historical primary candidate."""
from pathlib import Path
P=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md")
OLD=Path("manuscript/CLIMATE_SHIFT_FNO_FULL_MANUSCRIPT_WORKING_DRAFT_2026-12-02.md")
def t():return P.read_text(encoding="utf-8")

def test_historical_evidence_scope_and_disclosures():
    s=t()
    for text in ("**Status: NOT SUBMITTED; NOT submission-ready.**",
       "CESM2","CNRM-CM6-1","1980–2004","1960–1969","1970–1979",
       "five-day recursive","87 overlapping","10,000",
       "chronologically predates training","not a forward-chronological blind deployment test",
       "No 2060–2069 SSP245/SSP585 TAS target forecast",
       "81/84, failed","must be checked"):
        assert text.lower() in s.lower()

def test_unmixed_exact_metrics_and_signs():
    s=t()
    for v in ("26.6178","38.1440","29.1220","42.8281",
              "−11.5262","−13.7061","[−13.9307, −7.8388]",
              "[−15.5961, −11.1831]","−0.4178","−0.9019",
              "+0.9565","375,840","222,720"):
        assert v in s
    assert "cannot be interpreted as observed human heat exposure" in s
    assert "not independent weather events" in s

def test_independent_working_drafts_are_both_retained():
    assert OLD.exists()
    assert P.exists()
    assert "AWI, BCC and CAMS" in OLD.read_text()
    assert t().count("## Abstract")==1
    for heading in ("## 1. Introduction","## 2. Methods","## 3. Results",
                    "## 4. Discussion","## 5. Conclusions"):
        assert heading in t()
