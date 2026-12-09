"""Guard independently archived 2005-2014 sensitivity from 1970s primary paper."""
from pathlib import Path
PATH=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md")
HEADER="## Supplementary Results: training-seed and epoch-budget sensitivity on 2005–2014 Historical (v6.39–v6.42)"

def section():
    src=PATH.read_text(encoding="utf-8")
    assert src.count(HEADER)==1
    return src.split(HEADER,1)[1].split("## 5. Conclusions",1)[0]

def test_two_cohorts_are_explicitly_separated():
    s=section()
    assert "2005–2014" in s and "1970–1979" in s
    assert "must not be combined" in s
    assert "not an independent blind assessment" in s
    assert "No 1970s assessment TAS or prospective SSP target temperature" in s
    assert "10,000 paired resamples" in s
    assert "same reselected calendar years" in s

def test_v642_verified_CI_and_numerical_claims():
    s=section()
    for token in ("−13.51 [−15.98, −11.28]","−21.16 [−23.53, −18.86]",
                  "−12.47 [−14.39, −10.64]","−16.55 [−17.83, −15.03]",
                  "−15.94 [−18.28, −13.59]","−15.57 [−17.61, −13.73]",
                  "+7.58","[+5.87, +9.18]","[−5.27, −0.42]",
                  "48385531488","4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d"):
        assert token in s

def test_main_results_remain_original_1970s_not_substituted():
    src=PATH.read_text(encoding="utf-8")
    main=src.split("## 3. Results",1)[1].split(HEADER,1)[0]
    assert "−11.5262" in main and "−13.7061" in main
    assert "[−13.9307, −7.8388]" in main
    assert "## 4. Discussion" in main
