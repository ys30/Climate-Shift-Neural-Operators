"""v6.10 source eligibility, prespecified Historical years and isolation tests."""
import pytest
from scripts.audit_cmip6_v610_stratified_historical_jja_qc import (
    YEARS,TRAIN,VALID,MAX_SOURCE_CHUNKS,audit
)

def test_original_year_selection_and_train_validation_disjoint():
    assert YEARS==(1980,1992,2004,2005,2010,2014)
    assert set(TRAIN).isdisjoint(VALID)
    assert all(1980<=yr<=2004 for yr in TRAIN)
    assert all(2005<=yr<=2014 for yr in VALID)
    assert MAX_SOURCE_CHUNKS==24

def test_old_source_missing_must_not_claim_success():
    with pytest.raises(ValueError,match="source evidence"):
        audit({}, {}, {}, {}, {}, {}, {})

def test_missing_original_jja_replay_blocks():
    d={"status":"v609_ORIGINAL_TWO_GCM_TWO_COMPLETE_HISTORICAL_SUMMERS_PERSISTENCE_NO_FNO",
       "complete_original_Historical_JJA_windows":4,
       "original_July_4_windows_exactly_replayed":False,
       "future_SSP_tas_chunks_read":0}
    with pytest.raises(ValueError,match="source evidence"):
        audit({}, {}, {}, {}, {}, {}, d)
