import numpy as np
import pytest
from scripts.analyze_cmip6_v577_event_run_threshold_distance import (
    runs,event_duration_diagnostics
)

def fixture():
    truth=np.full((87,2,3),300.,dtype=np.float32)
    truth[10:15]+=4.
    truth[30:34]+=3.
    # Populate every preregistered P95-distance bin without making a new 3-day event
    truth[50,0,0]=302.5
    truth[51,0,0]=303.5
    truth[52,0,0]=301.5
    threshold=np.full((87,2,3),302.,dtype=np.float32)
    lat=np.array([30.,35.])
    return truth,threshold,lat

def test_runs_boundaries_nonwrap():
    data=np.array([1,1,0,1,1,1,0,1],dtype=bool)
    assert list(runs(data))==[(0,2),(3,6),(7,8)]
    assert list(runs(np.zeros(9,dtype=bool)))==[]
    assert list(runs(np.ones(9,dtype=bool)))==[(0,9)]

def test_perfect_forecast_preserves_true_event_runs():
    truth,q,lat=fixture()
    d=event_duration_diagnostics(truth,truth,q,lat)
    assert d["true_event_runs_entirely_missed_fraction"]==pytest.approx(0.)
    assert d["true_event_runs_with_any_forecast_gap_fraction"]==pytest.approx(0.)
    assert d["true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction"]==pytest.approx(1.)
    assert d["true_event_runs_entirely_hot_in_forecast_fraction"]==pytest.approx(1.)
    assert d["forecast_event_run_mean_duration_days"]==pytest.approx(d["true_event_run_mean_duration_days"])
    assert d["true_margin_above_2K_wrong_side_fraction"]==pytest.approx(0.)

def test_event_fragmentation_and_threshold_distance():
    truth,q,lat=fixture()
    pred=truth.copy()
    pred[12]=300. # Split 5-day event into two shorter segments
    pred[32]=300. # Split 4-day event into fragments
    # A false 3-day run elsewhere keeps forecast-event duration identifiable.
    pred[70:73]=304.
    d=event_duration_diagnostics(pred,truth,q,lat)
    assert d["true_event_runs_with_any_forecast_gap_fraction"]==pytest.approx(1.)
    assert d["true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction"]==pytest.approx(0.)
    assert d["true_event_runs_entirely_missed_fraction"]==pytest.approx(0.)
    assert d["true_margin_above_2K_wrong_side_fraction"]>0.

def test_reject_wrong_shape_and_nonfinite():
    truth,q,lat=fixture()
    with pytest.raises(ValueError,match="87-day"):
        event_duration_diagnostics(truth[:-1],truth,q,lat)
    bad=truth.copy();bad[1,0,0]=np.nan
    with pytest.raises(ValueError,match="Nonfinite"):
        event_duration_diagnostics(bad,truth,q,lat)
