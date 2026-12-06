"""v6.02: bounded read-only discovery of additional native day/tas CMIP6 GCMs.

Reads only public Pangeo/ESGF CSV *catalog metadata* for three experiment
labels; never opens a zarr store, a future array, any future target values,
or an existing FNO checkpoint. Found models remain CANDIDATES, not tested,
authenticated, unseen, independent blind source cohorts.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,urllib.request
from collections import defaultdict
from pathlib import Path

CATALOG_URL="https://storage.googleapis.com/cmip6/cmip6-zarr-consolidated-stores.csv"
EXCLUDE=("AWI-CM-1-1-MR","BCC-CSM2-MR","CAMS-CSM1-0")
EXPERIMENTS=("historical","ssp245","ssp585")
FIELDS=("source_id","member_id","grid_label","experiment_id","table_id","variable_id","zstore")
STATUS="v602_PUBLIC_CATALOG_METADATA_ONLY_CANDIDATE_DISCOVERY_NO_TEMPERATURE_READ"

def discover(rows,source_sha256,max_items=20):
    if not isinstance(max_items,int) or not 1<=max_items<=100:
        raise ValueError("Bound requested catalog output")
    if not isinstance(source_sha256,str) or len(source_sha256)!=64:
        raise ValueError("Original public metadata catalog fingerprint required")
    seen=set();groups=defaultdict(dict)
    matching=0
    for r in rows:
        if not all(k in r for k in FIELDS):
            raise ValueError("Pangeo public catalog missing required CMIP6 columns")
        if (r["experiment_id"] not in EXPERIMENTS or
            r["table_id"]!="day" or r["variable_id"]!="tas" or
            r["source_id"] in EXCLUDE):
            continue
        if not all(isinstance(r.get(x),str) and r[x].strip()
                   for x in ("source_id","member_id","grid_label","zstore")):
            continue
        z=r["zstore"]
        if not (z.startswith("gs://") or z.startswith("https://")):
            continue
        # No mixed ensemble/grid or double-counted versions; stable sorted
        # first catalog URL by sorted destination for reproducible inventory.
        key=(r["source_id"],r["member_id"],r["grid_label"])
        groups[key].setdefault(r["experiment_id"],set()).add(z)
        matching+=1
    found=[]
    for key,experiments in groups.items():
        if set(EXPERIMENTS).issubset(experiments):
            found.append({"source_id":key[0],"member_id":key[1],"grid_label":key[2],
                          "table_id":"day","variable_id":"tas",
                          "catalog_zstores_by_experiment":{
                            experiment:sorted(experiments[experiment])[0]
                            for experiment in EXPERIMENTS
                          },
                          "catalog_store_count_by_experiment":{
                            experiment:len(experiments[experiment])
                            for experiment in EXPERIMENTS
                          },
                          "candidate_has_both_SSP_pathways_in_catalog":True,
                          "source_bytes_SHA256_verified":False,
                          "future_2060s_date_coverage_verified":False,
                          "daily_calendar_verified":False,
                          "original_checkpoint_grid_compatibility_verified":False,
                          "prospective_uninspected_status_independently_verified":False,
                          "candidate_is_forecast_evidence":False})
    found.sort(key=lambda r:(r["source_id"],r["member_id"],r["grid_label"]))
    return {
        "status":STATUS,"catalog_url":CATALOG_URL,
        "catalog_csv_sha256":source_sha256,
        "catalog_matching_rows":matching,
        "candidate_distinct_source_member_grid_triples":len(found),
        "new_distinct_source_names_in_catalog":len(set(r["source_id"] for r in found)),
        "candidates":found[:max_items],
        "candidate_max_output":max_items,
        "truncated_candidates":max(0,len(found)-max_items),
        "excluded_previously_exposed_GCMs":list(EXCLUDE),
        "required_experiment_ids":list(EXPERIMENTS),
        "future_target_Zarr_or_binary_data_opened":False,
        "future_target_values_read":False,
        "evaluation_2060s_years_covered_proven":False,
        "new_GCM_prospective_validation_completed":False,
        "candidate_source_sha256_verified":False,
        "source_selection_policy_frozen_before_new_evaluation":False,
        "interpretation":"Discovery-only Pangeo catalog metadata; NOT a source-approved original 2060s SSP cohort.",
    }

def load_bytes(url,max_bytes=160_000_000):
    if url!=CATALOG_URL:raise ValueError("Only original published Pangeo catalog allowed")
    if not 1<=max_bytes<=160_000_000:
        raise ValueError("Catalog download memory size must be bounded")
    with urllib.request.urlopen(url,timeout=90) as response:
        data=response.read(max_bytes+1)
    if len(data)>max_bytes:raise ValueError("Catalog exceeded bounded size")
    return data

def run(output_dir,*,catalog_file=None,max_items=20):
    out=Path(output_dir)
    if out.exists():raise FileExistsError("No overwriting source catalog evidence")
    if catalog_file:
        data=Path(catalog_file).read_bytes()
    else:
        data=load_bytes(CATALOG_URL)
    import io
    reader=csv.DictReader(io.StringIO(data.decode("utf-8-sig")))
    r=discover(reader,hashlib.sha256(data).hexdigest(),max_items)
    out.mkdir(parents=True)
    (out/"v602_new_GCM_day_tas_both_SSP_CATALOG_CANDIDATES_NOT_VERIFIED.json").write_text(
        json.dumps(r,indent=2)+"\n")
    return r

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--output-dir",required=True)
    p.add_argument("--catalog-file")
    p.add_argument("--max-items",type=int,default=20)
    a=p.parse_args()
    result=run(a.output_dir,catalog_file=a.catalog_file,max_items=a.max_items)
    print(json.dumps({k:v for k,v in result.items() if k!="candidates"},indent=2))
