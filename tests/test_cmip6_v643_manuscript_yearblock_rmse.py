"""v6.43 verified Historical year-block and aggregate RMSE claims."""
from pathlib import Path
P=Path("manuscript/CLIMATE_SHIFT_FNO_HISTORICAL_PRIMARY_V637_EDITORIAL_CANDIDATE_2026-12-09.md")
HEAD="## Supplementary Results: consecutive-year resampling and temperature–event metric discordance (v6.43)"

def test_source_and_methods():
    s=P.read_text()
    assert s.count(HEAD)==1
    section=s.split(HEAD,1)[1].split("## 5. Conclusions",1)[0]
    for claim in ("36/36","120 source GCM","five-lead-aggregated",
      "No lead-by-lead RMSE/event-miss decomposition",
      "only ten years","circular blocks artificially connect 2014 to 2005",
      "not a formal correction for unknown serial autocorrelation",
      "2005–2014","1970s primary cohort","48386240794",
      "4f4485031b7e64814f930794db489bd8e2e58b75f1fd2fd3ba192cbd5f82c38d"):
        assert claim in section

def test_exact_CI_and_rmse_ranges():
    s=P.read_text().split(HEAD,1)[1].split("## 5. Conclusions",1)[0]
    for v in ("[−15.9137, −11.2387]","[−15.0721, −11.8184]",
      "[−14.9659, −11.8090]","[−17.8363, −15.0469]",
      "[−17.6630, −15.0511]","[−17.5872, −15.4186]",
      "−0.3951","−0.2817","−0.4063","−0.2382"):
        assert v in s

def test_primary_Historical_claim_unchanged():
    s=P.read_text()
    main=s.split("## 3. Results",1)[1].split("## Supplementary Results:",1)[0]
    assert "−11.5262" in main and "−13.7061" in main
    assert "## 4. Discussion" in main
