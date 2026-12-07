"""v6.06 source-gated historical Kelvin pilot regression tests, no future TAS access."""
import numpy as np
import pytest
from scripts.audit_cmip6_v606_new_gcm_historical_tas_quality_pilot import (
    date_index,tas_url,fetch_tas_chunk,decode_tas_chunk
)

def array():
    return {"shape":[10,2,3],"chunks":[5,2,3],
            "dtype":"<f4","compressor":None,"filters":None,"order":"C"}

def test_native_noleap_vs_gregorian_index_not_interchangeable():
    n=date_index("2005-07-15","1850-01-01","noleap")
    g=date_index("2005-07-15","1850-01-01","gregorian")
    assert g>n
    assert date_index("1980-07-15","1850-01-01","noleap")<n

def test_original_historical_source_only():
    s="gs://cmip6/CMIP6/CMIP/NCAR/CESM2/historical/r10i1p1f1/day/tas/gn/v20190313"
    assert tas_url(s,12).endswith("/historical/r10i1p1f1/day/tas/gn/v20190313/tas/12.0.0")
    for forbidden in (
        s.replace("/historical/","/ssp585/"),
        s.replace("/historical/","/ssp245/"),
        "gs://untrusted/x/historical/x",
    ):
        with pytest.raises(ValueError):
            tas_url(forbidden,12)
    with pytest.raises(ValueError):
        fetch_tas_chunk("https://storage.googleapis.com/cmip6/CMIP6/ScenarioMIP/X/ssp585/X/tas/1.0.0")

def test_bounded_original_native_kelvin_pilot_one_daily_slice():
    z=array()
    whole=np.full((5,2,3),280.,dtype="<f4")
    whole[2,1,2]=299.5
    result=decode_tas_chunk(whole.tobytes(),z,logical_position=0,day_index=2)
    assert result["field_grid_shape"]==[2,3]
    assert result["finite_fraction"]==1.
    assert result["maximum_finite_K"]==pytest.approx(299.5)
    assert result["physically_plausible_150_to_350K"] is True
    assert result["finite_values_replaced_or_imputed"] is False

def test_nan_in_original_sample_flagged_not_imputed():
    z=array()
    whole=np.full((5,2,3),280.,dtype="<f4")
    whole[2,0,0]=np.nan
    metrics=decode_tas_chunk(whole.tobytes(),z,0,2)
    assert metrics["finite_fraction"]==pytest.approx(5/6)
    assert metrics["all_native_grid_cells_finite"] is False
    assert metrics["finite_values_replaced_or_imputed"] is False

def test_wrong_original_tas_chunk_size_must_fail_closed():
    with pytest.raises(ValueError,match="byte count"):
        decode_tas_chunk(np.ones((4,2,3),dtype="<f4").tobytes(),array(),0,2)

def test_calendar_gaps_cannot_be_hid_by_lookahead_or_source_order():
    with pytest.raises(ValueError,match="positive native"):
        date_index("1849-12-31","1850-01-01","gregorian")
