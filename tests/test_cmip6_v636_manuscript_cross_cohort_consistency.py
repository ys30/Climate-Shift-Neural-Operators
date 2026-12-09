"""v6.36 guard manuscript against accidental mixing of non-equivalent cohorts."""
from pathlib import Path
import re

DOC=Path("manuscript/CLIMATE_SHIFT_FNO_FULL_MANUSCRIPT_WORKING_DRAFT_2026-12-02.md")
def read():
    return DOC.read_text(encoding="utf-8")
def section(s,start,end):
    assert s.count(start)==1
    return s.split(start,1)[1].split(end,1)[0]

def test_abstract_retains_two_explicitly_distinct_evidence_groups():
    s=read();a=section(s,"## Abstract","## 1. Introduction")
    assert "AWI, BCC and CAMS" in a
    assert "Additional Historical evidence." in a
    assert "CESM2 and CNRM-CM6-1" in a
    assert "not a blind future SSP test" in a
    assert "81 of 84" in a

def test_method_has_nonpooling_design_and_chronology():
    s=read();m=section(s,"## 2. Materials and methods","## 3. Results")
    assert "### 2.8 Distinct later Historical replication" in m
    for t in ("one-day-ahead, native-grid","five-day recursive forecasts",
              "unweighted coarse-grid","cosine-latitude-weighted native-grid",
              "must not combine raw denominators","predates model training chronologically"):
        assert t in m

def test_conclusion_and_appendix_both_caution_against_prospective_claim():
    s=read()
    c=section(s,"## 5. Conclusions","## Figure captions")
    assert "This does not corroborate the magnitude of an SSP-era effect" in c
    a=section(s,"## Additional source-verified Historical evidence: frozen CESM2/CNRM 1970s event detection (v6.26–v6.35)","## Data and code availability")
    assert "No 2060s SSP245/SSP585 target temperature results were evaluated" in a
    assert "[−13.9307, −7.8388]" in a and "[−15.5961, −11.1831]" in a

def test_legacy_provenance_failure_not_erased():
    s=read()
    assert "FAILED (81/84 matching)" in s
    assert "**Submission status: NOT submitted.**" in s
    assert r"\n\n" not in s
