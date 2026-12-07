"""v6.09 original full Historical JJA next-day Persistence strict scope."""
import numpy as np
import pytest
from scripts.audit_cmip6_v609_full_historical_jja_persistence import (
    evaluate_summer,get_calendar_day_count,MAX_UNIQUE_HISTORICAL_CHUNKS,evaluate
)

def test_native_jja_92_days_both_original_calendars():
    for calendar in ("noleap","gregorian"):
        for yr in (1980,2005):
            a,b=get_calendar_day_count("1850-01-01",calendar,yr)
            assert b-a==92

def test_complete_93_day_original_fields_daily_persistence():
    fields=np.stack([np.full((2,3),270+i,dtype=np.float32)
                     for i in range(93)])
    out=evaluate_summer(fields)
    assert out["daily_next_day_Persistence_pairs"]==92
    assert out["JJA_Persistence_RMSE_K"]==pytest.approx(1.0)
    assert out["JJA_Persistence_MAE_K"]==pytest.approx(1.0)
    assert len(out["JJA_daily_Persistence_RMSE_92_values"])==92

def test_incomplete_summer_fails_closed():
    with pytest.raises(ValueError,match="92 full"):
        evaluate_summer(np.ones((92,2,3),dtype=np.float32))

def test_nonfinite_source_rejected():
    f=np.full((93,2,3),280.,dtype=np.float32)
    f[2,1,1]=np.nan
    with pytest.raises(ValueError,match="nonfinite"):
        evaluate_summer(f)

def test_no_source_evidence_no_Historical_skill():
    with pytest.raises(ValueError,match="prerequisite"):
        evaluate({}, {}, {}, {}, {}, {})

def test_budget():
    assert MAX_UNIQUE_HISTORICAL_CHUNKS==16
