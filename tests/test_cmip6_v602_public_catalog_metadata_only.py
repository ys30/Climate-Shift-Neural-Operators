"""v6.02 metadata-only discovery, no synthetic science or future-target access."""
import csv
import json
import pytest
from scripts.discover_cmip6_v602_public_catalog_new_native_day_tas import discover,run

def row(gcm,experiment,member="r1i1p1f1",grid="gn",table="day",variable="tas"):
    return {"source_id":gcm,"member_id":member,"grid_label":grid,
            "experiment_id":experiment,"table_id":table,
            "variable_id":variable,"zstore":f"gs://cmip6/{gcm}/{experiment}/{member}/{grid}"}

def fixture():
    rows=[row("NEW-GCM",x) for x in ("historical","ssp245","ssp585")]
    rows += [row("AWI-CM-1-1-MR",x) for x in ("historical","ssp245","ssp585")]
    rows += [row("OTHER",x) for x in ("historical","ssp245")]
    rows += [row("DIFFERENT-MEMBER",x,"r1i1p1f1" if x!="ssp585" else "r2i1p1f1")
             for x in ("historical","ssp245","ssp585")]
    rows += [row("monthly",x,table="Amon") for x in ("historical","ssp245","ssp585")]
    return rows

def test_new_triple_requires_three_native_day_tas_experiments():
    result=discover(fixture(),"a"*64,max_items=20)
    assert result["candidate_distinct_source_member_grid_triples"]==1
    assert result["candidates"][0]["source_id"]=="NEW-GCM"
    assert result["candidates"][0]["future_2060s_date_coverage_verified"] is False
    assert result["future_target_values_read"] is False
    assert result["new_GCM_prospective_validation_completed"] is False

def test_catalog_duplicate_zstores_do_not_create_more_independent_gcms():
    rows=fixture()+[row("NEW-GCM","ssp585")]
    r=discover(rows,"f"*64)
    assert r["candidate_distinct_source_member_grid_triples"]==1
    assert r["new_distinct_source_names_in_catalog"]==1

def test_refuse_invalid_schema_or_unbounded_catalog():
    with pytest.raises(ValueError,match="missing"):
        discover([{"source_id":"X"}],"a"*64)
    with pytest.raises(ValueError,match="Bound"):
        discover([],"a"*64,max_items=999)

def test_local_catalog_file_simulates_only_metadata(tmp_path):
    path=tmp_path/"fake_catalog.csv"
    rows=fixture()
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    result=run(tmp_path/"out",catalog_file=path)
    assert result["candidate_distinct_source_member_grid_triples"]==1
    assert (tmp_path/"out"/"v602_new_GCM_day_tas_both_SSP_CATALOG_CANDIDATES_NOT_VERIFIED.json").is_file()
