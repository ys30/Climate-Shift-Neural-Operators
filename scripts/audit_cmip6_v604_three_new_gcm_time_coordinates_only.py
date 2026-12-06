"""v6.04: source-locked candidate native *time-coordinate only* coverage.

Only public Zarr v2 .zmetadata and time/<integer> coordinate chunks are
downloaded. No tas/<chunk>, any temperature target, model weights or model
selection data may be accessed. This is calendar/coverage screening, not an
independent SSP forecasting experiment or future-climate truth validation.
"""
from __future__ import annotations
import argparse,hashlib,json,re,urllib.request
from pathlib import Path
import numpy as np
import cftime
from numcodecs import get_codec
from scripts.inspect_cmip6_v603_new_gcm_zarr_metadata_only import (
    STATUS as V603_STATUS, EXPERIMENTS, TARGET_GCMS, parse_metadata,
    read_zmetadata,public_zmetadata_url
)

STATUS="v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"
MAX_TIME_CHUNK_BYTES=4_000_000
MAX_TOTAL_TIME_VALUES=150_000
TIME_UNIT_RE=re.compile(r"^(days|hours|minutes|seconds) since \d{4}-\d{2}-\d{2}(?:[ T].*)?$")

def only_allowed_original_time_url(url):
    if not isinstance(url,str) or not url.startswith("https://storage.googleapis.com/cmip6/"):
        raise ValueError("Only original public CMIP6 time-coordinate URLs allowed")
    if not re.search(r"/time/\d+$",url):
        raise ValueError("REFUSE any climate array chunk that is not time/<integer>")
    return url

def fetch_time_chunk(url):
    only_allowed_original_time_url(url)
    with urllib.request.urlopen(url,timeout=60) as r:
        b=r.read(MAX_TIME_CHUNK_BYTES+1)
    if len(b)>MAX_TIME_CHUNK_BYTES:
        raise ValueError("Native time coordinate chunk exceeds maximum bytes")
    return b

def original_metadata(zstore):
    url=public_zmetadata_url(zstore)
    raw=read_zmetadata(url)
    meta=json.loads(raw)
    parse_metadata(raw)  # original scientific source metadata geometry gate
    return meta["metadata"],hashlib.sha256(raw).hexdigest(),url

def decode_time(zmeta,store,loader=fetch_time_chunk):
    if "time/.zarray" not in zmeta or "time/.zattrs" not in zmeta:
        raise ValueError("Missing native time coordinate original Zarr metadata")
    desc=zmeta["time/.zarray"]
    attrs=zmeta["time/.zattrs"]
    shp=desc.get("shape")
    chk=desc.get("chunks")
    if not (isinstance(shp,list) and isinstance(chk,list) and
            len(shp)==len(chk)==1 and type(shp[0]) is int and
            type(chk[0]) is int and 1<=shp[0]<=MAX_TOTAL_TIME_VALUES and
            1<=chk[0]<=MAX_TOTAL_TIME_VALUES):
        raise ValueError("Unbounded or invalid one-dimensional native time coordinate")
    if desc.get("filters"):
        raise ValueError("Unsupported time Zarr filters; fail closed")
    dtype=np.dtype(desc["dtype"])
    if dtype.kind not in "iuf" or dtype.itemsize>8:
        raise ValueError("Unsafe or unsupported original numeric time dtype")
    order=desc.get("order","C")
    if order!="C":raise ValueError("Unexpected time chunk order")
    codec=get_codec(desc["compressor"]) if desc.get("compressor") else None
    origin=public_zmetadata_url(store).rsplit("/.zmetadata",1)[0]
    parts=[]
    fingerprints=[]
    for idx in range((shp[0]+chk[0]-1)//chk[0]):
        url=only_allowed_original_time_url(origin+f"/time/{idx}")
        b=loader(url)
        if not isinstance(b,bytes):raise ValueError("Missing source time bytes")
        decoded=codec.decode(b) if codec is not None else b
        arr=np.frombuffer(decoded,dtype=dtype)
        expected=min(chk[0],shp[0]-idx*chk[0])
        # Zarr v2 last chunks may serialize their full declared chunk length
        # even if the logical final array has fewer valid coordinates.
        # Trim ONLY declared right-edge padding, never other chunks.
        if not (arr.size==expected or
                (idx==(shp[0]+chk[0]-1)//chk[0]-1 and
                 expected<chk[0] and arr.size==chk[0])):
            raise ValueError("Native original Zarr time chunk size inconsistent")
        arr=arr[:expected]
        if not np.isfinite(arr).all():
            raise ValueError("Nonfinite native time coordinates")
        parts.append(arr)
        fingerprints.append(hashlib.sha256(b).hexdigest())
    values=np.concatenate(parts)
    if values.size!=shp[0]:raise ValueError("Incomplete native time")
    if not np.all(np.diff(values)==1):
        raise ValueError("Native daily coordinate has gaps or duplicates")
    units=attrs.get("units")
    cal=attrs.get("calendar")
    if not isinstance(units,str) or not TIME_UNIT_RE.match(units):
        raise ValueError("Unsupported native time units")
    if cal not in ("standard","gregorian","proleptic_gregorian","noleap","365_day","360_day"):
        raise ValueError("Unsupported original native calendar")
    dates=cftime.num2date(values,units,calendar=cal,only_use_cftime_datetimes=True)
    # np.diff==1 only demonstrates days if time units are days.
    if not units.startswith("days since "):
        raise ValueError("Source coordinate step must represent one native day")
    first,last=dates[0],dates[-1]
    coverage=[]
    for year in range(2060,2070):
        # Require all calendar days of full year, including a 5-day lead-in.
        indices=np.flatnonzero(np.array([x.year==year for x in dates],dtype=bool))
        if len(indices)==0:
            coverage.append({"year":year,"days":0,"complete":False})
            continue
        expected=360 if cal=="360_day" else (
             365 if cal in ("noleap","365_day") else
             (366 if (year%4==0 and (year%100!=0 or year%400==0)) else 365))
        is_full=(len(indices)==expected and dates[indices[0]].month==1 and
                 dates[indices[0]].day==1 and dates[indices[-1]].month==12 and
                 dates[indices[-1]].day in (30,31))
        coverage.append({"year":year,"days":len(indices),"complete":bool(is_full)})
    return {
        "first_date":f"{first.year:04d}-{first.month:02d}-{first.day:02d}",
        "last_date":f"{last.year:04d}-{last.month:02d}-{last.day:02d}",
        "time_values":int(values.size),"time_units_original":units,
        "native_calendar":cal,"one_native_day_spacing_verified":True,
        "all_2060s_calendar_years_full":all(x["complete"] for x in coverage),
        "2060s_annual_coverage":coverage,"time_chunk_SHA256":fingerprints,
        "original_time_coordinate_values_opened":True,
        "future_tas_temperatures_opened":False,
    }

def run(v603_file,output_dir,metadata_loader=original_metadata,time_loader=fetch_time_chunk):
    original=Path(v603_file)
    m=json.loads(original.read_text())
    if (m.get("status")!=V603_STATUS or m.get("metadata_candidate_GCM_count")!=3
        or m.get("future_target_values_read") is not False
        or set(m.get("candidate_source_names",[]))!=set(TARGET_GCMS)):
        raise ValueError("Unverified original v6.03 metadata cohort")
    results=[]
    for row in m["candidates"]:
        out={"source_id":row["source_id"],"member_id":row["member_id"],
             "grid_label":row["grid_label"],"experiments":{}}
        for exp in EXPERIMENTS:
            prior=row["experiment_metadata"][exp]
            if prior["status"]!="CONSOLIDATED_METADATA_READ_ONLY":
                out["experiments"][exp]={"status":"BLOCKED_NO_SOURCE_METADATA"}
                continue
            metadata_url=prior["metadata_url"]
            store=metadata_url.removesuffix("/.zmetadata").replace(
                "https://storage.googleapis.com/cmip6/","gs://cmip6/",1)
            try:
                zmeta,sha,url=metadata_loader(store)
                if sha!=prior["metadata_sha256"] or url!=metadata_url:
                    raise ValueError("Original v6.03 metadata SHA or URL changed")
                time=decode_time(zmeta,store,loader=time_loader)
                out["experiments"][exp]={"status":"TIME_COORDINATE_READ_ONLY_VERIFIED",
                                          "zmetadata_SHA256":sha,**time}
            except Exception as ex:
                out["experiments"][exp]={"status":"BLOCKED_TIME_COORDINATE",
                                          "failure_type":type(ex).__name__,
                                          "failure_detail":str(ex)[:200],
                                          "future_tas_temperatures_opened":False}
        out["both_future_SSP_2060s_complete"]=all(
            out["experiments"].get(exp,{}).get("all_2060s_calendar_years_full") is True
            for exp in ("ssp245","ssp585"))
        out["new_GCM_model_checkpoint_compatible"]=False
        out["SSP_forecast_implemented_or_scored"]=False
        results.append(out)
    if {r["source_id"] for r in results}!=set(TARGET_GCMS):
        raise ValueError("Missing one of three source-model candidate identities")
    response={
       "status":STATUS,"original_v603_SHA256":hashlib.sha256(original.read_bytes()).hexdigest(),
       "GCM_count":3,"candidates":results,
       "new_GCMs_with_both_complete_2060s":sum(r["both_future_SSP_2060s_complete"] for r in results),
       "future_temperature_tas_chunk_reads":0,
       "future_tas_values_read":False,"native_time_coordinate_values_read":True,
       "no_temperature_model_trained":True,"no_forecasting_skill_evaluated":True,
       "future_model_simulation_is_observed_weather":False,
       "evaluation_targets_unexamined_for_scoring":True,
       "cross_GCM_checkpoint_grid_compatibility_verified":False,
       "independent_2060s_source_access_attestation_verified":False,
       "prospective_SSP_skill_established":False,
    }
    out=Path(output_dir)
    if out.exists():raise FileExistsError("No overwrite of original native time audit")
    out.mkdir(parents=True)
    (out/"v604_three_GCM_native_daily_TIME_COORDINATES_ONLY.json").write_text(
       json.dumps(response,indent=2)+"\n")
    return response

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v603-source",required=True)
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    r=run(args.v603_source,args.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="candidates"},indent=2))
