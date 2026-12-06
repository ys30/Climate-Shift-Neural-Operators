"""v6.03: inspect bounded consolidated Zarr METADATA of new GCM candidate stores.

This may download public .zmetadata ONLY; never any Zarr array chunks,
time-coordinate values, climate temperatures, model targets or checkpoints.
Output is a SOURCE CANDIDATE screen, not verified calendar-year coverage
or a new FNO forecast evaluation.
"""
from __future__ import annotations
import argparse, hashlib, json, urllib.request
from pathlib import Path
from urllib.parse import urlparse

STATUS="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
TARGET_GCMS=("ACCESS-CM2","CESM2","CNRM-CM6-1")
EXPERIMENTS=("historical","ssp245","ssp585")
MAX_BYTES=24_000_000

def select_candidates(catalog):
    if catalog.get("status")!="v602_PUBLIC_CATALOG_METADATA_ONLY_CANDIDATE_DISCOVERY_NO_TEMPERATURE_READ":
        raise ValueError("Requires original v6.02 public CSV catalog-only source")
    if catalog.get("future_target_values_read") is not False:
        raise ValueError("Do not analyze previously opened target-valued source")
    choices=[]
    for name in TARGET_GCMS:
        matches=[r for r in catalog.get("candidates",[]) if r.get("source_id")==name]
        if not matches:
            raise ValueError(f"No source-catalogued complete source triple for {name}")
        choices.append(sorted(matches,key=lambda r:(r["member_id"],r["grid_label"]))[0])
    return choices

def public_zmetadata_url(zstore):
    prefix="gs://cmip6/"
    if not isinstance(zstore,str) or not zstore.startswith(prefix):
        raise ValueError("Only allow original public Pangeo gs://cmip6/ datasets")
    remainder=zstore[len(prefix):].strip("/")
    if any(part in (".","..","") for part in remainder.split("/")):
        raise ValueError("Invalid public source path")
    return "https://storage.googleapis.com/cmip6/"+remainder+"/.zmetadata"

def read_zmetadata(url,max_bytes=MAX_BYTES):
    if not url.startswith("https://storage.googleapis.com/cmip6/") or not url.endswith("/.zmetadata"):
        raise ValueError("Only public original cmip6 consolidated metadata URLs are allowed")
    with urllib.request.urlopen(url,timeout=50) as f:
        payload=f.read(max_bytes+1)
    if len(payload)>max_bytes:
        raise ValueError("Public consolidated metadata exceeds bound")
    return payload

def parse_metadata(payload):
    z=json.loads(payload)
    metadata=z.get("metadata")
    if not isinstance(metadata,dict) or z.get("zarr_consolidated_format")!=1:
        raise ValueError("Not a valid consolidated original Zarr v2 metadata")
    out={"consolidated_zarr_v2":True,"metadata_sha256":hashlib.sha256(payload).hexdigest(),
         "metadata_bytes":len(payload),"dimensions":{},
         "variables":{},"native_coordinate_values_read":False,
         "future_temperature_values_read":False}
    root=metadata.get(".zattrs",{})
    out["root_attrs"]={k:root.get(k) for k in ("source_id","experiment_id","variant_label",
        "grid_label","table_id","variable_id","frequency","activity_id","institution_id") if k in root}
    for var in ("tas","time","lat","lon","latitude","longitude"):
        attrs=metadata.get(var+"/.zattrs",{})
        arr=metadata.get(var+"/.zarray")
        if arr is None:continue
        dims=attrs.get("_ARRAY_DIMENSIONS",[])
        out["variables"][var]={
            "shape":arr.get("shape"),"chunks":arr.get("chunks"),
            "dtype":arr.get("dtype"),"compressor_declared":arr.get("compressor") is not None,
            "dims":dims,"units":attrs.get("units"),
            "calendar":attrs.get("calendar"),
            "standard_name":attrs.get("standard_name"),
            "long_name":attrs.get("long_name"),
        }
    if "tas" not in out["variables"] or "time" not in out["variables"]:
        raise ValueError("Consolidated store missing tas and time metadata")
    t=out["variables"]["time"]
    v=out["variables"]["tas"]
    if not (len(t["shape"])==1 and len(v["shape"])>=3 and
            t["shape"][0] in v["shape"] and "time" in v["dims"]):
        raise ValueError("Native daily tas time shape is inconsistent")
    return out

def inspect(catalog,loader=read_zmetadata):
    selected=select_candidates(catalog)
    result=[]
    for candidate in selected:
        experiments={}
        for experiment in EXPERIMENTS:
            store=candidate["catalog_zstores_by_experiment"][experiment]
            url=public_zmetadata_url(store)
            try:
                source=loader(url)
                parsed=parse_metadata(source)
                entry={"status":"CONSOLIDATED_METADATA_READ_ONLY","metadata_url":url,**parsed}
            except Exception as exc:
                # Fail closed per store, allowing useful metadata for the others.
                entry={"status":"METADATA_UNAVAILABLE_OR_INVALID",
                       "metadata_url":url,"failure_type":type(exc).__name__,
                       "failure_summary":str(exc)[:180],
                       "forecast_source_approved":False}
            experiments[experiment]=entry
        complete=all(v["status"]=="CONSOLIDATED_METADATA_READ_ONLY" for v in experiments.values())
        result.append({"source_id":candidate["source_id"],
                       "member_id":candidate["member_id"],
                       "grid_label":candidate["grid_label"],
                       "all_three_zarr_consolidated_metadata_read":complete,
                       "experiment_metadata":experiments,
                       "original_2060s_coverage_verified":False,
                       "independent_new_GCM_blindness_verified":False,
                       "new_FNO_checkpoint_compatible_verified":False,
                       "forecast_skill_evaluated":False})
    return {
       "status":STATUS,"metadata_candidate_GCM_count":len(result),
       "metadata_three_experiment_complete_GCM_count":sum(
           x["all_three_zarr_consolidated_metadata_read"] for x in result),
       "candidate_source_names":list(TARGET_GCMS),"candidates":result,
       "future_target_values_read":False,
       "native_time_coordinate_chunk_values_read":False,
       "future_calendar_year_2060_to_2069_coverage_proven":False,
       "new_source_original_tas_chunk_sha256_verified":False,
       "forecast_model_run_executed":False,
       "original_old_three_GCMs_reused_as_new_blind_GCM":False,
       "eligibility_to_claim_prospective_SSP_validation":False,
       "next_gate":"Acquire verified native time-coordinate coverage, source ownership and original model/checkpoint grid compatibility BEFORE any forecast evaluation"
    }

def run(v602_source,outdir):
    source=Path(v602_source)
    original=json.loads(source.read_text())
    r=inspect(original)
    r["v602_catalog_candidate_artifact_SHA256"]=hashlib.sha256(source.read_bytes()).hexdigest()
    out=Path(outdir)
    if out.exists():raise FileExistsError("No overwrite of original source-gated metadata")
    out.mkdir(parents=True)
    (out/"v603_three_new_GCM_original_Zarr_METADATA_ONLY_screen.json").write_text(
        json.dumps(r,indent=2,allow_nan=False)+"\n")
    return r

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v602-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    s=run(a.v602_source,a.output_dir)
    print(json.dumps({k:v for k,v in s.items() if k!="candidates"},indent=2))
