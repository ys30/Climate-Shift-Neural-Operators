"""v5.95: immutable Historical P95 margin bins partition original event confusion."""
import numpy as np
import pytest
from scripts.diagnose_cmip6_v595_three_gcm_fixed_p95_margins import (
    weighted_margin_year, BAND_LABELS, EDGES
)
from scripts.uncertainty_cmip6_v592_three_gcm_paired_year_bootstrap import native_year_counts

def fixture():
    truth=np.full((87,2,3),299.,dtype=np.float32)
    # 5-day hot sequence in cell 0, near threshold 0.25 K;
    # one more 4-day sequence in cell 1, >2 K above threshold.
    truth[10:15,0,0]=300.25
    truth[25:29,1,1]=303.
    p95=np.full((12,2,3),300.,dtype=np.float32)
    months=np.array([6]*25+[7]*31+[8]*31)
    lat=np.array([28.,42.])
    forecast=truth.copy()
    forecast[11:13,0,0]=299. # Break true event into <3 day prediction runs.
    forecast[50:54,0,2]=303. # A false alarm event.
    return forecast,truth,p95,months,lat

def test_margin_bins_reproduce_full_native_confusion():
    pred,truth,p95,months,lat=fixture()
    out=weighted_margin_year(pred,truth,p95,months,lat)
    assert out.shape==(8,4)
    ref=native_year_counts(pred,truth,p95,months,lat)
    np.testing.assert_allclose(out.sum(axis=0),ref[1:],atol=1e-6,rtol=1e-12)
    assert out[4,2]>0 # Missed qualified event day with truth +0..+0.5 K.
    assert out[7,0]>0 # Correctly predicted strong hot event.
    assert out[2,1]>0 # FALSE? See separate below; negative truth margin 299K belongs -1..-0.5.
    assert EDGES[4]==0.0 and len(BAND_LABELS)==8

def test_exact_threshold_is_not_hot_event():
    pred,truth,p95,months,lat=fixture()
    truth[10:15,0,0]=300. # exact p95 is NOT a positive exceedance
    pred=truth.copy()
    out=weighted_margin_year(pred,truth,p95,months,lat)
    expected=native_year_counts(pred,truth,p95,months,lat)
    np.testing.assert_allclose(out.sum(axis=0),expected[1:],atol=1e-6)
    assert out[4,0]==0.

def test_missing_day_or_altered_months_rejected():
    pred,truth,p95,months,lat=fixture()
    with pytest.raises(ValueError,match="87-day"):
        weighted_margin_year(pred[:-1],truth[:-1],p95,months[:-1],lat)
    with pytest.raises(ValueError,match="target months"):
        weighted_margin_year(pred,truth,p95,months[::-1],lat)
