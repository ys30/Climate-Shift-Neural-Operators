"""v5.96 run taxonomy: mutually exclusive labels and true-run fractions."""
import numpy as np
import pytest
from scripts.diagnose_cmip6_v596_three_gcm_original_hot_run_failure_taxonomy import (
    LABELS, segments,run_categories
)

def cohort():
    true=np.full((87,2,2),299.,dtype=np.float32)
    pred=np.full_like(true,299.)
    true[10:15,:,:]=301.
    pred[10:15,0,0]=301. # retained at same origin
    pred[13:16,0,1]=301. # 3-day forecast shifted +3, overlaps 2 true days
    pred[10:12,1,0]=301. # brief fragmented forecast
    # [1,1] has no hot days anywhere
    p95=np.full((12,2,2),300.,dtype=np.float32)
    months=np.asarray([6]*25+[7]*31+[8]*31)
    lat=np.asarray([30.,45.])
    return true,pred,p95,months,lat

def test_event_runs_are_not_joined_across_summer():
    a=np.array([True,True,False,True,True,True],dtype=bool)
    assert segments(a)==[(0,2),(3,6)]
    with pytest.raises(ValueError,match="single time-series"):
        segments(a[:,None])

def test_exclusive_run_classification_and_weighted_original_omission():
    true,pred,p95,months,lat=cohort()
    counts,days,observed,missed,retained=run_categories(true,pred,months,p95,lat)
    a,b=np.cos(np.deg2rad(lat))
    np.testing.assert_allclose(counts,[a,a,b,b],atol=1e-10)
    np.testing.assert_allclose(days,5*counts,atol=1e-10)
    assert observed==pytest.approx(2*a+2*b)
    assert missed==pytest.approx(b)
    assert retained==pytest.approx(a)
    assert len(LABELS)==4

def test_no_interior_predicted_hot_days_but_nearby_shift():
    true,pred,p95,months,lat=cohort()
    pred[:,0,1]=299.
    pred[15:18,0,1]=301. # qualified hot forecast adjacent to observed true run
    counts,_,_,missed,_=run_categories(true,pred,months,p95,lat)
    assert counts[1]>0 # genuine 3day nearby forecast
    assert missed==pytest.approx(sum(np.cos(np.deg2rad(lat))))

def test_truncated_run_cannot_be_retained():
    true,pred,p95,months,lat=cohort()
    pred[:,0,0]=299.
    pred[14:16,0,0]=301. # only 2 days, cannot be qualified
    counts,_,_,_,_=run_categories(true,pred,months,p95,lat)
    assert counts[0]==pytest.approx(0)
    assert counts[2]>0

def test_fails_closed_on_changed_months():
    true,pred,p95,months,lat=cohort()
    with pytest.raises(ValueError,match="target months"):
        run_categories(true,pred,months[::-1],p95,lat)
    with pytest.raises(ValueError,match="87-day"):
        run_categories(true[:-1],pred[:-1],months[:-1],p95,lat)
