"""v6.21 source-only pre-1980 calendar audit regression checks."""
import pytest
from scripts.audit_cmip6_v621_pre1980_historical_calibration_calendar_feasibility import (
    audit,GCMS,CANDIDATE_YEARS,TRAIN_YEARS,VALIDATION_YEARS
)

def test_years_disjoint_and_calibration_is_pretraining():
    assert GCMS==("CESM2","CNRM-CM6-1")
    assert CANDIDATE_YEARS==tuple(range(1960,1980))
    assert TRAIN_YEARS==tuple(range(1980,2005))
    assert VALIDATION_YEARS==tuple(range(2005,2015))
    assert not (set(CANDIDATE_YEARS)&set(TRAIN_YEARS))
    assert not (set(CANDIDATE_YEARS)&set(VALIDATION_YEARS))

def test_refuse_unverified_metadata_and_future_spoiled_source():
    with pytest.raises(ValueError,match="source-only"):
        audit({}, {}, {}, {}, {})

def test_single_year_original_calendar_indices_noleap_and_gregorian():
    from scripts.audit_cmip6_v609_full_historical_jja_persistence import get_calendar_day_count
    for cal in ("noleap","gregorian"):
        a,b=get_calendar_day_count("1850-01-01",cal,1960)
        assert b-a==92 and a>=0
        c,d=get_calendar_day_count("1850-01-01",cal,1979)
        assert d-c==92 and c>a
    noleap_start=get_calendar_day_count("1850-01-01","noleap",1960)[0]
    gregorian_start=get_calendar_day_count("1850-01-01","gregorian",1960)[0]
    assert gregorian_start!=noleap_start

def test_no_temperature_source_reads_in_source_calendar_audit():
    import inspect
    from scripts import audit_cmip6_v621_pre1980_historical_calibration_calendar_feasibility as mod
    source=inspect.getsource(mod.audit)
    assert "get_calendar_day_count" in source
    assert "fetch_tas_chunk" not in source
    assert "original_chunk(" not in source
