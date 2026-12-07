"""v6.08 fixed seasonal dates and independent source SHA gates."""
import pytest
from scripts.audit_cmip6_v608_two_gcm_four_season_historical_persistence import DATES,MAX_CHUNKS,compute

def test_exact_seasons_two_Historical_eras_no_SSP_dates():
    assert len(DATES)==8
    assert set(x[:4] for x in DATES)=={"1980","2005"}
    assert {x[5:7] for x in DATES}=={"01","04","07","10"}
    assert all(x.endswith("-15") for x in DATES)
    assert MAX_CHUNKS==24

def test_source_gate_rejects_previously_nonqualified_inputs():
    with pytest.raises(ValueError,match="verified"):
        compute({}, {}, {}, {}, {})

def test_previously_opened_SSP_temperature_rejected():
    a={"status":"v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"}
    b={"status":"v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"}
    c={"complete_2060s_pair_count":2}
    d={"status":"v606_TWO_HISTORICAL_DATE_TAS_CHUNK_PILOT_NOT_FULL_DATA_VALIDATION",
       "SSP_tas_chunks_read":1}
    e={"status":"v607_FOUR_HISTORICAL_THREE_DAY_ALIGNMENT_WINDOWS_NOT_TRAINING",
       "original_source_locked_3day_windows":4,"SSP_future_tas_chunk_reads":0}
    with pytest.raises(ValueError,match="verified"):
        compute(a,b,c,d,e)
