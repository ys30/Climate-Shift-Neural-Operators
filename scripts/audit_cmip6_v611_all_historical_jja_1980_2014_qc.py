"""E1 v6.11 full 1980-2014 Historical JJA source quality preflight.

Full native Historical JJA daily values for 35 years x 2 GCMs. Replay the
original v6.10 twelve selected source years byte-for-byte with SHA and scores.
Historical ONLY: no future SSP TAS access, fitting, calibration or FNO.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v609_full_historical_jja_persistence import (
    GCMS,get_calendar_day_count,original_chunk,evaluate_summer,
    tas_url,fetch_tas_chunk,read_zmetadata,parse_metadata,MAX_CHUNK_BYTES
)

STATUS="v611_TWO_GCM_ALL_70_HISTORICAL_JJA_COHORTS_NO_FNO"
YEARS=tuple(range(1980,2015))
TRAIN=tuple(range(1980,2005))
VALID=tuple(range(2005,2015))
MAX_SOURCE_CHUNKS=96

def assert_original_v610_cohort_replay(metrics,sources,old):
    """Fail closed unless both score and original v6.10 compressed chunk hashes replay."""
    for name in ("JJA_Persistence_RMSE_K","JJA_Persistence_MAE_K"):
        if name not in old or abs(metrics[name]-old[name])>1e-10:
            raise ValueError("v6.10 full original JJA metric did not source-replay")
    if "original_Historical_tas_source_chunks" not in old:
        raise ValueError("v6.10 source artifact missing original Historical chunk manifest")
    if sources!=old["original_Historical_tas_source_chunks"]:
        raise ValueError("Original v6.10 JJA source chunks changed")


def audit(v603,v604,v605,v606,v607,v608,v609,v610,
          loader=fetch_tas_chunk,metadata_loader=read_zmetadata):
    if (v610.get("status")!="v610_TWO_GCM_STRATIFIED_12_HISTORICAL_JJA_COHORTS_NO_TRAIN"
        or v610.get("original_full_Historical_JJA_cohorts")!=12
        or v610.get("SSP_future_TAS_chunks_read")!=0
        or v610.get("original_v609_four_summers_exactly_source_replayed") is not True
        or v609.get("status")!="v609_ORIGINAL_TWO_GCM_TWO_COMPLETE_HISTORICAL_SUMMERS_PERSISTENCE_NO_FNO"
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
    prior={(r["GCM"],r["Historical_year"]):r for r in v610["rows"]}
    if len(prior)!=12:raise ValueError("v6.10 must contain twelve original source cohorts")
    compressed={}  # URL -> immutable SHA256 only; no all-year binary/array cache
    results=[]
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
            # Per-summer decoded cache prevents multi-GB RAM growth across 35 years.
            # Only fingerprints persist; repeated source chunks are re-fetched
            # and must reproduce the original SHA, never assumed unchanged.
            year_decoded={}
            for k in range(k0,k1+1):
                url=tas_url(store,k)
                raw=loader(url)
                if not isinstance(raw,bytes) or len(raw)>MAX_CHUNK_BYTES:
                    raise ValueError("Original source compressed chunk invalid or oversize")
                sha=hashlib.sha256(raw).hexdigest()
                if url in compressed:
                    if compressed[url]!=sha:
                        raise ValueError("Original Historical source changed between summer years")
                else:
                    if len(compressed)>=MAX_SOURCE_CHUNKS:
                        raise ValueError("Original bounded Historical source read budget exceeded")
                    compressed[url]=sha
                year_decoded[url]=original_chunk(raw,z)
                del raw
                start=max(n0,k*z["chunks"][0])
                end=min(n1+1,(k+1)*z["chunks"][0])
                if end>start:
                    pieces.append(year_decoded[url][start-k*z["chunks"][0]:end-k*z["chunks"][0]])
                    sources.append({"chunk_index":k,"original_SHA256":sha})
            data=np.concatenate(pieces,axis=0)
            metrics=evaluate_summer(data)
            del data,pieces,year_decoded
            if (g,yr) in prior:
                old=prior[(g,yr)]
                assert_original_v610_cohort_replay(metrics,sources,old)
            results.append({
                "GCM":g,"member_id":src["member_id"],
                "grid_label":src["grid_label"],
                "Historical_year":yr,
                "predeclared_cohort":"train_1980_2004" if yr in TRAIN else "checkpoint_validation_2005_2014",
                "original_native_calendar":t["native_calendar"],
                "original_Historical_tas_source_chunks":sources,
                "v610_original_stratified_JJA_replayed":(g,yr) in prior,
                **metrics
            })
    if (len(results)!=70 or {r["Historical_year"] for r in results}!=set(YEARS)
        or sum(r["v610_original_stratified_JJA_replayed"] for r in results)!=12):
        raise ValueError("Missing the 70 predeclared Historical cohorts or 12 source-replayed controls")
    return {
        "status":STATUS,"source_GCM_count":2,
        "source_GCMs":list(GCMS),
        "predeclared_Historical_train_years":list(TRAIN),
        "predeclared_Historical_checkpoint_years":list(VALID),
        "original_full_Historical_JJA_cohorts":70,
        "original_train_year_summers_per_GCM":25,
        "original_validation_year_summers_per_GCM":10,
        "original_v610_twelve_summers_exactly_source_replayed":True,
        "original_unique_Historical_source_binary_chunks":len(compressed),
        "rows":results,
        "SSP_future_TAS_chunks_read":0,
        "future_SSP_temperature_values_opened":False,
        "full_Historical_35_year_JJA_temperature_validated":True,
        "full_Historical_35_year_all_season_temperature_validated":False,
        "source_3day_hot_run_5day_validated":False,
        "new_FNO_trained":False,
        "SSP_independent_blind_eval_executed":False,
        "source_target_2060s_prospective_skill_established":False
    }

def run(paths,outdir):
    keys=("v603","v604","v605","v606","v607","v608","v609","v610")
    p={k:Path(paths[k]) for k in keys}
    data={k:json.loads(p[k].read_text()) for k in keys}
    for k in keys[:-1]:
        if data["v610"].get("immutable_source_manifest_SHA256",{}).get(k)!=hashlib.sha256(p[k].read_bytes()).hexdigest():
            raise ValueError(f"Original v6.11 source SHA chain mismatch: {k}")
    report=audit(*(data[k] for k in keys))
    report["immutable_source_manifest_SHA256"]={
        k:hashlib.sha256(p[k].read_bytes()).hexdigest() for k in keys}
    o=Path(outdir)
    if o.exists():raise FileExistsError("Cannot overwrite frozen Historical source audit")
    o.mkdir(parents=True)
    (o/"v611_two_GCM_70_original_Historical_JJA_years_QC_ONLY.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v605","v606","v607","v608","v609","v610"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    r=run({k:getattr(args,k+"_source") for k in ("v603","v604","v605","v606","v607","v608","v609","v610")},
          args.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))
