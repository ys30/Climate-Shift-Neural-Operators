"""v6.03: exact public .zmetadata only, never Zarr array chunks."""
import json
import pytest
from scripts.inspect_cmip6_v603_new_gcm_zarr_metadata_only import (
  TARGET_GCMS,parse_metadata,public_zmetadata_url,inspect,select_candidates
)

def catalog():
    return {"status":"v602_PUBLIC_CATALOG_METADATA_ONLY_CANDIDATE_DISCOVERY_NO_TEMPERATURE_READ",
            "future_target_values_read":False,
            "candidates":[{
              "source_id":name,"member_id":"r1i1p1f1","grid_label":"gn",
              "catalog_zstores_by_experiment":{
                experiment:f"gs://cmip6/CMIP6/ScenarioMIP/TEST/{name}/{experiment}/r1i1p1f1/day/tas/gn/v0001/"
                for experiment in ("historical","ssp245","ssp585")}
            } for name in TARGET_GCMS]}

def fake_zmetadata():
    return json.dumps({"zarr_consolidated_format":1,
       "metadata":{
         ".zattrs":{"source_id":"TEST","table_id":"day"},
         "tas/.zarray":{"shape":[3650,2,3],"chunks":[1,2,3],"dtype":"<f4"},
         "tas/.zattrs":{"_ARRAY_DIMENSIONS":["time","lat","lon"],"units":"K"},
         "time/.zarray":{"shape":[3650],"chunks":[3650],"dtype":"<f8"},
         "time/.zattrs":{"_ARRAY_DIMENSIONS":["time"],"units":"days since 2015-01-01","calendar":"noleap"}
       }}).encode()

def test_only_public_consolidated_metadata_endpoint():
    url=public_zmetadata_url(
       "gs://cmip6/CMIP6/ScenarioMIP/TEST/example/ssp585/r1i1p1f1/day/tas/gn/v1/")
    assert url.endswith("/.zmetadata")
    with pytest.raises(ValueError):
        public_zmetadata_url("gs://other/bad")
    with pytest.raises(ValueError):
        public_zmetadata_url("gs://cmip6/../secret")

def test_native_calendar_and_shape_are_metadata_not_actual_future_coverage():
    m=parse_metadata(fake_zmetadata())
    assert m["variables"]["time"]["calendar"]=="noleap"
    assert m["variables"]["tas"]["units"]=="K"
    assert m["future_temperature_values_read"] is False
    assert m["native_coordinate_values_read"] is False

def test_complete_candidate_still_not_approved():
    result=inspect(catalog(),loader=lambda url:fake_zmetadata())
    assert result["metadata_candidate_GCM_count"]==3
    assert result["metadata_three_experiment_complete_GCM_count"]==3
    assert result["future_calendar_year_2060_to_2069_coverage_proven"] is False
    assert result["forecast_model_run_executed"] is False
    assert result["eligibility_to_claim_prospective_SSP_validation"] is False

def test_missing_store_is_recorded_not_promoted_to_source_pass():
    result=inspect(catalog(),loader=lambda url:(_ for _ in ()).throw(OSError("blocked")))
    assert result["metadata_three_experiment_complete_GCM_count"]==0
    assert all(not r["all_three_zarr_consolidated_metadata_read"] for r in result["candidates"])

def test_original_catalog_must_be_source_pinned():
    c=catalog()
    c["future_target_values_read"]=True
    with pytest.raises(ValueError):
        select_candidates(c)
