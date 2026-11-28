"""v5.48 native CAMS episode-matching policy and source-provenance unit checks."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v548_cams_matching_robustness import (
    STATUS,POLICIES,match_one_pixel_robust,diagnostic_robust,analyze)
from scripts.evaluate_cmip6_v540_awi_episode_objects import diagnostic

def test_original_greedy_and_optimal_matching_exact_contract():
    observed=[(0,20),(21,24)];forecast=[(0,3),(3,23)]
    assert match_one_pixel_robust(observed,forecast,"greedy_0")["matched_truth"]==1
    assert match_one_pixel_robust(observed,forecast,"optimal_0")["matched_truth"]==2

def test_cams_native_original_episode_metrics_remain_identical():
    actual=np.full((91,1,3,4),285.,dtype=np.float32)
    forecast=actual.copy();actual[10:18,0,1,2]=309.;forecast[11:16,0,1,2]=309.
    p95=np.full((12,3,4),300.,dtype=np.float32)
    months=np.full(91,6,dtype=int);lat=np.array([29.,35.,42.])
    ref=diagnostic(forecast,actual,months,p95,lat)
    now=diagnostic_robust(forecast,actual,months,p95,lat,"greedy_0")
    for k,value in ref.items():
        if k!="matching_rule":assert now[k]==value
    assert now["episode_recall"]==pytest.approx(1.)

def test_original_historical_CAMS_checkpoint_inventory_before_SSP_data():
    with pytest.raises(ValueError,match="18 original CAMS"):
        analyze({"checkpoints":{}},{},{},{},{})

def test_CAMS_status_and_policies():
    assert "CAMS" in STATUS
    assert POLICIES==("greedy_0","optimal_0","optimal_shift1")
