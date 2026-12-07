"""E1 v6.23: frozen 1960s calibration / 1970s assessment cohort manifest.

Source-only: read original v6.22 SHA-authenticated 40 year JJA QUALITY JSON
and original v6.21 calendar JSON, not original TAS or FNO checkpoints.
1960–69 and 1970–79 are a fixed, non-overlapping exploratory calibration
and internal assessment policy. Note: BOTH periods predate 1980–2004
training; 1970–79 is *not* a genuine prospective climate-shift blind test,
nor does it provide any guarantee of transportability to later climates.
No thresholds, forecasts, offset fits, or SSP values read here.
"""
from __future__ import annotations
import argparse, hashlib, json, math
from pathlib import Path
import numpy as np

STATUS="v623_FROZEN_PRE1980_HISTORICAL_CALIBRATION_1960S_ASSESSMENT_1970S_COHORT_MANIFEST_NO_FIT"
CALIBRATION=tuple(range(1960,1970))
ASSESSMENT=tuple(range(1970,1980))
TRAINING=tuple(range(1980,2005))
INSPECTED=tuple(range(2005,2015))
GCMS=("CESM2","CNRM-CM6-1")

def audit(qc,calendar):
    if (qc.get("status")!="v622_TWO_GCM_PRE1980_40_ORIGINAL_HISTORICAL_JJA_SOURCE_QC_ONLY"
        or qc.get("original_full_pre1980_Historical_JJA_cohorts")!=40
        or qc.get("all_original_1960_1979_JJA_native_temperature_finite") is not True
        or qc.get("SSP_future_TAS_chunks_read")!=0
        or qc.get("candidate_calibration_parameters_fitted") is not False
        or qc.get("candidate_calibration_offset_selected") is not False
        or qc.get("original_frozen_FNO_evaluated_on_pre1980") is not False
        or calendar.get("status")!="v621_TWO_NEW_GCM_PRE1980_HISTORICAL_CALIBRATION_JJA_CALENDAR_FEASIBILITY_ONLY"
        or calendar.get("source_original_Historical_tas_chunk_reads")!=0
        or calendar.get("candidate_years_disjoint_from_training_and_validation") is not True
        or set(calendar.get("GCMs",[]))!=set(GCMS)):
        raise ValueError("Immutable source-only original 1960–1979 JJA evidence not verified")
    windows=(CALIBRATION,ASSESSMENT,TRAINING,INSPECTED)
    if any(set(a)&set(b) for i,a in enumerate(windows) for b in windows[i+1:]):
        raise ValueError("Training/calibration/assessment/inspected-validation periods overlap")
    rows=qc["rows"]
    original={(r["GCM"],r["Historical_year"]):r for r in rows}
    if len(rows)!=40 or len(original)!=40 or set(original)!={(g,y) for g in GCMS for y in CALIBRATION+ASSESSMENT}:
        raise ValueError("Must source-authenticate all 40 independent GCM/year cohort identities")
    result=[]
    for g in GCMS:
        for label,years in (("candidate_offset_calibration_1960_1969",CALIBRATION),
                             ("reserved_internal_assessment_1970_1979",ASSESSMENT)):
            cohort=[]
            for y in years:
                r=original[(g,y)]
                if (r.get("full_native_grid_finite") is not True
                    or r.get("JJA_input_days")!=92
                    or r.get("daily_next_day_Persistence_pairs")!=92
                    or r.get("predeclared_cohort")!="pre1980_calibration_CANDIDATE_source_only"
                    or r.get("original_v621_calendar_indices_replayed") is not True
                    or len(r.get("original_Historical_tas_source_chunks",[]))<1):
                    raise ValueError("Original 1960–1979 GCM/year native source QC incomplete")
                scores=r["JJA_daily_Persistence_RMSE_92_values"]
                if len(scores)!=92 or not all(math.isfinite(x) for x in scores):
                    raise ValueError("Original daily Historical Persistence scores incomplete")
                cohort.append({
                    "Historical_year":y,"GCM":g,
                    "original_native_calendar":r["original_native_calendar"],
                    "source_original_tas_chunk_SHA256":[
                        c["original_SHA256"] for c in r["original_Historical_tas_source_chunks"]],
                    "native_grid":r["native_grid"],
                    "original_JJA_Persistence_RMSE_K":r["JJA_Persistence_RMSE_K"],
                    "original_JJA_Persistence_MAE_K":r["JJA_Persistence_MAE_K"],
                    "full_native_temperature_QC_passed":True
                })
            result.append({
                "GCM":g,"partition":label,
                "years":list(years),"source_original_complete_summer_count":10,
                "years_source_authenticated":cohort,
                "descriptive_mean_native_JJA_Persistence_RMSE_K":float(
                    np.mean([x["original_JJA_Persistence_RMSE_K"] for x in cohort])),
                "no_FNO_predictions_examined_in_partition":True
            })
    return {
        "status":STATUS,"calibration_candidate_years":list(CALIBRATION),
        "internal_assessment_reserved_years":list(ASSESSMENT),
        "frozen_FNO_train_years":list(TRAINING),
        "previously_inspected_Historical_validation_years":list(INSPECTED),
        "all_four_year_partitions_pairwise_disjoint":True,
        "source_authenticated_two_GCMs_forty_years":True,
        "partitions":result,
        "cohort_count":40,"calibration_Historical_years_per_GCM":10,
        "assessment_Historical_years_per_GCM":10,
        "assessment_1970s_has_not_been_used_for_offset_selection":True,
        "both_calibration_assessment_predate_model_training":True,
        "independent_prospective_validation_claim":False,
        "year_cluster_temporal_dependence_not_assessed":True,
        "calibration_fitted":False,"offset_selected":False,
        "retrained_FNO":False,"temperature_chunks_read_in_this_audit":0,
        "SSP_future_temperature_chunks_read":0,
        "future_climate_shift_skill_claim":False
    }

def run(qc_path,calendar_path,out_dir):
    q,c=Path(qc_path),Path(calendar_path)
    raw={ "v622":q.read_bytes(), "v621":c.read_bytes() }
    qc,cal=json.loads(raw["v622"]),json.loads(raw["v621"])
    if qc.get("immutable_source_manifest_SHA256",{}).get("v621")!=hashlib.sha256(raw["v621"]).hexdigest():
        raise ValueError("Original v6.22 source v6.21 immutable SHA changed")
    result=audit(qc,cal)
    result["original_source_JSON_SHA256"]={k:hashlib.sha256(v).hexdigest() for k,v in raw.items()}
    out=Path(out_dir)
    if out.exists():
        raise FileExistsError("No overwriting source-locked calibration/assessment split")
    out.mkdir(parents=True)
    (out/"v623_two_GCM_pre1980_calibration_assessment_fixed_split_ONLY.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v622-source",required=True)
    p.add_argument("--v621-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    result=run(a.v622_source,a.v621_source,a.output_dir)
    print(json.dumps({k:v for k,v in result.items() if k!="partitions"},indent=2))
