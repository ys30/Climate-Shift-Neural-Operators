"""E1 v6.06 bounded HISTORICAL tas quality pilot on two predeclared dates/GCM.

Only permitted data chunks: exact authenticated HISTORICAL /tas/<timechunk>.0.0
from CESM2 and CNRM-CM6-1. Never open ssp245/ssp585 TAS, access any
2060s target chunk, train FNO, calibrate thresholds or infer full data quality
from two pilot slices. Source checksums of retrieved chunks retained.
"""
from __future__ import annotations
import argparse,hashlib,json,urllib.request
from pathlib import Path
import cftime
import numpy as np
from numcodecs import get_codec
from scripts.inspect_cmip6_v603_new_gcm_zarr_metadata_only import (
    parse_metadata,public_zmetadata_url,read_zmetadata
)
STATUS="v606_TWO_HISTORICAL_DATE_TAS_CHUNK_PILOT_NOT_FULL_DATA_VALIDATION"
TARGET_GCMS=("CESM2","CNRM-CM6-1")
DATES=("1980-07-15","2005-07-15")
MAX_CHUNK_BYTES=225_000_000
MAX_DECODED_BYTES=250_000_000

def date_index(text,first,calendar):
    if calendar not in ("noleap","365_day","gregorian","standard","proleptic_gregorian"):
        raise ValueError("Unsupported native calendar")
    y,m,d=map(int,text.split("-"))
    fy,fm,fd=map(int,first.split("-"))
    # Use native calendar arithmetic, never Gregorian seconds on noleap.
    klass=cftime.DatetimeNoLeap if calendar in ("noleap","365_day") else (
        cftime.DatetimeProlepticGregorian if calendar=="proleptic_gregorian"
        else cftime.DatetimeGregorian)
    start=klass(fy,fm,fd);target=klass(y,m,d)
    n=cftime.date2num(target,units=f"days since {first}",calendar=calendar)
    if not float(n).is_integer() or n<0:raise ValueError("Not a positive native daily index")
    return int(n)

def tas_url(store,idx):
    if not isinstance(store,str) or not store.startswith("gs://cmip6/CMIP6/CMIP/"):
        raise ValueError("Only historical public CMIP6 dataset source allowed")
    if "/historical/" not in store or any(x in store for x in ("/ssp245/","/ssp585/")):
        raise ValueError("REFUSE access to any SSP future target TAS")
    if type(idx) is not int or idx<0:raise ValueError("Bad original native time chunk index")
    origin=public_zmetadata_url(store).removesuffix("/.zmetadata")
    return f"{origin}/tas/{idx}.0.0"

def fetch_tas_chunk(url):
    if (not url.startswith("https://storage.googleapis.com/cmip6/CMIP6/CMIP/")
        or "/historical/" not in url or "/tas/" not in url
        or not url.rsplit("/tas/",1)[-1].replace(".","").isdigit()
        or any(x in url for x in ("/ssp245/","/ssp585/"))):
        raise ValueError("Forbidden future or non-historical TAS chunk request")
    with urllib.request.urlopen(url,timeout=120) as r:
        data=r.read(MAX_CHUNK_BYTES+1)
    if len(data)>MAX_CHUNK_BYTES:raise ValueError("Historical original TAS chunk exceeds bounded size")
    return data

def decode_tas_chunk(raw,zarray,logical_position,day_index):
    shape=zarray.get("shape");chunks=zarray.get("chunks")
    if not (isinstance(shape,list) and isinstance(chunks,list)
            and len(shape)==len(chunks)==3
            and chunks[1:]==shape[1:]
            and shape[0]>day_index>=0):
        raise ValueError("Expected native full spatial chunk and valid Historical day")
    dtype=np.dtype(zarray["dtype"])
    if dtype.kind!="f" or dtype.itemsize not in (4,8):
        raise ValueError("Unsupported original TAS dtype")
    if zarray.get("filters") or zarray.get("order","C")!="C":
        raise ValueError("Unsupported TAS filter/order")
    dsize=int(np.prod(chunks))*dtype.itemsize
    if dsize>MAX_DECODED_BYTES:raise ValueError("Historical uncompressed native chunk too large")
    codec=get_codec(zarray["compressor"]) if zarray.get("compressor") else None
    decoded=codec.decode(raw) if codec else raw
    if len(decoded)!=dsize:
        raise ValueError("Original native TAS full chunk byte count changed")
    cube=np.frombuffer(decoded,dtype=dtype).reshape(tuple(chunks))
    within=day_index-logical_position*chunks[0]
    if not 0<=within<chunks[0]:raise ValueError("Wrong native TAS source chunk index")
    field=cube[within]
    finite=np.isfinite(field)
    valid=field[finite]
    if valid.size==0:raise ValueError("All sampled original TAS values missing")
    return {
        "field_grid_shape":list(field.shape),
        "finite_fraction":float(np.mean(finite)),
        "minimum_finite_K":float(np.min(valid)),
        "maximum_finite_K":float(np.max(valid)),
        "mean_finite_K":float(np.mean(valid,dtype=np.float64)),
        "physically_plausible_150_to_350K":bool(np.all((valid>=150)&(valid<=350))),
        "all_native_grid_cells_finite":bool(np.all(finite)),
        "finite_values_replaced_or_imputed":False,
    }

def screening(v603,v604,v605,loader=fetch_tas_chunk,metadata_loader=read_zmetadata):
    if (v603.get("status")!="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
        or v604.get("status")!="v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"
        or v605.get("status")!="v605_SOURCE_LOCKED_HISTORICAL_CANDIDATE_SPLIT_AND_NATIVE_GRID_READINESS_ONLY"
        or v604.get("future_tas_values_read") is not False
        or v605.get("source_temperature_chunk_read_count")!=0
        or v605.get("complete_2060s_pair_count")!=2):
        raise ValueError("Missing original verified time and source readiness")
    sources={r["source_id"]:r for r in v603["candidates"]}
    times={r["source_id"]:r for r in v604["candidates"]}
    ready={r["GCM"]:r for r in v605["source_rows"]}
    result=[];nchunks=0
    for g in TARGET_GCMS:
        src=sources[g];tim=times[g];pre=ready[g]
        if (src["member_id"]!=tim["member_id"] or src["member_id"]!=pre["member_id"]
            or src["grid_label"]!=tim["grid_label"] or src["grid_label"]!=pre["grid_label"]
            or not tim["both_future_SSP_2060s_complete"]):
            raise ValueError("Original source member/grid eligibility mismatch")
        original=src["experiment_metadata"]["historical"]
        if original["status"]!="CONSOLIDATED_METADATA_READ_ONLY":
            raise ValueError("Original Historical metadata source unavailable")
        metadata_url=original["metadata_url"]
        store=metadata_url.removesuffix("/.zmetadata").replace(
           "https://storage.googleapis.com/cmip6/","gs://cmip6/",1)
        raw_meta=metadata_loader(metadata_url)
        if hashlib.sha256(raw_meta).hexdigest()!=original["metadata_sha256"]:
            raise ValueError("Historical original metadata SHA changed")
        z=json.loads(raw_meta)["metadata"]
        parse_metadata(raw_meta)
        desc=z["tas/.zarray"]
        if z["tas/.zattrs"].get("_ARRAY_DIMENSIONS")!=["time","lat","lon"] or (
            z["tas/.zattrs"].get("units")!="K"):
            raise ValueError("Source TAS not original native Kelvin")
        temporal=tim["experiments"]["historical"]
        if (temporal["zmetadata_SHA256"]!=original["metadata_sha256"]
            or temporal["status"]!="TIME_COORDINATE_READ_ONLY_VERIFIED"
            or desc["shape"][0]!=temporal["time_values"]
            or desc["shape"][-2:]!=[pre["native_lat"],pre["native_lon"]]):
            raise ValueError("Historical native TAS and time provenance do not agree")
        if desc["chunks"][1:]!=desc["shape"][1:]:
            raise ValueError("Pilot expects original entire native spatial chunk")
        tests=[];cached={}
        for date in DATES:
            index=date_index(date,temporal["first_date"],temporal["native_calendar"])
            if not 0<=index<temporal["time_values"]:
                raise ValueError("Historical pilot day outside original source")
            chunkidx=index//desc["chunks"][0]
            url=tas_url(store,chunkidx)
            if url not in cached:
                raw=loader(url)
                if not isinstance(raw,bytes) or len(raw)>MAX_CHUNK_BYTES:
                    raise ValueError("Bounded original source chunk byte policy violated")
                cached[url]=(raw,hashlib.sha256(raw).hexdigest())
                nchunks+=1
            raw,sha=cached[url]
            values=decode_tas_chunk(raw,desc,chunkidx,index)
            tests.append({
              "GCM":g,"member_id":src["member_id"],"grid_label":src["grid_label"],
              "original_Historical_sample_date":date,
              "original_native_tas_time_index_0based":index,
              "original_tas_chunk_index":chunkidx,
              "original_tas_chunk_SHA256":sha,
              "raw_chunk_bytes":len(raw),
              "native_calendar":temporal["native_calendar"],
              **values,
              "SSP_target_TAS_read":False,
              "training_or_threshold_fitting_performed":False
            })
        result.extend(tests)
    if len(result)!=4 or nchunks>4:
        raise ValueError("Expected four bounded original Historical sample days")
    return {
      "status":STATUS,"source_GCM_count":2,
      "historical_sample_days_per_GCM":2,
      "historical_tas_binary_chunks_read":nchunks,
      "rows":result,"native_Historical_Kelvin_sample_pilot_completed":True,
      "full_Historical_1980_to_2014_TAS_validated":False,
      "whole_summer_contiguity_verified_from_TAS":False,
      "SSP_tas_chunks_read":0,"future_SSP_temperature_values_read":False,
      "future_SSP_evaluation_executed":False,
      "native_new_GCM_FNO_fitted":False,
      "native_original_FNO_checkpoint_transfer_authenticated":False,
      "original_2015_CESM2_boundary_overlap_handled_by_excluding_2015":True,
      "blind_prospective_SSP_skill_established":False
    }

def run(v603_path,v604_path,v605_path,outdir):
    files=[Path(p) for p in (v603_path,v604_path,v605_path)]
    a,b,c=[json.loads(p.read_text()) for p in files]
    if (c.get("v603_original_metadata_sha256")!=hashlib.sha256(files[0].read_bytes()).hexdigest()
        or c.get("v604_original_time_only_sha256")!=hashlib.sha256(files[1].read_bytes()).hexdigest()
        or b.get("original_v603_SHA256")!=hashlib.sha256(files[0].read_bytes()).hexdigest()):
        raise ValueError("Original source archives do not form an authentic SHA-linked chain")
    report=screening(a,b,c)
    report["source_JSON_SHA256"]={name:hashlib.sha256(p.read_bytes()).hexdigest()
                                  for name,p in zip(("v603","v604","v605"),files)}
    dest=Path(outdir)
    if dest.exists():raise FileExistsError("Cannot overwrite verified source pilot")
    dest.mkdir(parents=True)
    (dest/"v606_Historical_TAS_two_date_sample_metrics.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603-source","v604-source","v605-source","output-dir"):
        p.add_argument("--"+k,required=True)
    a=p.parse_args()
    m=run(a.v603_source,a.v604_source,a.v605_source,a.output_dir)
    print(json.dumps({k:v for k,v in m.items() if k!="rows"},indent=2))
