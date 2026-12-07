"""v6.07 source-replayed Historical consecutive-day persistence tests."""
import numpy as np
import pytest
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import decode_window

def fixture():
    z={"shape":[20,2,3],"chunks":[10,2,3],
       "dtype":"<f4","compressor":None,"filters":None,"order":"C"}
    raw=np.stack([np.full((2,3),float(280+i),dtype="<f4") for i in range(10)]).tobytes()
    return z,raw

def test_three_exact_native_day_lead_and_persistence():
    z,raw=fixture()
    r=decode_window(raw,z,0,3)
    assert r["three_complete_native_days_verified"] is True
    assert r["mean_day0_K"]==pytest.approx(283)
    assert r["mean_day1_K"]==pytest.approx(284)
    assert r["mean_day2_K"]==pytest.approx(285)
    assert r["persistence_daily_t_to_t_plus_1_RMSE_K"]==pytest.approx(1)
    assert r["persistence_daily_t_plus_1_to_t_plus_2_RMSE_K"]==pytest.approx(1)
    assert r["persistence_two_step_paired_RMSE_K"]==pytest.approx(1)
    assert r["daily_model_forecast_lead_days"]==1

def test_source_chunk_boundary_cannot_misalign_target():
    z,raw=fixture()
    with pytest.raises(ValueError,match="adjacent Historical"):
        decode_window(raw,z,0,8)

def test_missing_values_rejected_without_fill():
    z,raw=fixture()
    a=np.frombuffer(raw,dtype="<f4").copy()
    a[4*6]=np.nan
    with pytest.raises(ValueError,match="missing or nonfinite"):
        decode_window(a.tobytes(),z,0,3)

def test_implausible_kelvin_is_rejected():
    z,raw=fixture()
    a=np.frombuffer(raw,dtype="<f4").copy()
    a[3*6]=400
    with pytest.raises(ValueError,match="plausible"):
        decode_window(a.tobytes(),z,0,3)

def test_truncated_source_chunk_rejected():
    z,raw=fixture()
    with pytest.raises(ValueError,match="decoded length"):
        decode_window(raw[:-4],z,0,3)

def test_cross_chunk_three_day_persistence_uses_exact_next_historical_chunk():
    z,first=fixture()
    second=np.stack([np.full((2,3),float(290+i),dtype="<f4") for i in range(10)]).tobytes()
    result=decode_window(first,z,0,8,adjacent_raw=second)
    assert result["crossed_original_Historical_Zarr_chunk_edge"] is True
    assert result["mean_day0_K"]==pytest.approx(288)
    assert result["mean_day1_K"]==pytest.approx(289)
    assert result["mean_day2_K"]==pytest.approx(290)
    assert result["persistence_two_step_paired_RMSE_K"]==pytest.approx(1)

def test_spurious_adjacent_chunk_rejected_if_not_needed():
    z,first=fixture()
    with pytest.raises(ValueError,match="Unnecessary adjacent"):
        decode_window(first,z,0,3,adjacent_raw=first)

def test_broken_adjacent_chunk_rejected():
    z,first=fixture()
    with pytest.raises(ValueError,match="decoded length"):
        decode_window(first,z,0,9,adjacent_raw=first[:-4])
