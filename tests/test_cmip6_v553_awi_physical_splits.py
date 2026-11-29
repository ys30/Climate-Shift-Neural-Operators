"""E1 v5.53 separate forecast time-series breaks and matching-induced links."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v553_awi_physical_splits import (
    run_stats,diagnostic,analyze,STATUS)
from scripts.evaluate_cmip6_v540_awi_episode_objects import diagnostic as old_greedy
from scripts.evaluate_cmip6_v546_awi_matching_robustness import diagnostic_robust

def test_physical_gap_and_strict_split_are_distinct():
    # one true event, two >=3-day forecast episodes separated by 1 cold day
    true=np.zeros(91,bool);true[10:20]=True
    forecast=np.zeros(91,bool);forecast[10:14]=True;forecast[15:20]=True
    r=run_stats(true,forecast)
    assert r["observed"]==1
    assert r["strict_split"]==1
    assert r["internal_gap_events"]==1
    assert r["internal_gap_days"]==1
    assert r["pred_hot_episode_days"]==9
    assert r["observed_episode_days"]==10
    assert r["strict_multilink"]==1

def test_short_forecast_hot_pulses_count_gap_without_qualifying_split():
    true=np.zeros(91,bool);true[10:20]=True
    forecast=np.zeros(91,bool);forecast[11:13]=True;forecast[17:19]=True
    r=run_stats(true,forecast)
    assert r["strict_split"]==0
    assert r["internal_gap_events"]==1
    assert r["internal_gap_days"]==4
    assert r["strict_link_edges"]==0

def test_one_day_tolerance_adds_candidate_links_not_physical_split():
    true=np.zeros(91,bool);true[10:20]=True
    forecast=np.zeros(91,bool);forecast[10:13]=True;forecast[20:23]=True
    r=run_stats(true,forecast)
    assert r["strict_split"]==0
    assert r["strict_multilink"]==0
    assert r["relaxed_multilink"]==1
    assert r["relaxed_new_multilink"]==1
    assert r["strict_link_edges"]==1
    assert r["relaxed_link_edges"]==2

def test_existing_strict_reference_remains_unchanged_and_new_gap_ratio():
    true=np.full((91,1,3,4),290.,dtype=np.float32)
    pred=true.copy()
    true[10:20,0,1,2]=310.
    pred[10:14,0,1,2]=310.;pred[15:20,0,1,2]=310.
    months=np.full(91,6,dtype=int)
    p95=np.full((12,3,4),300.,dtype=np.float32)
    latitude=np.array([28.,35.,42.])
    new=diagnostic(pred,true,months,p95,latitude)
    old=old_greedy(pred,true,months,p95,latitude)
    assert new["physical_strict_split_fraction"]==pytest.approx(old["fragmentation_rate"])
    assert new["physical_internal_gap_fraction"]==pytest.approx(1.0)
    assert new["physical_forecast_hot_coverage_on_reference_episode_days"]==pytest.approx(.9)
    for policy,key in (("optimal_0","strict_candidate_multi_link_fraction"),
                       ("optimal_shift1","relaxed_candidate_multi_link_fraction")):
        matching=diagnostic_robust(pred,true,months,p95,latitude,policy)
        assert new[key]==pytest.approx(matching["fragmentation_rate"])

def test_only_historical_sha_verified_checkpoint_source_allowed():
    with pytest.raises(ValueError,match="18 original"):
        analyze({"models":{},"checkpoint_sha256_by_arm":{}},{},{},{})

def test_invalid_native_mask_length_fails():
    with pytest.raises(ValueError,match="91-day"):
        run_stats(np.zeros(90,bool),np.zeros(90,bool))

def test_status_and_same_pixel_scope():
    assert "AWI" in STATUS and "physical" in STATUS
