"""v5.43 source-locked three GCM seeded episode audit (synthetic integrity tests only)."""
import csv
from copy import deepcopy
import pytest
from scripts.audit_cmip6_v543_three_gcm_episodes import (
    audit,write,SOURCES,METRICS,COUNT_TOL,STATUS)

def sample():
    reports={}
    for g,(gcm,status,_run) in SOURCES.items():
        rows=[]
        for year in (2040,2050):
            for scenario in ("ssp245","ssp585"):
                for model,weight,seed in [("persistence",None,None)]+[
                    ("fno",weight,seed) for weight in (1,4) for seed in (11,22,33)
                ]:
                    if model=="persistence":
                        obs,prd,matched,fragmented,interior=100.,100.,80.,4.,76.
                    elif weight==1:
                        obs,prd,matched,fragmented,interior=100.,100.,60.,12.,55.
                    else:
                        obs,prd,matched,fragmented,interior=100.,100.,70.,9.,65.
                    r={
                        "year":year,"scenario":scenario,"model":model,
                        "historical_multiplier":weight,"seed":seed,
                        "area_weighted_observed_episodes":obs,
                        "area_weighted_forecast_episodes":prd,
                        "area_weighted_matched_episodes":matched,
                        "area_weighted_fragmented_true_episodes":fragmented,
                        "area_weighted_matched_interior_episodes":interior,
                        "area_weighted_boundary_censored_true_episodes":10.,
                        "area_weighted_boundary_censored_predicted_episodes":8.,
                        "episode_recall":matched/obs,
                        "episode_precision":matched/prd,
                        "fragmentation_rate":fragmented/obs,
                        "mean_matched_interior_duration_bias_days":-1.,
                        "mean_matched_interior_duration_absolute_error_days":2.,
                        "mean_matched_interior_onset_lag_days":.5,
                        "three_day_event_day_recall":.5 if model=="fno" else .8,
                        "three_day_event_day_precision":.7,
                    }
                    rows.append(r)
        reports[g]={
            "status":status,"source_model":gcm,
            "independent_GCM_count":1,"years":[2040,2050],
            "scenarios":["ssp245","ssp585"],
            "three_day_reference_reproduced":True,"ssp_fitted":False,
            "original_frozen_checkpoint_count":18,
            "original_frozen_checkpoint_sha":{f"check_{i}":str(i) for i in range(18)},
            "records":rows,
        }
    return reports

def test_source_locked_complete_84_rows_and_12_pairs():
    r=audit(sample())
    assert r["status"]==STATUS
    assert r["independent_GCM_count"]==3
    assert len(r["original_84_episode_rows"])==84
    assert len(r["paired_12_GCM_year_SSP_episode_findings"])==12
    assert len(r["three_independent_GCM_descriptive_summaries"])==3
    assert r["direction_counts"]["persistence_recall_advantage"]["positive"]==12
    assert r["direction_counts"]["fno_4x_recall_gain"]["positive"]==12
    assert r["direction_counts"]["fno_1x_fragmentation_increase_vs_persistence"]["positive"]==12

def test_missing_seed_rejected():
    d=sample();d["AWI"]["records"].pop()
    with pytest.raises(ValueError,match="Missing, duplicate"):audit(d)

def test_tampered_episode_numerator_rejected():
    d=sample();d["BCC"]["records"][0]["episode_recall"]=.99
    with pytest.raises(ValueError,match="recall/fragmentation"):audit(d)

def test_tampered_checkpoint_reproduction_rejected():
    d=sample();d["CAMS"]["three_day_reference_reproduced"]=False
    with pytest.raises(ValueError,match="source"):audit(d)

def test_boundary_and_undefined_interior_duration_protected():
    d=sample();r=d["AWI"]["records"][0]
    r["area_weighted_matched_interior_episodes"]=0.
    r["mean_matched_interior_duration_bias_days"]=None
    r["mean_matched_interior_duration_absolute_error_days"]=None
    r["mean_matched_interior_onset_lag_days"]=None
    result=audit(d)
    assert len(result["paired_12_GCM_year_SSP_episode_findings"])==12
    d=sample();d["AWI"]["records"][0]["area_weighted_matched_interior_episodes"]=0.
    with pytest.raises(ValueError,match="duration/onset"):audit(d)

def test_scientific_source_original_report_and_three_csv_tables(tmp_path):
    report=audit(sample());out=tmp_path/"audit"
    write(report,out)
    for filename,n in (
        ("v543_84_original_seed_episode_rows.csv",84),
        ("v543_12_paired_episode_cases.csv",12),
        ("v543_three_GCM_episode_summary.csv",3),
    ):
        with (out/filename).open() as f:
            assert len(list(csv.DictReader(f)))==n
    note=(out/"E1_v543_episode_manuscript_evidence.md").read_text()
    assert "not tracked spatial heatwave objects" in note
    assert "No p-values" in note
    with pytest.raises(FileExistsError):write(report,out)
