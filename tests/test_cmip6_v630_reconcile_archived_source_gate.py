"""Synthetic strict test cases, not future SSP evaluations."""
import copy
import pytest
from scripts.audit_cmip6_v630_reconcile_archived_source_gate import reconcile

def mock():
    names=[("ACCESS-CM2","r1i1p1f1","gn",144,192,False),
           ("CESM2","r10i1p1f1","gn",192,288,True),
           ("CNRM-CM6-1","r1i1p1f2","gr",128,256,True)]
    a={"status":"v605_SOURCE_LOCKED_HISTORICAL_CANDIDATE_SPLIT_AND_NATIVE_GRID_READINESS_ONLY",
       "complete_2060s_pair_count":2,"historical_2015_boundary_overlap_GCMs":["CESM2"],
       "source_temperature_chunk_read_count":0,"new_SSP_forecast_scored":False,
       "original_SSP_independent_access_history_approved":False,
       "source_rows":[{"GCM":n,"member_id":m,"grid_label":g,"native_lat":lat,"native_lon":lon,
        "both_2060s_source_time_coordinate_complete":ready,
        "SSP245_2060s_complete":ready,"SSP585_2060s_complete":ready,
        "Historical_SSP245_source_date_overlap_at_Historical_end":n=="CESM2"} for n,m,g,lat,lon,ready in names]}
    b={"status":"BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE",
       "source_inventory_candidates":0,"future_ssp_temperature_arrays_read":0,
       "future_skill_claimed":False,"independent_prospective_validation_established":False,
       "retraining_allowed":False,"gcm_policy":{"CESM2":{"member":"r10i1p1f1","grid":"gn","coarse_shape":[24,36]},
       "CNRM-CM6-1":{"member":"r1i1p1f2","grid":"gr","coarse_shape":[16,32]}},
       "fno_offset_kelvin":{"CESM2":0.0,"CNRM-CM6-1":0.0}}
    return a,b

def test_metadata_ready_does_not_equal_future_test():
    a,b=mock()
    d=reconcile(a,b)
    assert d["number_timeline_ready"]==2
    assert d["number_independently_prospective_ready"]==0
    assert d["future_ssp_tas_chunk_reads"]==0
    assert d["new_SSP_skill_established"] is False
    assert d["future_data_download_authorized"] is False

@pytest.mark.parametrize("mod",["overlap","scenario","member","offset","access"])
def test_tampered_metadata_or_policy_fails_closed(mod):
    a,b=mock()
    if mod=="overlap":a["historical_2015_boundary_overlap_GCMs"]=[]
    if mod=="scenario":a["source_rows"][1]["SSP585_2060s_complete"]=False
    if mod=="member":a["source_rows"][2]["member_id"]="unknown"
    if mod=="offset":b["fno_offset_kelvin"]["CESM2"]=.5
    if mod=="access":b["source_inventory_candidates"]=1
    with pytest.raises(ValueError):reconcile(a,b)
