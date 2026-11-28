"""v5.47: native BCC matching robustness preserves original source and policy."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v547_bcc_matching_robustness import (
    STATUS,POLICIES,match_one_pixel_robust,diagnostic_robust,analyze)
from scripts.evaluate_cmip6_v540_awi_episode_objects import diagnostic

def test_matching_algorithms_retain_prespecified_awi_semantics():
    true=[(0,20),(21,24)];forecast=[(0,3),(3,23)]
    assert match_one_pixel_robust(true,forecast,"greedy_0")["matched_truth"]==1
    assert match_one_pixel_robust(true,forecast,"optimal_0")["matched_truth"]==2

def test_original_native_BCC_grid_23_square_matches_greedy():
    y=np.full((91,1,23,23),290.,dtype=np.float32)
    f=y.copy();y[10:17,0,3,7]=310.;f[11:15,0,3,7]=310.
    p95=np.full((12,23,23),300.,dtype=np.float32)
    months=np.full(91,6,dtype=int);lat=np.linspace(25,50,23)
    old=diagnostic(f,y,months,p95,lat)
    new=diagnostic_robust(f,y,months,p95,lat,"greedy_0")
    for k,v in old.items():
        if k!="matching_rule":assert new[k]==v
    assert new["episode_recall"]==pytest.approx(1.)

def test_frozen_18_original_BCC_gate_precedes_future_SSP_read():
    with pytest.raises(ValueError,match="18 original"):
        analyze({"checkpoints":{},"checkpoint_sha_by_model":{}},{},{},{},{})

def test_policy_status_and_BCC_native_calendar():
    assert "BCC" in STATUS and "noleap" in STATUS
    assert POLICIES==("greedy_0","optimal_0","optimal_shift1")
