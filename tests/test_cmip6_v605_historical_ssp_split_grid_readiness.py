"""v6.05 immutable source split cross-checks; no original TAS/SSP data read."""
from copy import deepcopy
import pytest
from scripts.audit_cmip6_v605_historical_ssp_split_grid_readiness import audit

def original():
    metadata={"status":"v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY",
              "future_target_values_read":False,"candidates":[]}
    time={"status":"v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS",
          "future_tas_values_read":False,"future_temperature_tas_chunk_reads":0,
          "candidates":[]}
    for g,grid,cal in (("ACCESS-CM2",(144,192),"proleptic_gregorian"),
                       ("CESM2",(192,288),"noleap"),
                       ("CNRM-CM6-1",(128,256),"gregorian")):
        meta={};tm={}
        for case in ("historical","ssp245","ssp585"):
            n=60265 if case=="historical" else 31411
            sha=("a" if g=="ACCESS-CM2" else ("b" if g=="CESM2" else "c"))*64
            meta[case]={
                "status":"CONSOLIDATED_METADATA_READ_ONLY","metadata_sha256":sha,
                "variables":{
                    "tas":{"shape":[n,*grid],"dims":["time","lat","lon"],"units":"K"},
                    "time":{"shape":[n],"calendar":cal},
                }}
            start="1850-01-01" if case=="historical" else "2015-01-01"
            end=("2015-01-01" if g=="CESM2" else "2014-12-31") if case=="historical" else "2100-12-31"
            tm[case]={"status":"TIME_COORDINATE_READ_ONLY_VERIFIED",
                "zmetadata_SHA256":sha,"first_date":start,"last_date":end,
                "time_values":n,"native_calendar":cal,
                "one_native_day_spacing_verified":True,
                "all_2060s_calendar_years_full":case!="historical" and
                    (g!="ACCESS-CM2" or case!="ssp585")}
        metadata["candidates"].append({
            "source_id":g,"member_id":"r1i1p1f1","grid_label":"gn",
            "experiment_metadata":meta})
        time["candidates"].append({"source_id":g,"member_id":"r1i1p1f1",
                 "grid_label":"gn","experiments":tm,
                 "both_future_SSP_2060s_complete":g!="ACCESS-CM2"})
    return metadata,time

def test_original_two_new_gcms_temporally_ready_one_overlap():
    a,b=original()
    r=audit(a,b)
    assert r["candidate_GCMs"]==3
    assert r["complete_2060s_pair_count"]==2
    assert r["historical_2015_boundary_overlap_GCMs"]==["CESM2"]
    assert r["source_temperature_chunk_read_count"]==0
    assert r["old_FNO_frozen_checkpoint_cross_grid_transfer_authenticated"] is False
    assert r["prospective_frozen_policy_validation_claimed"] is False

def test_metadata_temporal_array_length_mismatch_fails_closed():
    a,b=original()
    a["candidates"][1]["experiment_metadata"]["historical"]["variables"]["tas"]["shape"][0]+=1
    with pytest.raises(ValueError,match="shape"):
        audit(a,b)

def test_cross_source_checksum_mismatch_fails_closed():
    a,b=original()
    b["candidates"][0]["experiments"]["ssp245"]["zmetadata_SHA256"]="0"*64
    with pytest.raises(ValueError,match="identity"):
        audit(a,b)

def test_missing_CESM_history_rejected():
    a,b=original()
    b["candidates"][1]["experiments"]["historical"]["last_date"]="1980-01-01"
    with pytest.raises(ValueError,match="Historical timeline"):
        audit(a,b)
