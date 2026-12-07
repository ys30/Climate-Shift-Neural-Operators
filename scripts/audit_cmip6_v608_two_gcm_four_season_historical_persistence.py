"""E1 v6.08 prespecified four-season original Historical Persistence pilot.

GCM CESM2/CNRM; eras 1980 and 2005, fixed Jan/Apr/Jul/Oct day 15.
Reuses exact original v6.07 July results as independent source-provenance
anchor, never reads ANY SSP tas chunk, fits a model, or asserts full-year
generalization. All new source chunks are hashed and downloaded at most once.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import (
  decode_window,GCMS
)
from scripts.audit_cmip6_v606_new_gcm_historical_tas_quality_pilot import (
  date_index,tas_url,fetch_tas_chunk,MAX_CHUNK_BYTES
)
from scripts.inspect_cmip6_v603_new_gcm_zarr_metadata_only import (
  read_zmetadata,parse_metadata
)

STATUS="v608_ORIGINAL_TWO_GCM_FOUR_SEASON_HISTORICAL_3DAY_PERSISTENCE_PILOT"
DATES=tuple(f"{yr}-{month:02d}-15" for yr in (1980,2005) for month in (1,4,7,10))
MAX_CHUNKS=24

def compute(v603,v604,v605,v606,v607,loader=fetch_tas_chunk,metadata_loader=read_zmetadata):
    if (v603.get("status")!="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
        or v604.get("status")!="v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"
        or v605.get("complete_2060s_pair_count")!=2
        or v606.get("status")!="v606_TWO_HISTORICAL_DATE_TAS_CHUNK_PILOT_NOT_FULL_DATA_VALIDATION"
        or v607.get("status")!="v607_FOUR_HISTORICAL_THREE_DAY_ALIGNMENT_WINDOWS_NOT_TRAINING"
        or v607.get("original_source_locked_3day_windows")!=4
        or v606.get("SSP_tas_chunks_read")!=0
        or v607.get("SSP_future_tas_chunk_reads")!=0):
        raise ValueError("Missing original verified source-only Historical evidence")
    g603={x["source_id"]:x for x in v603["candidates"]}
    g604={x["source_id"]:x for x in v604["candidates"]}
    july={(r["GCM"],r["sample_date_t"]):r for r in v607["rows"]}
    if len(july)!=4:
        raise ValueError("Missing original exact four July source-locked baseline windows")
    rows=[];unique_raw={}
    for g in GCMS:
        model=g603[g];calendar=g604[g]["experiments"]["historical"]
        if not g604[g]["both_future_SSP_2060s_complete"]:
            raise ValueError("Model source no longer eligible for metadata-only 2060s candidate status")
        origin=model["experiment_metadata"]["historical"]
        url=origin["metadata_url"]
        zbytes=metadata_loader(url)
        if hashlib.sha256(zbytes).hexdigest()!=origin["metadata_sha256"]:
            raise ValueError("Original native Historical Zarr metadata checksum changed")
        parse_metadata(zbytes)
        desc=json.loads(zbytes)["metadata"]["tas/.zarray"]
        if (calendar["zmetadata_SHA256"]!=origin["metadata_sha256"]
            or desc["shape"][0]!=calendar["time_values"]):
            raise ValueError("Original Historical date/shape source mismatch")
        store=url.removesuffix("/.zmetadata").replace(
            "https://storage.googleapis.com/cmip6/","gs://cmip6/",1)
        for day in DATES:
            index=date_index(day,calendar["first_date"],calendar["native_calendar"])
            if not (0<=index and index+2<desc["shape"][0]):
                raise ValueError("Original 3-day seasonal date outside Historical")
            tchunk=desc["chunks"][0]
            first=index//tchunk
            indices=[first]+([first+1] if index%tchunk+2>=tchunk else [])
            pair=[]
            for chunkidx in indices:
                native_url=tas_url(store,chunkidx)  # historical-only URL restriction
                if native_url not in unique_raw:
                    if len(unique_raw)>=MAX_CHUNKS:
                        raise ValueError("Historical quality pilot chunk budget exceeded")
                    raw=loader(native_url)
                    if not isinstance(raw,bytes) or len(raw)>MAX_CHUNK_BYTES:
                        raise ValueError("Historical native chunk size/byte policy violated")
                    unique_raw[native_url]={"raw":raw,"sha":hashlib.sha256(raw).hexdigest()}
                pair.append(unique_raw[native_url])
            measure=decode_window(pair[0]["raw"],desc,first,index,
                                  pair[1]["raw"] if len(pair)>1 else None)
            if day.endswith("-07-15"):
                reference=july[(g,day)]
                if (pair[0]["sha"]!=reference["source_original_Historical_tas_chunk_SHA256"]
                    or (pair[1]["sha"] if len(pair)>1 else None)!=
                         reference["additional_adjacent_original_Historical_chunk_SHA256"]):
                    raise ValueError("Original July Historical chunk provenance changed")
                for metric in ("persistence_daily_t_to_t_plus_1_RMSE_K",
                               "persistence_daily_t_plus_1_to_t_plus_2_RMSE_K",
                               "persistence_two_step_paired_RMSE_K"):
                    if abs(measure[metric]-reference[metric])>1e-10:
                        raise ValueError("Original July baseline was not exactly reproduced")
            rows.append({
                "GCM":g,"member_id":model["member_id"],"grid_label":model["grid_label"],
                "native_calendar":calendar["native_calendar"],
                "era":"Historical_train_1980" if day.startswith("1980") else "Historical_validation_2005",
                "initial_date":day,"season_month":int(day[5:7]),
                "original_Historical_source_chunks_SHA256":[x["sha"] for x in pair],
                "source_Historical_chunk_count":len(pair),
                "original_v607_July_source_replayed":day.endswith("-07-15"),
                **measure,"source_SSP_temperature_read":False,"FNO_fitted":False
            })
    if len(rows)!=16 or set(r["initial_date"] for r in rows)!=set(DATES):
        raise ValueError("Predeclared sixteen Historical 3-day windows incomplete")
    if len(unique_raw)>MAX_CHUNKS:
        raise ValueError("Historical original source chunk budget invalid")
    return {
      "status":STATUS,"source_GCMs":list(GCMS),
      "predeclared_eras":[1980,2005],
      "predeclared_season_months":[1,4,7,10],
      "three_day_windows":len(rows),
      "original_Historical_unique_binary_chunks_read":len(unique_raw),
      "original_v607_four_July_windows_exactly_replayed":True,
      "rows":rows,
      "SSP_temperature_chunk_reads":0,"future_SSP_tas_opened":False,
      "Historical_full_year_data_validation_completed":False,
      "independent_GCM_population_skill_claimed":False,
      "cross_GCM_grid_RMSE_comparable_as_population":False,
      "new_FNO_training_performed":False,"prospective_SSP_skill_established":False
    }

def run(paths,outdir):
    keys=("v603","v604","v605","v606","v607")
    ps={k:Path(paths[k]) for k in keys}
    src={k:json.loads(ps[k].read_text()) for k in keys}
    if (src["v607"]["original_v606_SHA256"]!=hashlib.sha256(ps["v606"].read_bytes()).hexdigest()
        or src["v606"]["source_JSON_SHA256"]!={k:hashlib.sha256(ps[k].read_bytes()).hexdigest()
          for k in ("v603","v604","v605")}):
        raise ValueError("Input original v6.07 to v6.06 SHA256 chain broken")
    result=compute(*(src[k] for k in keys))
    result["original_source_json_SHA256"]={
       k:hashlib.sha256(ps[k].read_bytes()).hexdigest() for k in keys}
    out=Path(outdir)
    if out.exists():raise FileExistsError("Original pilot result cannot be overwritten")
    out.mkdir(parents=True)
    (out/"v608_two_GCM_16_original_Historical_seasonal_3day_Persistence_PILOT.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v605","v606","v607"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    r=run({k:getattr(args,k+"_source") for k in ("v603","v604","v605","v606","v607")},
          args.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="rows"},indent=2))
