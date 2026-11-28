"""E1 v5.41 BCC original-frozen native noleap event-object replication checks."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v541_bcc_episode_objects import (
    STATUS,segments,match_one_pixel,diagnostic,audit_3day,analyze)
from scripts.evaluate_cmip6_v534_awi_duration_sensitivity import event

def test_original_awi_overlap_policy_is_identical():
    assert segments(np.array([False,True,True,True,False]))==[(1,4)]
    m=match_one_pixel([(3,9)],[(4,7),(8,11)])
    assert m["matched_truth"]==1 and m["fragmented_truth"]==1

def test_native_23x23_episode_detection_and_censoring():
    y=np.full((91,1,23,23),290.,dtype=np.float32)
    p=y.copy()
    y[9:17,0,4,7]=312.;p[10:15,0,4,7]=312.
    threshold=np.full((12,23,23),300.,dtype=float)
    months=np.full(91,6,dtype=int); lat=np.linspace(25,50,23)
    result=diagnostic(p,y,months,threshold,lat)
    assert result["episode_recall"]==pytest.approx(1.)
    assert result["episode_precision"]==pytest.approx(1.)
    assert result["mean_matched_interior_duration_bias_days"]==pytest.approx(-3.)
    original=event(p,y,months,threshold,lat,3)
    audit_3day(p,y,months,threshold,lat,original,"BCC/native")

def test_historical_checkpoint_gate_before_future_data():
    with pytest.raises(ValueError,match="18 original"):
        analyze({"checkpoints":{},"checkpoint_sha_by_model":{}},{},{},{})

def test_status_source_identity():
    assert "BCC" in STATUS and "noleap" in STATUS
