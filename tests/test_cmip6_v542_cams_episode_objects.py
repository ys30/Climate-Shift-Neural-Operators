"""E1 v5.42 CAMS native episode protocol and provenance gates."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v542_cams_episode_objects import (
    STATUS,analyze,segments,match_one_pixel,diagnostic)
from scripts.evaluate_cmip6_v534_awi_duration_sensitivity import event

def test_unchanged_event_match_policy():
    z=np.zeros(91,dtype=bool);z[10:15]=True
    assert segments(z)==[(10,15)]
    result=match_one_pixel([(10,18)],[(11,14),(15,18)])
    assert result["fragmented_truth"]==1 and result["matched_truth"]==1

def test_native_cams_3day_episode_recall_and_duration_bias():
    target=np.full((91,1,3,4),285.,dtype=np.float32)
    pred=target.copy()
    target[10:19,0,1,1]=308.
    pred[11:16,0,1,1]=308.
    threshold=np.full((12,3,4),300.,dtype=np.float32)
    months=np.full(91,6,dtype=int);lat=np.array([29.,35.,42.])
    diag=diagnostic(pred,target,months,threshold,lat)
    assert diag["episode_recall"]==pytest.approx(1.)
    assert diag["episode_precision"]==pytest.approx(1.)
    assert diag["mean_matched_interior_duration_bias_days"]==pytest.approx(-4.)
    assert event(pred,target,months,threshold,lat,3)["event_day_recall"]==pytest.approx(5/9)

def test_frozen_gate_before_ssp_access():
    with pytest.raises(ValueError,match="18 original CAMS"):
        analyze({"checkpoints":{}},{},{},{})

def test_native_source_identity():
    assert STATUS.startswith("v542_CAMS")
