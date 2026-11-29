"""E1 v5.55 native CAMS strictly sourced forecast physical gaps vs shifted matching candidates."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v555_cams_physical_splits import run_stats,diagnostic,analyze,STATUS
from scripts.evaluate_cmip6_v548_cams_matching_robustness import diagnostic_robust

def test_native_cams_physical_gap_matches_original_strict():
    y=np.full((91,1,3,4),290.,dtype=np.float32)
    p=y.copy();y[10:20,0,1,2]=310.
    p[10:14,0,1,2]=310.;p[15:20,0,1,2]=310.
    p95=np.full((12,3,4),300.,dtype=np.float32)
    m=np.full(91,6,dtype=int);lat=np.array([29.,35.,42.])
    r=diagnostic(p,y,m,p95,lat)
    assert r["physical_internal_gap_fraction"]==pytest.approx(1)
    assert r["physical_strict_split_fraction"]==pytest.approx(1)
    for policy,key in (("optimal_0","strict_candidate_multi_link_fraction"),
                       ("optimal_shift1","relaxed_candidate_multi_link_fraction")):
        assert r[key]==pytest.approx(diagnostic_robust(p,y,m,p95,lat,policy)["fragmentation_rate"])

def test_candidate_graph_does_not_modify_physical_hot_mask():
    truth=np.zeros(91,bool);pred=truth.copy();truth[10:20]=True
    pred[10:13]=True;pred[20:23]=True
    z=run_stats(truth,pred)
    assert z["strict_split"]==0 and z["relaxed_new_multilink"]==1

def test_missing_original_cams_historical_checkpoint_rejected():
    with pytest.raises(ValueError,match="18 original CAMS"):
        analyze({"checkpoints":{}},{},{},{})

def test_cams_status():
    assert "CAMS" in STATUS and "physical" in STATUS
