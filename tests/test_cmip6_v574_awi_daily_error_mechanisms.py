import numpy as np
import pytest
from scripts.analyze_cmip6_v574_awi_daily_error_mechanisms import diagnostics

def test_perfect_forecast_recovers_all_events_and_temporal_spread():
    truth=np.full((87,2,3),300.,dtype=np.float32)
    truth[10:20]+=4.
    truth[35:40]+=3.
    lat=np.array([30.,35.])
    p95=np.full((12,2,3),302.,dtype=np.float32)
    months=np.array([6]*25+[7]*31+[8]*31)
    d=diagnostics(truth,truth,p95,months,lat)
    assert d["qualified_event_Recall"]==pytest.approx(1.)
    assert d["qualified_event_FPR"]==pytest.approx(0.)
    assert d["daily_P95_missed_fraction_of_true_hot_area"]==pytest.approx(0.)
    assert d["forecast_to_reference_temporal_std_ratio"]==pytest.approx(1.)
    assert d["mean_temperature_bias_K"]==pytest.approx(0.)

def test_temporal_damping_can_miss_hot_events():
    truth=np.full((87,2,3),300.,dtype=np.float32)
    truth[10:20]+=4.
    lat=np.array([30.,35.])
    months=np.array([6]*25+[7]*31+[8]*31)
    p95=np.full((12,2,3),302.,dtype=np.float32)
    pred=np.full_like(truth,300.)
    d=diagnostics(pred,truth,p95,months,lat)
    assert d["qualified_event_Recall"]==pytest.approx(0.)
    assert d["forecast_to_reference_temporal_std_ratio"]==pytest.approx(0.)
    assert d["daily_P95_missed_fraction_of_true_hot_area"]==pytest.approx(1.)
    assert d["mean_bias_when_reference_daily_above_P95_K"]==pytest.approx(-4.)

def test_wrong_shape_and_nonfinite_rejected():
    truth=np.ones((87,2,3))*300.
    months=np.array([6]*25+[7]*31+[8]*31)
    p95=np.ones((12,2,3))*302.
    lat=np.array([30.,35.])
    with pytest.raises(ValueError):
        diagnostics(truth[:86],truth,p95,months,lat)
    corrupt=truth.copy();corrupt[0,0,0]=np.nan
    with pytest.raises(ValueError):
        diagnostics(corrupt,truth,p95,months,lat)
