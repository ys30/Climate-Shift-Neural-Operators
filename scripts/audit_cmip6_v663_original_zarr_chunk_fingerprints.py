"""v6.63 original Zarr source path/chunk forensic manifest (analysis only).

Only consumes original historical v6.03, v6.11, v6.22 and v6.13
byte-authenticated CI JSON artifacts. This does NOT establish the source
NetCDF DRS version, current live remote content, or an own DOI.
No source TAS is downloaded, no inference, no manuscript output.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

EXPECTED={"CESM2":("r10i1p1f1","gn"),
          "CNRM-CM6-1":("r1i1p1f2","gr")}
def sha(b):return hashlib.sha256(b).hexdigest()
def audit(b603,b611,b622,b613):
    a,b,c,d=(json.loads(s) for s in (b603,b611,b622,b613))
    if (a.get("status")!="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
      or b.get("status")!="v611_TWO_GCM_70_FULL_HISTORICAL_JJA_SOURCE_QC_ONLY"
      or c.get("status")!="v622_TWO_GCM_PRE1980_40_ORIGINAL_HISTORICAL_JJA_SOURCE_QC_ONLY"):
        raise ValueError("Wrong historical original-source evidence input")
    src={}
    for x in a["candidates"]:
        g=x["source_id"]
        if g not in EXPECTED:continue
        if (x["member_id"],x["grid_label"])!=EXPECTED[g]:
            raise ValueError("Wrong ensemble/grid source")
        h=x["experiment_metadata"]["historical"]
        if h["status"]!="CONSOLIDATED_METADATA_READ_ONLY":
            raise ValueError("Historical source metadata not verified")
        if not h["metadata_url"].startswith("https://storage.googleapis.com/cmip6/"):
            raise ValueError("Not original public Zarr")
        src[g]={"metadata_url":h["metadata_url"],
                "metadata_SHA256_at_original_audit":h["metadata_sha256"],
                "ensemble":x["member_id"],"grid":x["grid_label"],
                "source_type":"public Pangeo CMIP6 Zarr, NOT original ESGF NetCDF version ID"}
    if set(src)!=set(EXPECTED):raise ValueError("Missing original GCM metadata")
    rows=[];unique={}
    for name,obj,years in (("v611",b,set(range(1980,2015))),
                           ("v622",c,set(range(1960,1980)))):
        subset={}
        for x in obj["rows"]:
            g=x["GCM"];y=x["Historical_year"]
            if (g,y) in subset or g not in EXPECTED or y not in years:
                raise ValueError("Unexpected/duplicate original source year")
            subset[(g,y)]=True
            chunks=x.get("original_Historical_tas_source_chunks")
            if not chunks:raise ValueError("Missing compressed native TAS SHA")
            for ch in chunks:
                idx=ch["chunk_index"];digest=ch["original_SHA256"]
                if not isinstance(idx,int) or idx<0 or len(digest)!=64:
                    raise ValueError("Malformed original chunk SHA")
                key=(g,idx)
                if key in unique and unique[key]!=digest:
                    raise ValueError("Original chunk hash diverged across summer years")
                unique[key]=digest
            rows.append({"GCM":g,"year":y,"audit_cohort":name,
                         "compressed_tas_chunks":chunks})
        if len(subset)!=2*len(years) or {g for g,y in subset}!=set(EXPECTED):
            raise ValueError("Incomplete original summer/year coverage")
    if d.get("status") not in ("v613_FULL_HISTORICAL_JJA_TWO_GCM_FNO_FIXED_ARCHITECTURE_SOURCE_ONLY",
                              "v613_FULL_HISTORICAL_JJA_TWO_GCM_FIXED_FNO_SOURCE_VERIFIED"):
        # FNO model status is recorded verbatim, do not guess the original enum.
        if not (d.get("all_70_original_full_Historical_JJA_years_used") is True
             and d.get("SSP_future_TAS_chunks_read")==0):
            raise ValueError("Original training source provenance absent")
    if b.get("SSP_future_TAS_chunks_read")!=0 or c.get("SSP_future_TAS_chunks_read")!=0:
        raise ValueError("Historical audit was not SSP-free")
    return {
      "status":"V663_SOURCE_BACKED_ZARR_CHUNK_FINGERPRINTS_NOT_ORIGINAL_NETCDF_VERSION",
      "evidence_SHA256":{"v603":sha(b603),"v611":sha(b611),
                        "v622":sha(b622),"v613":sha(b613)},
      "original_source_metadata":src,
      "source_Historical_summer_year_count":len(rows),
      "original_unique_compressed_chunks_count":len(unique),
      "per_GCM_and_year_original_native_Zarr_compressed_chunk_fingerprints":rows,
      "original_chunk_SHA256_mapping":[{"GCM":g,"chunk_index":idx,"SHA256":digest}
                      for (g,idx),digest in sorted(unique.items())],
      "original_run_FNO_training_source_status":d.get("status"),
      "Zarr_source_paths_at_original_execution_confirmed":True,
      "byte_level_compressed_Zarr_chunks_fingerprinted_at_original_execution":True,
      "ESGF_original_NetCDF_DRS_version_verified":False,
      "live_current_Zarr_object_bytes_reverified":False,
      "upstream_CMIP6_dataset_DOI_not_own_research_DOI":True,
      "no_own_research_DOI_issued":True,
      "no_new_TAS_download_or_model_inference":True,
      "not_git_manuscript":True}
def main():
    p=argparse.ArgumentParser()
    for name in ("v603","v611","v622","v613"):
        p.add_argument("--"+name,type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    x=p.parse_args()
    out=audit(*(getattr(x,n).read_bytes() for n in ("v603","v611","v622","v613")))
    if x.output.exists():raise FileExistsError("No source overwrite")
    x.output.parent.mkdir(parents=True,exist_ok=True)
    x.output.write_text(json.dumps(out,indent=2)+"\n")
    print("PASS source manifest",out["source_Historical_summer_year_count"],
          "year records,",out["original_unique_compressed_chunks_count"],
          "distinct fingerprinted original compressed chunks; NetCDF versions NOT confirmed.")
if __name__=="__main__":main()
