"""E1 v6.22 complete pre-1980 Historical JJA calibration-CANDIDATE source QC.

Full native Historical JJA daily values for 1960-1979, 20 years x 2 GCMs.
No TAS data from 1980 onward is reopened. Verify source metadata SHA and
historical native chunk hashes, time calendars, 93 daily complete fields,
source finite Kelvin range, and Persistence without model/calibration fit.
No future SSP TAS access or new FNO evaluation.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v609_full_historical_jja_persistence import (
    GCMS,get_calendar_day_count,original_chunk,evaluate_summer,
    tas_url,fetch_tas_chunk,read_zmetadata,parse_metadata,MAX_CHUNK_BYTES
)

STATUS="v622_TWO_GCM_PRE1980_40_ORIGINAL_HISTORICAL_JJA_SOURCE_QC_ONLY"
YEARS=tuple(range(1960,1980))
TRAIN=tuple(range(1980,2005))
VALID=tuple(range(2005,2015))
MAX_SOURCE_CHUNKS=64

def audit(v603,v604,v611,v621,
          loader=fetch_tas_chunk,metadata_loader=read_zmetadata):
    if (v603.get("status")!="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
        or v603.get("future_target_values_read") is not False
        or v604.get("status")!="v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"
        or v604.get("future_tas_values_read") is not False
        or v611.get("status")!="v611_TWO_GCM_ALL_70_HISTORICAL_JJA_COHORTS_NO_FNO"
        or v611.get("original_full_Historical_JJA_cohorts")!=70
        or v611.get("future_SSP_temperature_values_opened") is not False
        or v621.get("status")!="v621_TWO_NEW_GCM_PRE1980_HISTORICAL_CALIBRATION_JJA_CALENDAR_FEASIBILITY_ONLY"
        or v621.get("candidate_Historical_years_per_GCM_calendar_covered")!=20
        or v621.get("candidate_years_disjoint_from_training_and_validation") is not True
        or v621.get("source_original_Historical_tas_chunk_reads")!=0
        or v621.get("source_future_SSP_tas_chunk_reads")!=0):
        raise ValueError("Original metadata/source-only pre1980 prerequisite not verified")
    if set(YEARS)&(set(TRAIN)|set(VALID)):
        raise ValueError("Pre1980 candidate years overlap trained or inspected Historical periods")
    first={x["source_id"]:x for x in v603["candidates"]}
    coord={x["source_id"]:x for x in v604["candidates"]}
    old={x["GCM"]:x for x in v621["GCM_records"]}
    if set(old)!=set(GCMS):
        raise ValueError("Pre1980 calendar source must include exactly two GCMs")
    compressed={}  # URL -> immutable SHA256 only; no all-year binary/array cache
    results=[]
    for g in GCMS:
        src=first[g]
        if (src["member_id"]!=old[g]["member_id"]
            or src["grid_label"]!=old[g]["grid_label"]):
            raise ValueError("Original v6.21 member/grid source identity changed")
        dates={x["Historical_year"]:x for x in old[g]["per_year_calendar_coverage_ONLY"]}
        if set(dates)!=set(YEARS):
            raise ValueError("Original v6.21 20 year calendar cohorts missing")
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
            if (n1>=z["shape"][0]
                or n0!=dates[yr]["June_01_native_time_index"]
                or n1!=dates[yr]["September_01_native_time_index"]):
                raise ValueError("Original v6.21 native time-coordinate year mismatch")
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
            results.append({
                "GCM":g,"member_id":src["member_id"],
                "grid_label":src["grid_label"],
                "Historical_year":yr,
                "predeclared_cohort":"pre1980_calibration_CANDIDATE_source_only",
                "original_native_calendar":t["native_calendar"],
                "original_Historical_tas_source_chunks":sources,
                "original_v621_calendar_indices_replayed":True,
                **metrics
            })
    if (len(results)!=40 or {r["Historical_year"] for r in results}!=set(YEARS)
        or {r["GCM"] for r in results}!=set(GCMS)
        or any(r["original_v621_calendar_indices_replayed"] is not True for r in results)):
        raise ValueError("Incomplete 40 original pre1980 Historical source cohorts")
    return {
        "status":STATUS,"source_GCM_count":2,
        "source_GCMs":list(GCMS),
        "candidate_Historical_calibration_years":list(YEARS),
        "original_training_years_not_read":list(TRAIN),
        "inspected_validation_years_not_read":list(VALID),
        "original_full_pre1980_Historical_JJA_cohorts":40,
        "original_pre1980_summers_per_GCM":20,
        "original_v621_calendar_cohorts_replayed":True,
        "original_unique_pre1980_source_binary_chunks":len(compressed),
        "rows":results,
        "SSP_future_TAS_chunks_read":0,
        "future_SSP_temperature_values_opened":False,
        "all_original_1960_1979_JJA_native_temperature_finite":True,
        "full_year_all_season_temperature_validated":False,
        "candidate_calibration_parameters_fitted":False,
        "candidate_calibration_offset_selected":False,
        "new_FNO_trained":False,
        "original_frozen_FNO_evaluated_on_pre1980":False,
        "independent_blind_skill_established":False,
        "SSP_prospective_skill_established":False
    }

def run(paths,outdir):
    keys=("v603","v604","v611","v621")
    p={k:Path(paths[k]) for k in keys}
    data={k:json.loads(p[k].read_text()) for k in keys}
    for k in ("v603","v604","v611"):
        if data["v621"].get("original_evidence_SHA256",{}).get(k)!=hashlib.sha256(p[k].read_bytes()).hexdigest():
            raise ValueError("Original v6.21 source SHA chain mismatch: "+k)
    report=audit(*(data[k] for k in keys))
    report["immutable_source_manifest_SHA256"]={
        k:hashlib.sha256(p[k].read_bytes()).hexdigest() for k in keys}
    o=Path(outdir)
    if o.exists():raise FileExistsError("Cannot overwrite pre1980 Historical source audit")
    o.mkdir(parents=True)
    (o/"v622_two_GCM_40_pre1980_original_Historical_JJA_temperature_QC_ONLY.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v611","v621"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    r=run({k:getattr(args,k+"_source") for k in ("v603","v604","v611","v621")},args.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))
