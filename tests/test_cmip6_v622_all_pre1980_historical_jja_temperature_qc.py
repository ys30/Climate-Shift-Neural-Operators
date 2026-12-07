"""v6.22 strict 40 native original pre-1980 Historical JJA quality source checks."""
import numpy as np
import pytest
from scripts.audit_cmip6_v622_all_pre1980_historical_jja_temperature_qc import (
    GCMS,YEARS,TRAIN,VALID,MAX_SOURCE_CHUNKS,audit,STATUS
)
from scripts.audit_cmip6_v609_full_historical_jja_persistence import evaluate_summer

def test_disjoint_cohort_and_strict_budget():
    assert GCMS==("CESM2","CNRM-CM6-1")
    assert YEARS==tuple(range(1960,1980))
    assert len(YEARS)*len(GCMS)==40
    assert not (set(YEARS)&set(TRAIN))
    assert not (set(YEARS)&set(VALID))
    assert 20<MAX_SOURCE_CHUNKS<=96
    assert STATUS=="v622_TWO_GCM_PRE1980_40_ORIGINAL_HISTORICAL_JJA_SOURCE_QC_ONLY"

def test_original_JJA_full_native_temperature_quality():
    d=np.full((93,3,4),290.,dtype=np.float32)
    d[1:]=291.
    r=evaluate_summer(d)
    assert r["daily_next_day_Persistence_pairs"]==92
    assert r["native_grid"]==[3,4]
    assert r["full_native_grid_finite"] is True
    d[0,0,0]=np.nan
    with pytest.raises(ValueError,match="nonfinite"):
        evaluate_summer(d)
    d[0,0,0]=140.
    with pytest.raises(ValueError,match="Kelvin"):
        evaluate_summer(d)

def test_prior_source_chain_and_disjoint_periods_are_fail_closed():
    with pytest.raises(ValueError,match="prerequisite"):
        audit({}, {}, {}, {})

def test_no_current_or_future_SSP_source_code_exposure():
    import inspect
    from scripts import audit_cmip6_v622_all_pre1980_historical_jja_temperature_qc as mod
    source=inspect.getsource(mod.audit)
    assert "tas_url(store,k)" in source
    assert "get_calendar_day_count" in source
    assert "original_chunk(raw,z)" in source
    assert "evaluate_summer(data)" in source
    assert "fit(" not in source
