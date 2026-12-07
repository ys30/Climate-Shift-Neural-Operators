"""E1 v6.05: source-locked Historical/SSP temporal + native-grid readiness.

Reads ONLY two prior immutable metadata/time-coordinate audit JSON files.
No original TAS chunks, original forecasts, model checkpoints, future target
values, tuning, or new model fits. Explicitly identify 2015 boundary
intersection and native-grid incompatibility with the frozen old GCM sources.
"""
from __future__ import annotations
import argparse,hashlib,json,csv
from pathlib import Path
from datetime import date

STATUS="v605_SOURCE_LOCKED_HISTORICAL_CANDIDATE_SPLIT_AND_NATIVE_GRID_READINESS_ONLY"
GCMS=("ACCESS-CM2","CESM2","CNRM-CM6-1")
EXP=("historical","ssp245","ssp585")
OLD_GRIDS={(26,27),(23,23)}  # original AWI/BCC illustrative dims only; no inference of compatibility

def audit(v603,v604):
    if not (v603.get("status")=="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
            and v604.get("status")=="v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"
            and v603.get("future_target_values_read") is False
            and v604.get("future_tas_values_read") is False
            and v604.get("future_temperature_tas_chunk_reads")==0
            and len(v603.get("candidates",[]))==3
            and len(v604.get("candidates",[]))==3):
        raise ValueError("Missing authentic original metadata-only/time-only gate")
    a={r["source_id"]:r for r in v603["candidates"]}
    b={r["source_id"]:r for r in v604["candidates"]}
    if set(a)!=set(GCMS) or set(b)!=set(GCMS):
        raise ValueError("Expected precisely the three original distinct candidate GCMs")
    results=[]
    for g in GCMS:
        x,y=a[g],b[g]
        if (x["member_id"],x["grid_label"])!=(y["member_id"],y["grid_label"]):
            raise ValueError("Original member or native grid provenance changed")
        meta=x["experiment_metadata"]
        times=y["experiments"]
        if any(meta[k].get("status")!="CONSOLIDATED_METADATA_READ_ONLY"
               or times[k].get("status")!="TIME_COORDINATE_READ_ONLY_VERIFIED"
               or times[k].get("zmetadata_SHA256")!=meta[k].get("metadata_sha256")
               for k in EXP):
            raise ValueError("Original source metadata/time identity or availability mismatch")
        grids=[]; calendars=set()
        for key in EXP:
            v=meta[key]["variables"]
            tas=v["tas"]; tm=v["time"]
            if (tas.get("dims")!=["time","lat","lon"] or tas.get("units")!="K"
                or len(tas["shape"])!=3
                or tas["shape"][0]!=times[key]["time_values"]
                or tm.get("shape")!=[times[key]["time_values"]]):
                raise ValueError("Original native TAS shape/time metadata mismatch")
            if tm.get("calendar")!=times[key]["native_calendar"]:
                raise ValueError("Original native calendar changed across provenance archives")
            grid=tuple(tas["shape"][-2:])
            if min(grid)<2:raise ValueError("Invalid original native grid size")
            grids.append(grid)
            calendars.add(times[key]["native_calendar"])
        if len(set(grids))!=1 or len(calendars)!=1:
            raise ValueError("Incompatible native grid/calendar across source experiments")
        historical=times["historical"]
        if not (historical["first_date"]<="1980-01-01"
                and historical["last_date"]>="2014-12-31"
                and historical["one_native_day_spacing_verified"] is True):
            raise ValueError("Insufficient original Historical timeline for predeclared train/validation")
        # Intersection is exact at date resolution; both start/end are source verified.
        h_end=historical["last_date"]
        overlap={key:(
            times[key]["first_date"]<=h_end<=times[key]["last_date"]
        ) for key in ("ssp245","ssp585")}
        if not all(times[k]["one_native_day_spacing_verified"] is True for k in EXP):
            raise ValueError("Non-contiguous native time source")
        paired=bool(y["both_future_SSP_2060s_complete"])
        row={
            "GCM":g,"member_id":x["member_id"],"grid_label":x["grid_label"],
            "native_lat":grids[0][0],"native_lon":grids[0][1],
            "calendar":next(iter(calendars)),
            "historical_first_date":historical["first_date"],
            "historical_last_date":h_end,
            "historical_train_1980_2004_calendar_coverage_possible":True,
            "historical_checkpoint_validation_2005_2014_calendar_coverage_possible":True,
            "Historical_SSP245_source_date_overlap_at_Historical_end":overlap["ssp245"],
            "Historical_SSP585_source_date_overlap_at_Historical_end":overlap["ssp585"],
            "overlap_date":h_end if any(overlap.values()) else "",
            "SSP245_2060s_complete":times["ssp245"]["all_2060s_calendar_years_full"],
            "SSP585_2060s_complete":times["ssp585"]["all_2060s_calendar_years_full"],
            "both_2060s_source_time_coordinate_complete":paired,
            "native_grid_direct_original_AWI_checkpoint_transfer_approved":False,
            "native_grid_direct_original_BCC_checkpoint_transfer_approved":False,
            "native_grid_direct_original_CAMS_checkpoint_transfer_approved":False,
            "historical_TAS_values_verified":False,
            "new_GCM_training_executed":False,
            "future_SSP_forecast_scored":False,
            "readiness_label":(
                "TIMELINE_READY_BUT_HISTORICAL_TAS_AND_MODEL_TRAINING_UNVERIFIED"
                if paired else "BLOCKED_NO_PAIRED_2060S_FUTURE_TIME_COVERAGE"
            )
        }
        results.append(row)
    return {"status":STATUS,"candidate_GCMs":3,
            "complete_2060s_pair_count":sum(x["both_2060s_source_time_coordinate_complete"] for x in results),
            "historical_2015_boundary_overlap_GCMs":[r["GCM"] for r in results
                if r["Historical_SSP245_source_date_overlap_at_Historical_end"]],
            "source_rows":results,
            "source_temperature_chunk_read_count":0,
            "original_new_model_trained":False,
            "new_SSP_forecast_scored":False,
            "old_FNO_frozen_checkpoint_cross_grid_transfer_authenticated":False,
            "source_monthly_train_only_P95_computed":False,
            "original_SSP_independent_access_history_approved":False,
            "prospective_frozen_policy_validation_claimed":False,
            "outstanding_gates":[
                "Audit actual Historical tas chunk validity and native daily Kelvin values",
                "Resolve 2015 Historical/SSP overlap explicitly for CESM2 (no duplicate training/evaluation time)",
                "Freeze new-GCM native train/checkpoint/threshold protocol before any target evaluation",
                "Train and validate native-grid compatible models solely using Historical",
                "Verify independent prior target access attestation and original future source hashes",
                "Evaluate 2060s SSP outcomes only once under locked policy"
            ]}

def run(v603_path,v604_path,outdir):
    a,b=Path(v603_path),Path(v604_path)
    if hashlib.sha256(a.read_bytes()).hexdigest()!=json.loads(b.read_text()).get("original_v603_SHA256"):
        raise ValueError("v6.04 is not derived from the pinned original v6.03 metadata")
    report=audit(json.loads(a.read_text()),json.loads(b.read_text()))
    report["v603_original_metadata_sha256"]=hashlib.sha256(a.read_bytes()).hexdigest()
    report["v604_original_time_only_sha256"]=hashlib.sha256(b.read_bytes()).hexdigest()
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite original source qualification")
    out.mkdir(parents=True)
    path=out/"v605_three_GCM_original_source_temporal_grid_readiness.csv"
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(report["source_rows"][0]))
        w.writeheader();w.writerows(report["source_rows"])
    (out/"v605_original_source_Historical_SSP_readiness_NOT_TAS_VERIFIED.json").write_text(
        json.dumps(report,indent=2)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v603-source",required=True)
    p.add_argument("--v604-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps({k:v for k,v in run(
        a.v603_source,a.v604_source,a.output_dir).items() if k!="source_rows"},indent=2))
