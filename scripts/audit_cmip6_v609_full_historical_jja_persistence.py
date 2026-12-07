"""E1 v6.09 source-authenticated COMPLETE JJA Historical daily Persistence pilot.

Evaluate 1980 and 2005 JJA for CESM2/CNRM without touching future SSP data.
Source SHA chain v6.03 -> v6.04 -> v6.05 -> v6.06 -> v6.07 -> v6.08
is immutable. Reload exactly the original public Historical time chunks,
verify v6.08 July baseline, and decode JJA daily TAS from each chunk once.
No FNO fitting, climatology fitting, future targets or independence claims.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import cftime
import numpy as np
from numcodecs import get_codec
from scripts.audit_cmip6_v606_new_gcm_historical_tas_quality_pilot import (
    date_index,tas_url,fetch_tas_chunk,MAX_CHUNK_BYTES,MAX_DECODED_BYTES
)
from scripts.inspect_cmip6_v603_new_gcm_zarr_metadata_only import (
    read_zmetadata,parse_metadata
)
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS

STATUS="v609_ORIGINAL_TWO_GCM_TWO_COMPLETE_HISTORICAL_SUMMERS_PERSISTENCE_NO_FNO"
YEARS=(1980,2005)
MAX_UNIQUE_HISTORICAL_CHUNKS=16

def get_calendar_day_count(first,calendar,year):
    n0=date_index(f"{year}-06-01",first,calendar)
    n1=date_index(f"{year}-09-01",first,calendar)
    if n1-n0!=92:
        raise ValueError("JJA must have exactly 92 native days")
    return n0,n1

def original_chunk(raw,zarray):
    chunks=zarray["chunks"];shape=zarray["shape"]
    dtype=np.dtype(zarray["dtype"])
    if (len(chunks)!=3 or len(shape)!=3 or chunks[1:]!=shape[1:] or
        dtype.kind!="f" or dtype.itemsize not in (4,8) or
        zarray.get("filters") or zarray.get("order","C")!="C"):
        raise ValueError("Unexpected source Zarr TAS array/chunk format")
    expected=int(np.prod(chunks))*dtype.itemsize
    if expected>MAX_DECODED_BYTES:
        raise ValueError("Decoded Historical chunk exceeds bound")
    codec=get_codec(zarray["compressor"]) if zarray.get("compressor") else None
    decoded=codec.decode(raw) if codec else raw
    if len(decoded)!=expected:
        raise ValueError("Original Historical compressed chunk decoded size changed")
    return np.frombuffer(decoded,dtype=dtype).reshape(tuple(chunks))

def evaluate_summer(fields):
    if fields.ndim!=3 or fields.shape[0]!=93:
        raise ValueError("Require 92 full JJA days plus exactly September 1 target")
    if not np.isfinite(fields).all():
        raise ValueError("Historical JJA TAS includes nonfinite source values")
    minimum=float(np.min(fields));maximum=float(np.max(fields))
    if minimum<150 or maximum>350:
        raise ValueError("Original Historical summer Kelvin outside coarse quality range")
    previous=fields[:-1].astype(np.float64)
    target=fields[1:].astype(np.float64)
    squared=(previous-target)**2
    absolute=np.abs(previous-target)
    daily_rmse=np.sqrt(np.mean(squared,axis=(1,2)))
    return {
        "JJA_input_days":92,
        "JJA_plus_one_day_target_fields":93,
        "daily_next_day_Persistence_pairs":92,
        "full_native_grid_finite":True,
        "original_temperature_min_K":minimum,
        "original_temperature_max_K":maximum,
        "native_grid":[int(i) for i in fields.shape[1:]],
        "JJA_Persistence_RMSE_K":float(np.sqrt(squared.mean())),
        "JJA_Persistence_MAE_K":float(absolute.mean()),
        "JJA_daily_Persistence_RMSE_mean_K":float(daily_rmse.mean()),
        "JJA_daily_Persistence_RMSE_min_K":float(daily_rmse.min()),
        "JJA_daily_Persistence_RMSE_max_K":float(daily_rmse.max()),
        "JJA_daily_Persistence_RMSE_92_values":[float(x) for x in daily_rmse],
        "grid_cells_independent_GCM_replicates":False,
        "no_model_trained":True
    }

def evaluate(v603,v604,v605,v606,v607,v608,loader=fetch_tas_chunk,
             metadata_loader=read_zmetadata):
    if (v608.get("status")!=
            "v608_ORIGINAL_TWO_GCM_FOUR_SEASON_HISTORICAL_3DAY_PERSISTENCE_PILOT"
        or v608.get("three_day_windows")!=16
        or v608.get("SSP_temperature_chunk_reads")!=0
        or v607.get("original_source_locked_3day_windows")!=4
        or v606.get("source_GCM_count")!=2
        or v605.get("complete_2060s_pair_count")!=2
        or v604.get("future_tas_values_read") is not False
        or v603.get("future_target_values_read") is not False):
        raise ValueError("Original source-locked Historical prerequisite not met")
    g603={r["source_id"]:r for r in v603["candidates"]}
    g604={r["source_id"]:r for r in v604["candidates"]}
    July={(r["GCM"],r["initial_date"]):r for r in v608["rows"]
          if r["season_month"]==7}
    if len(July)!=4:raise ValueError("Missing original July reference")
    verified_source_sha={}
    all_results=[]
    unique={}
    for g in GCMS:
        original=g603[g]["experiment_metadata"]["historical"]
        url=original["metadata_url"]
        raw_meta=metadata_loader(url)
        sha=hashlib.sha256(raw_meta).hexdigest()
        if sha!=original["metadata_sha256"]:
            raise ValueError("Changed source Historical metadata SHA")
        parse_metadata(raw_meta)
        zarray=json.loads(raw_meta)["metadata"]["tas/.zarray"]
        t=g604[g]["experiments"]["historical"]
        if (t["zmetadata_SHA256"]!=sha or
            zarray["shape"][0]!=t["time_values"] or
            zarray["shape"][1:]!=g603[g]["experiment_metadata"]["historical"]
              ["variables"]["tas"]["shape"][1:]):
            raise ValueError("Historical native metadata/time mismatch")
        store=url.removesuffix("/.zmetadata").replace(
            "https://storage.googleapis.com/cmip6/","gs://cmip6/",1)
        decoded={}
        for yr in YEARS:
            n0,n1=get_calendar_day_count(t["first_date"],t["native_calendar"],yr)
            if n1>=zarray["shape"][0]:
                raise ValueError("Not enough Historical target days for JJA")
            first=n0//zarray["chunks"][0]
            last=n1//zarray["chunks"][0]
            days=[]
            used=[]
            for k in range(first,last+1):
                native_url=tas_url(store,k) # enforced Historical path
                if native_url not in unique:
                    if len(unique)>=MAX_UNIQUE_HISTORICAL_CHUNKS:
                        raise ValueError("Too many original Historical source chunks")
                    raw=loader(native_url)
                    if not isinstance(raw,bytes) or len(raw)>MAX_CHUNK_BYTES:
                        raise ValueError("Original compressed chunk too large or invalid")
                    unique[native_url]={
                        "raw":raw,"sha":hashlib.sha256(raw).hexdigest()}
                info=unique[native_url]
                if native_url not in decoded:
                    decoded[native_url]=original_chunk(info["raw"],zarray)
                begin=max(n0,k*zarray["chunks"][0])
                end=min(n1+1,(k+1)*zarray["chunks"][0])
                if end<=begin:continue
                days.append(decoded[native_url][
                    begin-k*zarray["chunks"][0]:end-k*zarray["chunks"][0]])
                used.append({"chunk_index":k,"original_SHA256":info["sha"]})
            fields=np.concatenate(days,axis=0)
            metrics=evaluate_summer(fields)
            # Reproduce v6.08 JUL-15 two-step Persistence source scores
            jul=index_relative=date_index(f"{yr}-07-15",t["first_date"],t["native_calendar"])-n0
            a,b,c=[fields[jul+i].astype(np.float64) for i in range(3)]
            two_rmse=float(np.sqrt((((a-b)**2).sum()+((b-c)**2).sum())/
                                     (2*a.size)))
            reference=July[(g,f"{yr}-07-15")]
            if abs(two_rmse-reference["persistence_two_step_paired_RMSE_K"])>1e-10:
                raise ValueError("Original v6.08 July native Persistence source did not replay")
            for oldsha in reference["original_Historical_source_chunks_SHA256"]:
                if oldsha not in {rec["original_SHA256"] for rec in used}:
                    raise ValueError("Original July source chunk SHA missing from full JJA")
            all_results.append({
              "GCM":g,"member_id":g603[g]["member_id"],
              "grid_label":g603[g]["grid_label"],"Historical_year":yr,
              "native_calendar":t["native_calendar"],
              "original_daily_first":"%04d-06-01"%yr,
              "original_daily_last_target":"%04d-09-01"%yr,
              "original_source_Historical_chunks":used,
              "July_original_v608_RMSE_reproduced":True,
              "July_original_v608_RMSE_K":two_rmse,
              **metrics})
    if len(all_results)!=4:
        raise ValueError("Not exactly two GCM × two original Historical summers")
    return {
      "status":STATUS,"GCMs":list(GCMS),"Historical_years":list(YEARS),
      "complete_original_Historical_JJA_windows":4,
      "persistence_daily_forecast_pair_count_per_GCM_year":92,
      "native_Historical_unique_chunks_read":len(unique),
      "original_July_4_windows_exactly_replayed":True,
      "rows":all_results,
      "future_SSP_tas_chunks_read":0,
      "future_SSP_target_values_read":False,
      "original_1980_2014_full_Historical_trained_data_available_verified":False,
      "full_years_validated":False,
      "new_FNO_checkpoint_trained":False,
      "blind_future_SSP_skill_established":False,
      "interpretation":"4 full Historical JJA calendars, not independent climate model sampling or prospective SSP validation"
    }

def run(inputs,outdir):
    keys=("v603","v604","v605","v606","v607","v608")
    files={k:Path(inputs[k]) for k in keys}
    originals={k:json.loads(files[k].read_text()) for k in keys}
    for k in ("v603","v604","v605","v606","v607"):
        if originals["v608"]["original_source_json_SHA256"].get(k)!=hashlib.sha256(files[k].read_bytes()).hexdigest():
            raise ValueError(f"Original v6.08 parent SHA for {k} changed")
    result=evaluate(*(originals[k] for k in keys))
    result["source_json_SHA256"]={k:hashlib.sha256(files[k].read_bytes()).hexdigest() for k in keys}
    out=Path(outdir)
    if out.exists():raise FileExistsError("Never overwrite original Historical result")
    out.mkdir(parents=True)
    (out/"v609_two_GCM_1980_2005_full_Historical_JJA_Persistence_ONLY.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for key in ("v603","v604","v605","v606","v607","v608"):
        parser.add_argument("--"+key+"-source",required=True)
    parser.add_argument("--output-dir",required=True)
    a=parser.parse_args()
    r=run({k:getattr(a,k+"_source") for k in ("v603","v604","v605","v606","v607","v608")},a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))
