"""v6.01: prospectivity requires new source + full paired pathways + no lookahead."""
from copy import deepcopy
import json
import pytest
from scripts.preflight_cmip6_v601_new_ssp_source_access import preflight,run

def candidate(scenario="ssp245"):
    return {
      "source_id":"NEW-GCM-uninspected","member_id":"r1i1p1f1","grid_label":"gn",
      "table_id":"day","variable_id":"tas","scenario":scenario,
      "year_start":2060,"year_end":2069,"calendar":"365_day","units":"K",
      "native_lat_count":30,"native_lon_count":60,
      "dataset_uri":"gs://candidate/original/future/tas",
      "catalog_provenance":"independent source catalog provenance required",
      "original_source_data_sha256":"a"*64,
      "access_history_attestation":{
        "future_target_data_opened_for_model_selection":False,
        "future_target_data_opened_for_threshold_fitting":False,
        "future_target_data_opened_for_researcher_inspection":False,
        "attestation_basis":"hypothetical future external independently audited access log"}
    }

def test_empty_candidate_inventory_is_blocked_not_prospective_pass():
    result=preflight({"candidate_datasets":[]})
    assert result["status"]=="BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE"
    assert result["prospective_SSP_skill_established"] is False
    assert result["source_data_SHA256_actually_verified"] is False

def test_new_source_both_pathways_only_metadata_stage():
    x=preflight({"candidate_datasets":[candidate("ssp245"),candidate("ssp585")]})
    assert x["new_paired_GCM_realizations_with_two_SSP_paths"]==1
    assert x["status"]=="CANDIDATE_METADATA_ONLY_NOT_DATA_VERIFIED"
    assert x["prospective_SSP_test_executed"] is False
    assert x["access_history_independently_verified"] is False

@pytest.mark.parametrize("change",[
    {"source_id":"AWI-CM-1-1-MR"},
    {"year_start":2040,"year_end":2050},
    {"year_start":2060,"year_end":2063},
    {"variable_id":"tasmax"},
    {"units":"Celsius"},
    {"original_source_data_sha256":"BAD"},
    {"calendar":"unknown"},
])
def test_not_a_new_untouched_native_daily_source(change):
    c=candidate()
    c.update(change)
    assert preflight({"candidate_datasets":[c,candidate("ssp585")]})[
        "new_paired_GCM_realizations_with_two_SSP_paths"]==0

def test_access_history_unknown_or_exposed_must_fail_closed():
    for key in (
      "future_target_data_opened_for_model_selection",
      "future_target_data_opened_for_threshold_fitting",
      "future_target_data_opened_for_researcher_inspection"):
        c=candidate()
        c["access_history_attestation"][key]=True
        x=preflight({"candidate_datasets":[c,candidate("ssp585")]})
        assert x["new_paired_GCM_realizations_with_two_SSP_paths"]==0
        c["access_history_attestation"].pop(key)
        x=preflight({"candidate_datasets":[c,candidate("ssp585")]})
        assert x["new_paired_GCM_realizations_with_two_SSP_paths"]==0

def test_distinct_ensemble_or_calendar_cannot_be_paired():
    a,b=candidate("ssp245"),candidate("ssp585")
    b["member_id"]="r2i1p1f1"
    assert preflight({"candidate_datasets":[a,b]})[
        "new_paired_GCM_realizations_with_two_SSP_paths"]==0

def test_actual_empty_source_preflight_artifact_is_blocked(tmp_path):
    p=tmp_path/"candidate.json"
    p.write_text(json.dumps({"candidate_datasets":[]}))
    out=run(p,tmp_path/"out")
    assert out["status"]=="BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE"
    assert out["prospective_SSP_test_executed"] is False
    with pytest.raises(FileExistsError):
        run(p,tmp_path/"out")
