"""E1 v6.10 stratified 6-year/2-GCM source-audited Historical JJA QC.

Full contiguous original Historical JJA days in train years 1980,1992,2004
and checkpoint-validation years 2005,2010,2014. No FNO training or SSP
data read. Replays exact v6.09 original 1980 and 2005 results/chunk SHAs,
and collects per-year daily Persistence QC without imputation or tuning.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v609_full_historical_jja_persistence import (
    GCMS,get_calendar_day_count,original_chunk,evaluate_summer,
    tas_url,fetch_tas_chunk,read_zmetadata,parse_metadata,MAX_CHUNK_BYTES
)

STATUS="v610_TWO_GCM_STRATIFIED_12_HISTORICAL_JJA_COHORTS_NO_TRAIN"
YEARS=(1980,1992,2004,2005,2010,2014)
TRAIN=(1980,1992,2004)
VALID=(2005,2010,2014)
MAX_SOURCE_CHUNKS=24

def audit(v603,v604,v605,v606,v607,v608,v609,
          loader=fetch_tas_chunk,metadata_loader=read_zmetadata):
    if (v609.get("status")!="v609_ORIGINAL_TWO_GCM_TWO_COMPLETE_HISTORICAL_SUMMERS_PERSISTENCE_NO_FNO"
        or v609.get("complete_original_Historical_JJA_windows")!=4
        or v609.get("original_July_4_windows_exactly_replayed") is not True
        or v609.get("future_SSP_tas_chunks_read")!=0
        or v608.get("original_v607_four_July_windows_exactly_replayed") is not True
        or v606.get("SSP_tas_chunks_read")!=0
        or v605.get("complete_2060s_pair_count")!=2
        or v604.get("future_tas_values_read") is not False
        or v603.get("future_target_values_read") is not False):
        raise ValueError("Original full JJA source evidence not verified")
    first={x["source_id"]:x for x in v603["candidates"]}
    coord={x["source_id"]:x for x in v604["candidates"]}
    prior={(r["GCM"],r["Historical_year"]):r for r in v609["rows"]}
    if len(prior)!=4:raise ValueError("v6.09 must contain four distinct source cohorts")
    compressed={};computed={};results=[]
    for g in GCMS:
        src=first[g]
        meta=src["experiment_metadata"]["historical"]
        blob=metadata_loader(meta["metadata_url"])
        if hashlib.sha256(blob).hexdigest()!=meta["metadata_sha256"]:
            raise ValueError("Historical original metadata SHA differs")
        parse_metadata(blob)
        z=json.loads(blob)["metadata"]["tas/.zarray"]
        t=coord[g]["experiments"]["historical"]
        if (t["status"]!="TIME_COORDINATE_READ_ONLY_VERIFIED" or
            t["zmetadata_SHA256"]!=meta["metadata_sha256"] or
            z["shape"][0]!=t["time_values"]):
            raise ValueError("Original coordinates and TAS metadata mismatch")
        store=meta["metadata_url"].removesuffix("/.zmetadata").replace(
          "https://storage.googleapis.com/cmip6/","gs://cmip6/",1)
        for yr in YEARS:
            n0,n1=get_calendar_day_count(t["first_date"],t["native_calendar"],yr)
            if n1>=z["shape"][0]:raise ValueError("Historical source JJA range insufficient")
            k0=n0//z["chunks"][0];k1=n1//z["chunks"][0]
            pieces=[];sources=[]
            for k in range(k0,k1+1):
                url=tas_url(store,k)
                if url not in compressed:
                    if len(compressed)>=MAX_SOURCE_CHUNKS:
                        raise ValueError("Original bounded Historical source read budget exceeded")
                    raw=loader(url)
                    if not isinstance(raw,bytes) or len(raw)>MAX_CHUNK_BYTES:
                        raise ValueError("Original source compressed chunk invalid or oversize")
                    compressed[url]=(raw,hashlib.sha256(raw).hexdigest())
                raw,sha=compressed[url]
                if url not in computed:
                    computed[url]=original_chunk(raw,z)
                start=max(n0,k*z["chunks"][0])
                end=min(n1+1,(k+1)*z["chunks"][0])
                if end>start:
                    pieces.append(computed[url][start-k*z["chunks"][0]:end-k*z["chunks"][0]])
                    sources.append({"chunk_index":k,"original_SHA256":sha})
            data=np.concatenate(pieces,axis=0)
            metrics=evaluate_summer(data)
            if (g,yr) in prior:
                old=prior[(g,yr)]
                for name in ("JJA_Persistence_RMSE_K","JJA_Persistence_MAE_K"):
                    if abs(metrics[name]-old[name])>1e-10:
                        raise ValueError("v6.09 full original JJA metric did not source-replay")
                if sources!=old["original_source_Historical_chunks"]:
                    raise ValueError("Original v6.09 JJA source chunks changed")
            results.append({
                "GCM":g,"member_id":src["member_id"],
                "grid_label":src["grid_label"],
                "Historical_year":yr,
                "predeclared_cohort":"train_1980_2004" if yr in TRAIN else "checkpoint_validation_2005_2014",
                "original_native_calendar":t["native_calendar"],
                "original_Historical_tas_source_chunks":sources,
                "v609_original_full_JJA_replayed":yr in (1980,2005),
                **metrics
            })
    if len(results)!=12 or {r["Historical_year"] for r in results}!=set(YEARS):
        raise ValueError("Missing predeclared twelve full Historical summer cohorts")
    return {
        "status":STATUS,"source_GCM_count":2,
        "source_GCMs":list(GCMS),
        "predeclared_Historical_train_years":list(TRAIN),
        "predeclared_Historical_checkpoint_years":list(VALID),
        "original_full_Historical_JJA_cohorts":12,
        "original_v609_four_summers_exactly_source_replayed":True,
        "original_unique_Historical_source_binary_chunks":len(compressed),
        "rows":results,
        "SSP_future_TAS_chunks_read":0,
        "future_SSP_temperature_values_opened":False,
        "full_Historical_35_year_training_and_validation_data_qualified":False,
        "new_FNO_trained":False,
        "SSP_independent_blind_eval_executed":False,
        "source_target_2060s_prospective_skill_established":False
    }

def run(paths,outdir):
    keys=("v603","v604","v605","v606","v607","v608","v609")
    p={k:Path(paths[k]) for k in keys}
    data={k:json.loads(p[k].read_text()) for k in keys}
    for k in keys[:-1]:
        if data["v609"].get("source_json_SHA256",{}).get(k)!=hashlib.sha256(p[k].read_bytes()).hexdigest():
            raise ValueError(f"Original v6.09 source SHA chain mismatch: {k}")
    report=audit(*(data[k] for k in keys))
    report["immutable_source_manifest_SHA256"]={
        k:hashlib.sha256(p[k].read_bytes()).hexdigest() for k in keys}
    o=Path(outdir)
    if o.exists():raise FileExistsError("Cannot overwrite frozen Historical source audit")
    o.mkdir(parents=True)
    (o/"v610_two_GCM_12_original_Historical_JJA_year_strata_ONLY.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v605","v606","v607","v608","v609"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    r=run({k:getattr(args,k+"_source") for k in ("v603","v604","v605","v606","v607","v608","v609")},
          args.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))
