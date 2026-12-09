"""v6.35 check Historical supplementary manuscript claims, source and chronology."""
from pathlib import Path

DOCUMENT=Path("manuscript/CLIMATE_SHIFT_FNO_FULL_MANUSCRIPT_WORKING_DRAFT_2026-12-02.md")
SECTION="## Additional source-verified Historical evidence: frozen CESM2/CNRM 1970s event detection (v6.26–v6.35)"

def section():
    s=DOCUMENT.read_text(encoding="utf-8")
    assert s.count(SECTION)==1
    return s.split(SECTION,1)[1].split("## Data and code availability",1)[0]

def test_all_original_rounded_metrics_and_CI_present():
    s=section()
    for value in ("26.6178%","38.1440%","−11.5262","[−13.9307, −7.8388]",
                  "29.1220%","42.8281%","−13.7061","[−15.5961, −11.1831]",
                  "9.6391%","11.5694%","2.4805%","2.8983%",
                  "17.4371%","16.4806%","1.5711%","2.4730%",
                  "[−2.7258, −1.0575]","[+0.0035, +2.0262]"):
        assert value in s

def test_no_false_prospective_or_independent_claim():
    s=section()
    for text in ("not a wholly untouched blind holdout",
                 "precede the 1980–2004 training period",
                 "No 2060s SSP245/SSP585 target temperature results were evaluated",
                 "do **not** adjust for possible serial correlation",
                 "unweighted coarse-grid forecast-day/cell events"):
        assert text.lower() in s.lower()
    assert "v6.33 exact archive statistical replay" in s
    assert "v6.34 machine-generated supplement" in s

def test_appendix_does_not_replace_original_ssp_analysis():
    s=DOCUMENT.read_text(encoding="utf-8")
    assert "## Abstract" in s and "## 3. Results" in s
    assert "AWI, BCC and CAMS" in s
    assert "81/84" in s
    assert s.index(SECTION) < s.index("## Data and code availability")
