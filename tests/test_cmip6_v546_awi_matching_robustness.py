"""E1 v5.46 matching algorithms: exact count vs greedy and ±1-day relaxation."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v546_awi_matching_robustness import (
    match_one_pixel_robust,diagnostic_robust,analyze,POLICIES,STATUS)

def test_greedy_loses_event_cardinality_but_optimal_recovers_it():
    # T1 long, T2 short; P2 fits T1; P1 overlaps both but favors T1.
    true=[(0,20),(21,24)]
    pred=[(0,3),(3,23)]
    greedy=match_one_pixel_robust(true,pred,"greedy_0",n_days=91)
    optimal=match_one_pixel_robust(true,pred,"optimal_0",n_days=91)
    assert greedy["matched_truth"]==1
    assert optimal["matched_truth"]==2
    assert set((i,j) for i,j,_ in optimal["pairs"])=={(0,0),(1,1)}

def test_oneday_shift_can_match_just_adjacent_unmatched_episode():
    truth=[(10,14)]
    forecast=[(14,18)]
    assert match_one_pixel_robust(truth,forecast,"optimal_0")["matched_truth"]==0
    relaxed=match_one_pixel_robust(truth,forecast,"optimal_shift1")
    assert relaxed["matched_truth"]==1
    assert relaxed["overlapping_candidate_edges"]==1

def test_non_overlap_outside_one_day_not_matched():
    truth=[(10,14)]
    forecast=[(15,19)]
    for policy in POLICIES:
        assert match_one_pixel_robust(truth,forecast,policy)["matched_truth"]==0

def test_strict_original_event_metrics_reproduced_with_same_arrays():
    from scripts.evaluate_cmip6_v540_awi_episode_objects import diagnostic
    y=np.full((91,1,3,3),290.,dtype=np.float32)
    p=y.copy();y[10:18,0,1,1]=310.;p[11:16,0,1,1]=310.
    threshold=np.full((12,3,3),300.,dtype=float)
    months=np.full(91,6,dtype=int);lat=np.array([28.,35.,42.])
    primary=diagnostic(p,y,months,threshold,lat)
    replicated=diagnostic_robust(p,y,months,threshold,lat,"greedy_0")
    assert all(primary[k]==v for k,v in replicated.items() if k!="matching_rule")
    assert replicated["episode_recall"]==pytest.approx(1.)

def test_optimal_zero_tolerance_cannot_do_worse_than_greedy_in_count():
    cases=[
      ([(10,13)],[(11,15)]),
      ([(5,14),(16,20)],[(8,17)]),
      ([(0,20),(21,24)],[(0,3),(3,23)]),
      ([(10,15),(25,30)],[(11,14),(28,34)]),
    ]
    for truth,pred in cases:
        greedy=match_one_pixel_robust(truth,pred,"greedy_0")
        optimal=match_one_pixel_robust(truth,pred,"optimal_0")
        relaxed=match_one_pixel_robust(truth,pred,"optimal_shift1")
        assert greedy["matched_truth"]<=optimal["matched_truth"]<=relaxed["matched_truth"]

def test_no_original_source_can_be_used_without_18_historical_checkpoints():
    with pytest.raises(ValueError,match="18 original"):
        analyze({"models":{},"checkpoint_sha256_by_arm":{}},{},{},{},{})

def test_invalid_policy_rejected():
    with pytest.raises(ValueError,match="Unknown"):match_one_pixel_robust([],[],"not_real")

def test_status_and_protocol_locked():
    assert "AWI" in STATUS and POLICIES==("greedy_0","optimal_0","optimal_shift1")
