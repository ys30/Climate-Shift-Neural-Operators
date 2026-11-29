"""E1 v5.56: three independent GCM frozen physical gap audit integrity."""
import csv
from copy import deepcopy
import pytest
from scripts.audit_cmip6_v556_three_gcm_physical_gaps import audit,save,SOURCES,FIELDS,STATUS

def samples():
    # Source audit is metadata-only: construct fixed physically valid records.
    # Do not import torch-native AWI predictors in the independent audit tests.
    m={
        "area_weighted_observed_episodes":15.0,
        "physical_strict_split_fraction":0.20,
        "physical_internal_gap_fraction":0.28,
        "physical_internal_gap_days_per_observed_episode":0.45,
        "physical_forecast_hot_coverage_on_reference_episode_days":0.75,
        "strict_candidate_multi_link_fraction":0.20,
        "relaxed_candidate_multi_link_fraction":0.35,
        "relaxed_new_candidate_multi_link_fraction":0.15,
        "strict_candidate_links_per_observed_episode":1.1,
        "relaxed_candidate_links_per_observed_episode":1.45,
    }
    out={}
    for name,(gcm,status,run) in SOURCES.items():
        rows=[]
        for year in (2040,2050):
            for ssp in ("ssp245","ssp585"):
                for model,multiplier,seeds in (("persistence",None,(None,)),
                                               ("fno",1,(11,22,33)),
                                               ("fno",4,(11,22,33))):
                    rows.extend({"year":year,"scenario":ssp,"model":model,
                        "historical_multiplier":multiplier,"seed":seed,**deepcopy(m)}
                        for seed in seeds)
        out[name]={"status":status,"source_model":gcm,
            "original_source_run":{"AWI":46176510328,"BCC":46179190363,"CAMS":46208969647}[name],
            "original_v"+{"AWI":"546","BCC":"547","CAMS":"548"}[name]+
              "_policies_and_event_day_metrics_reproduced":True,
            "original_historical_checkpoint_sha":{str(i):"a"*64 for i in range(18)},
            "original_historical_checkpoint_count":18,
            "independent_GCM_count":1,"ssp_fitted":False,
            "years":[2040,2050],"scenarios":["ssp245","ssp585"],"records":rows}
    return out

def test_exact_three_source_audit_and_correlation_counts():
    d=audit(samples())
    assert d["status"]==STATUS and d["independent_GCM_count"]==3
    assert len(d["original_source_rows"])==84
    assert len(d["paired_12_physical_gap_cases"])==12
    assert len(d["three_GCM_case_descriptive_summary"])==3
    assert all(sum(s.values())==12 for s in d["direction_counts"].values())

def test_reject_corrupt_checkpoint_source():
    d=samples();d["CAMS"]["original_historical_checkpoint_sha"]={}
    with pytest.raises(ValueError,match="provenance"):audit(d)

def test_reject_missing_seed_or_wrong_source():
    d=samples();d["BCC"]["records"].pop()
    with pytest.raises(ValueError,match="28"):audit(d)
    d=samples();d["AWI"]["original_source_run"]=999
    with pytest.raises(ValueError,match="provenance"):audit(d)

def test_reject_changed_strict_split_without_matching_basis():
    d=samples();d["AWI"]["records"][0]["physical_strict_split_fraction"]=0.99
    with pytest.raises(ValueError,match="Mismatch"):audit(d)

def test_results_and_summary_written(tmp_path):
    result=audit(samples());p=tmp_path/"result";save(result,p)
    assert (p/"v556_three_GCM_physical_gaps.json").exists()
    with (p/"v556_12_GCM_physical_gap_cases.csv").open() as f:
        assert len(list(csv.DictReader(f)))==12
    with (p/"v556_three_GCM_physical_gap_summary.csv").open() as f:
        assert len(list(csv.DictReader(f)))==3
    with pytest.raises(FileExistsError):save(result,p)

def test_valid_equal_new_and_total_relaxed_multi_link_is_accepted():
    # Strict multi-links can be zero: all relaxed links may be NEW.
    # Equality is mathematically valid and must not trigger the subset gate.
    d=samples()
    for name in d:
        for row in d[name]["records"]:
            row["physical_strict_split_fraction"]=0.0
            row["strict_candidate_multi_link_fraction"]=0.0
            row["relaxed_candidate_multi_link_fraction"]=0.15
            row["relaxed_new_candidate_multi_link_fraction"]=0.15
    result=audit(d)
    assert result["independent_GCM_count"]==3

def test_new_relaxed_subset_exceeding_total_is_rejected():
    d=samples()
    d["AWI"]["records"][0]["relaxed_new_candidate_multi_link_fraction"]=0.36
    with pytest.raises(ValueError,match="New relaxed matching links exceed"):
        audit(d)
