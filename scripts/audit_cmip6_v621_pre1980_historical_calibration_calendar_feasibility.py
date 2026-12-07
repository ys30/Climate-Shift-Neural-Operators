"""E1 v6.21 source-only pre-1980 Historical calibration-window feasibility.

No TAS temperature chunks opened. Uses preexisting v6.03 consolidated Zarr
metadata and v6.04 original Historical native time coordinate evidence,
v6.11 JJA source manifests and frozen v6.13 training source facts to check
1960–1979 disjoint Historical summer *calendar coverage* only. This does
not establish calibration performance, representative distribution, or an
untouched blind test. SSP temperature targets never opened.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
from scripts.audit_cmip6_v609_full_historical_jja_persistence import get_calendar_day_count

STATUS="v621_TWO_NEW_GCM_PRE1980_HISTORICAL_CALIBRATION_JJA_CALENDAR_FEASIBILITY_ONLY"
GCMS=("CESM2","CNRM-CM6-1")
CANDIDATE_YEARS=tuple(range(1960,1980))
TRAIN_YEARS=tuple(range(1980,2005))
VALIDATION_YEARS=tuple(range(2005,2015))
HISTORICAL_CHUNKS_READ=0

def audit(v603,v604,v611,v613,v620):
    if (v603.get("status")!="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
        or v603.get("future_target_values_read") is not False
        or v604.get("status")!="v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"
        or v604.get("future_tas_values_read") is not False
        or v604.get("original_v603_SHA256") is None
        or v611.get("status")!="v611_TWO_GCM_ALL_70_HISTORICAL_JJA_COHORTS_NO_FNO"
        or v611.get("original_full_Historical_JJA_cohorts")!=70
        or v611.get("future_SSP_temperature_values_opened") is not False
        or v613.get("status")!="v613_TWO_GCM_FULL_1980_2004_JJA_TRAIN_2005_2014_HISTORICAL_VALIDATION_FIXED_COARSE_FNO"
        or v613.get("SSP_future_TAS_chunks_read")!=0
        or v613.get("blind_Historical_validation_claim") is not False
        or v620.get("status")!="v620_FROZEN_V619_FIVE_OFFSET_HISTORICAL_EVENT_PAIRED_YEAR_UNCERTAINTY_NOT_CALIBRATED"
        or v620.get("future_SSP_temperature_chunks_read")!=0
        or v620.get("no_best_offset_selected") is not True):
        raise ValueError("Prior verified Historical/source-only provenance gate failed")
    if (set(CANDIDATE_YEARS)&set(TRAIN_YEARS) or
        set(CANDIDATE_YEARS)&set(VALIDATION_YEARS) or
        set(TRAIN_YEARS)&set(VALIDATION_YEARS)):
        raise ValueError("Candidate calibration, train and inspected validation years overlap")
    candidate={r["source_id"]:r for r in v603["candidates"]}
    timeline={r["source_id"]:r for r in v604["candidates"]}
    if not set(GCMS).issubset(candidate) or not set(GCMS).issubset(timeline):
        raise ValueError("Two originally chosen GCM members not present")
    records=[]
    for g in GCMS:
        source=candidate[g]
        metadata=source["experiment_metadata"]["historical"]
        coord=timeline[g]["experiments"]["historical"]
        if (metadata["status"]!="ORIGINAL_CONSOLIDATED_ZARR_METADATA_ONLY_VERIFIED"
            or coord["status"]!="TIME_COORDINATE_READ_ONLY_VERIFIED"
            or coord.get("one_native_day_spacing_verified") is not True
            or coord["zmetadata_SHA256"]!=metadata["metadata_sha256"]
            or coord.get("future_tas_temperatures_opened") is not False):
            raise ValueError("Source-verified native calendar/time metadata inconsistent")
        grid_shape=metadata["variables"]["tas"]["shape"]
        if len(grid_shape)!=3 or grid_shape[0]!=coord["time_values"]:
            raise ValueError("Historical TAS metadata/time coordinate grid mismatch")
        annual=[]
        for yr in CANDIDATE_YEARS:
            lo,hi=get_calendar_day_count(coord["first_date"],coord["native_calendar"],yr)
            if not 0<=lo<hi<coord["time_values"]:
                raise ValueError("Full pre-1980 Historical JJA source not covered")
            if hi-lo!=92:
                raise ValueError("Original JJA 92 days plus September1 endpoint not contiguous")
            annual.append({"Historical_year":yr,"June_01_native_time_index":lo,
                           "September_01_native_time_index":hi,
                           "JJA_training_candidate_days":92,
                           "terminal_September_01_endpoint_present_for_5day_bounds":True,
                           "native_temperature_values_read":False})
        records.append({
            "GCM":g,"member_id":source["member_id"],
            "grid_label":source["grid_label"],
            "original_Historical_metadata_SHA256":metadata["metadata_sha256"],
            "original_time_coordinate_chunk_SHA256":coord["time_chunk_SHA256"],
            "original_native_calendar":coord["native_calendar"],
            "original_first_Historical_date":coord["first_date"],
            "original_last_Historical_date":coord["last_date"],
            "source_Historical_native_tas_shape":grid_shape,
            "candidate_1960_1979_JJA_years_with_full_calendar":len(annual),
            "per_year_calendar_coverage_ONLY":annual,
            "original_Historical_tas_chunks_opened":0,
            "calibration_temperature_values_read":False
        })
    return {
        "status":STATUS,"GCMs":list(GCMS),
        "candidate_calibration_Historical_years":list(CANDIDATE_YEARS),
        "original_training_Historical_years":list(TRAIN_YEARS),
        "previously_inspected_validation_Historical_years":list(VALIDATION_YEARS),
        "candidate_years_disjoint_from_training_and_validation":True,
        "candidate_Historical_years_per_GCM_calendar_covered":20,
        "source_only_calendar_feasibility_not_tas_quality":True,
        "candidate_calibration_distribution_fit":False,
        "best_offset_selected":False,
        "model_retrained":False,
        "source_original_Historical_tas_chunk_reads":0,
        "source_future_SSP_tas_chunk_reads":0,
        "independent_blind_validation_performed":False,
        "candidate_precedes_training_era_climate_shift_caveat":True,
        "out_of_period_calibration_stability_unknown":True,
        "GCM_records":records
    }

def run(paths,outdir):
    keys=("v603","v604","v611","v613","v620")
    ps={k:Path(paths[k]) for k in keys}
    data={k:json.loads(ps[k].read_text()) for k in keys}
    if data["v604"].get("original_v603_SHA256")!=hashlib.sha256(ps["v603"].read_bytes()).hexdigest():
        raise ValueError("Original metadata-only v6.03/v6.04 source SHA chain changed")
    if data["v613"].get("source_v611_SHA256")!=hashlib.sha256(ps["v611"].read_bytes()).hexdigest():
        raise ValueError("Original v6.11/v6.13 native source chain changed")
    result=audit(*(data[k] for k in keys))
    result["original_evidence_SHA256"]={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in ps.items()}
    d=Path(outdir)
    if d.exists():raise FileExistsError("Never overwrite original metadata audit")
    d.mkdir(parents=True)
    (d/"v621_pre1980_two_GCM_original_Historical_JJA_CALENDAR_FEASIBILITY_ONLY.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v611","v613","v620"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    result=run({k:getattr(a,k+"_source") for k in ("v603","v604","v611","v613","v620")},a.output_dir)
    print(json.dumps({k:v for k,v in result.items() if k!="GCM_records"},indent=2))
