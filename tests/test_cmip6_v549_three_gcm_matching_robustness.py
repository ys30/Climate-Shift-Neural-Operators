"""Source-frozen v5.49 three-GCM episode matching robustness integrity tests."""
from copy import deepcopy
import csv
import pytest
from scripts.audit_cmip6_v549_three_gcm_matching_robustness import audit,write,SOURCES,POLICIES,STATUS
from tests.test_cmip6_v543_three_gcm_episodes import sample as seed_reports

def fixture():
    old=seed_reports()
    out={}
    for name,(gcm,status,_run,gate) in SOURCES.items():
        original=old[name]
        rows=[]
        for r in original["records"]:
            p={k:r[k] for k in (
                "episode_recall","episode_precision","fragmentation_rate",
                "mean_matched_interior_duration_bias_days",
                "mean_matched_interior_duration_absolute_error_days",
                "mean_matched_interior_onset_lag_days",
                "area_weighted_matched_episodes","area_weighted_observed_episodes",
                "area_weighted_forecast_episodes","area_weighted_matched_interior_episodes"
            )}
            rows.append({"year":r["year"],"scenario":r["scenario"],"model":r["model"],
                "historical_multiplier":r["historical_multiplier"],"seed":r["seed"],
                "policies":{policy:deepcopy(p) for policy in POLICIES}})
        out[name]={
            "status":status,"source_model":gcm,"independent_GCM_count":1,
            "years":[2040,2050],"scenarios":["ssp245","ssp585"],
            "original_frozen_checkpoint_count":18,
            "original_frozen_checkpoint_sha":original["original_frozen_checkpoint_sha"],
            "original_three_day_event_day_metrics_reproduced":True,
            gate:True,"ssp_fitted":False,"policies":list(POLICIES),"records":rows,
        }
    return out

def test_84_source_rows_36_policy_pairs_three_members():
    r=audit(fixture())
    assert r["status"]==STATUS
    assert r["independent_GCM_members"]==3 and r["paired_policy_comparisons"]==36
    assert len(r["original_84_source_rows"])==84
    assert len(r["GCM_policy_summaries"])==9
    for p in POLICIES:
        assert r["policy_direction_counts"][p]["persistence_minus_fno_1x_recall_pp"]["positive"]==12

def test_missing_original_reference_reproduction_rejected():
    d=fixture();d["BCC"]["original_v541_zero_tolerance_episode_metrics_reproduced"]=False
    with pytest.raises(ValueError,match="source"):audit(d)

def test_missing_original_seed_rejected():
    d=fixture();d["CAMS"]["records"].pop()
    with pytest.raises(ValueError,match="seed"):audit(d)

def test_policy_missing_rejected():
    d=fixture();d["AWI"]["records"][0]["policies"].pop("optimal_0")
    with pytest.raises(ValueError,match="policy"):audit(d)

def test_source_recall_tampering_rejected():
    d=fixture();d["AWI"]["records"][0]["policies"]["greedy_0"]["episode_recall"]=.999
    with pytest.raises(ValueError,match="recall"):audit(d)

def test_36_case_table_and_report(tmp_path):
    r=audit(fixture());out=tmp_path/"result"
    write(r,out)
    with (out/"v549_36_matching_policy_cases.csv").open() as f:
        assert len(list(csv.DictReader(f)))==36
    with (out/"v549_9_GCM_policy_summary.csv").open() as f:
        assert len(list(csv.DictReader(f)))==9
    with pytest.raises(FileExistsError):write(r,out)
