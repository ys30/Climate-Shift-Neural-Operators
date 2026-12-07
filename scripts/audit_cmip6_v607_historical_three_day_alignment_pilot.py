"""E1 v6.07 original source-locked Historical 3-day lead-alignment pilot.

Reopens exactly four previously vetted Historical TAS compressed chunks by SHA
and extracts 3 consecutive native days per case (1980/2005).
Computes original Persistence next-day RMSE, no FNO training or SSP target reads.
This is four short-window diagnostics, NOT full validation/forecast performance.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from numcodecs import get_codec
from scripts.audit_cmip6_v606_new_gcm_historical_tas_quality_pilot import (
    date_index,tas_url,fetch_tas_chunk,MAX_DECODED_BYTES,MAX_CHUNK_BYTES
)
from scripts.inspect_cmip6_v603_new_gcm_zarr_metadata_only import (
    read_zmetadata,parse_metadata
)
STATUS="v607_FOUR_HISTORICAL_THREE_DAY_ALIGNMENT_WINDOWS_NOT_TRAINING"
DATES=("1980-07-15","2005-07-15")
GCMS=("CESM2","CNRM-CM6-1")

def decode_window(raw,zarray,chunk_index,starting_day):
    shape=zarray["shape"]; chunks=zarray["chunks"]; dtype=np.dtype(zarray["dtype"])
    if (len(shape)!=3 or len(chunks)!=3 or chunks[1:]!=shape[1:]
        or dtype.kind!="f" or dtype.itemsize not in (4,8) or
        zarray.get("filters") or zarray.get("order","C")!="C"):
        raise ValueError("Original full native-grid TAS chunk contract failed")
    if int(np.prod(chunks))*dtype.itemsize>MAX_DECODED_BYTES:
        raise ValueError("Decoded source data exceeds memory budget")
    base=chunk_index*chunks[0]
    relative=starting_day-base
    if not 0<=relative and relative+2<chunks[0]:
        raise ValueError("Three original native daily samples cross source chunk")
    if relative<0 or relative+2>=chunks[0] or starting_day+2>=shape[0]:
        raise ValueError("Three original native daily samples unavailable within one source chunk")
    decoder=get_codec(zarray["compressor"]) if zarray.get("compressor") else None
    output=decoder.decode(raw) if decoder else raw
    expected=int(np.prod(chunks))*dtype.itemsize
    if len(output)!=expected:
        raise ValueError("Original raw native TAS chunk decoded length changed")
    data=np.frombuffer(output,dtype=dtype).reshape(tuple(chunks))[relative:relative+3]
    finite=np.isfinite(data)
    if not finite.all():
        raise ValueError("Three-day source has missing or nonfinite Kelvin; reject without imputation")
    if np.min(data)<150 or np.max(data)>350:
        raise ValueError("Three-day original TAS outside broad physically plausible 150-350 K")
    x0,x1,x2=[z.astype(np.float64) for z in data]
    persistence_err1=x0-x1
    persistence_err2=x1-x2
    return {
        "three_complete_native_days_verified":True,
        "three_day_full_grid_finite":True,
        "native_grid":[int(x) for x in shape[1:]],
        "minimum_K":float(np.min(data)),
        "maximum_K":float(np.max(data)),
        "mean_day0_K":float(x0.mean()),
        "mean_day1_K":float(x1.mean()),
        "mean_day2_K":float(x2.mean()),
        "persistence_daily_t_to_t_plus_1_RMSE_K":float(np.sqrt(np.mean(persistence_err1**2))),
        "persistence_daily_t_plus_1_to_t_plus_2_RMSE_K":float(np.sqrt(np.mean(persistence_err2**2))),
        "persistence_two_step_paired_RMSE_K":float(np.sqrt(np.mean(
            np.concatenate((persistence_err1.ravel(),persistence_err2.ravel()))**2))),
        "persistence_day0_to_day1_MAE_K":float(np.mean(np.abs(persistence_err1))),
        "daily_model_forecast_lead_days":1,
        "training_and_holdout_dates_combined":False,
    }

def screening(v603,v604,v605,v606,loader=fetch_tas_chunk,metadata_loader=read_zmetadata):
    if (v606.get("status")!="v606_TWO_HISTORICAL_DATE_TAS_CHUNK_PILOT_NOT_FULL_DATA_VALIDATION"
        or v606.get("historical_tas_binary_chunks_read")!=4
        or v606.get("source_GCM_count")!=2
        or v606.get("SSP_tas_chunks_read")!=0
        or v606.get("future_SSP_temperature_values_read") is not False
        or v605.get("complete_2060s_pair_count")!=2
        or v604.get("future_tas_values_read") is not False
        or v603.get("future_target_values_read") is not False):
        raise ValueError("Missing original SHA-chained approved Historical pilot")
    src={x["source_id"]:x for x in v603["candidates"]}
    time={x["source_id"]:x for x in v604["candidates"]}
    verified={(x["GCM"],x["original_Historical_sample_date"]):x for x in v606["rows"]}
    if len(verified)!=4:raise ValueError("Expected original four distinct verified Historical dates")
    result=[];opened=set()
    for g in GCMS:
        metadata=src[g]["experiment_metadata"]["historical"]
        url=metadata["metadata_url"]
        zraw=metadata_loader(url)
        if hashlib.sha256(zraw).hexdigest()!=metadata["metadata_sha256"]:
            raise ValueError("Original Historical consolidated Zarr metadata changed")
        parse_metadata(zraw)
        zarray=json.loads(zraw)["metadata"]["tas/.zarray"]
        desc=time[g]["experiments"]["historical"]
        if desc["status"]!="TIME_COORDINATE_READ_ONLY_VERIFIED":
            raise ValueError("Original Historical time not source verified")
        store=url.removesuffix("/.zmetadata").replace(
            "https://storage.googleapis.com/cmip6/","gs://cmip6/",1)
        for day in DATES:
            previous=verified[(g,day)]
            index=date_index(day,desc["first_date"],desc["native_calendar"])
            chunkidx=index//zarray["chunks"][0]
            source_url=tas_url(store,chunkidx)
            if (previous["original_native_tas_time_index_0based"]!=index
                or previous["original_tas_chunk_index"]!=chunkidx
                or previous["native_calendar"]!=desc["native_calendar"]
                or previous["field_grid_shape"]!=zarray["shape"][1:]):
                raise ValueError("Original sample day/metadata identity changed")
            if source_url in opened:raise ValueError("Unexpected duplicate source original Historical chunk")
            raw=loader(source_url)
            if not isinstance(raw,bytes) or len(raw)>MAX_CHUNK_BYTES:
                raise ValueError("Original chunk size/codec access failed")
            sha=hashlib.sha256(raw).hexdigest()
            if sha!=previous["original_tas_chunk_SHA256"]:
                raise ValueError("Original source chunk SHA256 changed since v6.06")
            measurements=decode_window(raw,zarray,chunkidx,index)
            if abs(measurements["mean_day0_K"]-previous["mean_finite_K"])>1e-9:
                raise ValueError("Original v6.06 selected native day was not reproduced")
            opened.add(source_url)
            result.append({
              "GCM":g,"member_id":src[g]["member_id"],"grid_label":src[g]["grid_label"],
              "sample_date_t":day,
              "sample_window_native_days":3,
              "source_original_Historical_tas_chunk_SHA256":sha,
              "original_v606_day0_reproduced":True,
              **measurements,
              "future_ssp_tas_read":False,"model_fitted":False})
    if len(result)!=4 or len(opened)!=4:
        raise ValueError("Missing four original source-locked consecutive day windows")
    return {
      "status":STATUS,"GCM_count":2,"original_source_locked_3day_windows":4,
      "original_Historical_tas_chunks_reopened":4,"rows":result,
      "historical_two_pilot_years_only":True,
      "Historical_full_1980_2014_native_validated":False,
      "source_temperature_climatology_estimated":False,
      "full_Persistence_validation_established":False,
      "new_FNO_trained":False,
      "SSP_future_tas_chunk_reads":0,
      "future_SSP_forecast_scored":False,
      "blind_prospective_skill_established":False,
      "interpretation":"Four source-authenticated three-day Historical input/target and Persistence alignment diagnostics only"
    }

def run(paths,outdir):
    keys=("v603","v604","v605","v606")
    ps={k:Path(paths[k]) for k in keys}
    src={k:json.loads(ps[k].read_text()) for k in keys}
    if src["v606"].get("source_JSON_SHA256")!={
        k:hashlib.sha256(ps[k].read_bytes()).hexdigest() for k in ("v603","v604","v605")}:
        raise ValueError("Original v6.06 parent artifact hashes not verified")
    m=screening(*(src[k] for k in keys))
    m["original_v606_SHA256"]=hashlib.sha256(ps["v606"].read_bytes()).hexdigest()
    out=Path(outdir)
    if out.exists():raise FileExistsError("Never overwrite source-verified pilot")
    out.mkdir(parents=True)
    (out/"v607_two_GCM_original_Historical_3day_Persistence_alignment_PILOT.json").write_text(
        json.dumps(m,indent=2,allow_nan=False)+"\n")
    return m

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("v603","v604","v605","v606"):
        p.add_argument("--"+key+"-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run({k:getattr(a,k+"_source") for k in ("v603","v604","v605","v606")},a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))
