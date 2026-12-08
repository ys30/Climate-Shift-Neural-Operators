"""E1 v6.25: source-locked 1960s-only fixed-grid FPR-constrained offset freeze.

1960-1969 Historical alone determines each GCM's chosen forecast-only offset
from five ORIGINAL v6.24 candidates. Require pooled FNO FPR <= original
pooled same-period Persistence FPR, then maximize FNO recall. Exact ties:
smallest |offset|, then smallest numeric offset. No 1970s forecast,
temperature values, other Historical inspection or SSP values read.
Source-only review with leave-one-CALENDAR-year-out decision stability.
The choice is exploratory, not independent climate generalization proof.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path

STATUS="v625_SOURCE_LOCKED_1960S_ONLY_FPR_BUDGET_FROZEN_OFFSET_SELECTION_NO_1970S"
SOURCE_STATUS="v624_PRE1980_1960S_ONLY_FROZEN_FNO_P95_FIXED_OFFSET_CALIBRATION_EXPLORATION_NO_1970S"
GCMS=("CESM2","CNRM-CM6-1")
YEARS=tuple(range(1960,1970))
OFFSETS=(-1.0,-0.5,0.0,0.5,1.0)
COUNTS=("TP","FP","FN","TN")
PER_YEAR_CELLS={"CESM2":87*5*24*36,"CNRM-CM6-1":87*5*16*32}

def rates(c):
    tp,fp,fn,tn=(c[k] for k in COUNTS)
    if any(type(x) is not int or x<0 for x in (tp,fp,fn,tn)):
        raise ValueError("Bad original integer confusion")
    return {
       "recall": tp/(tp+fn) if tp+fn else None,
       "precision":tp/(tp+fp) if tp+fp else None,
       "FPR":fp/(fp+tn) if fp+tn else None
    }

def verify(source):
    if (source.get("status")!=SOURCE_STATUS
        or source.get("GCMs")!=list(GCMS)
        or source.get("fixed_offsets_K")!=list(OFFSETS)
        or source.get("early_Historical_calibration_years")!=list(YEARS)
        or source.get("reserved_assessment_years_not_used")!=list(range(1970,1980))
        or source.get("reserved_1970s_tas_chunks_opened")!=0
        or source.get("reserved_1970s_fno_forecasts_evaluated") is not False
        or source.get("SSP_future_tas_chunks_read")!=0
        or source.get("fno_model_fitted") is not False
        or source.get("P95_refitted") is not False
        or source.get("offset_tuned_or_selected") is not False
        or len(source.get("GCM_results",[]))!=2):
        raise ValueError("Original 1960s-only v6.24 provenance changed")
    data={}
    for block in source["GCM_results"]:
        g=block.get("GCM")
        if (g not in GCMS or g in data
            or block.get("1960s_calibration_years")!=list(YEARS)
            or block.get("1970s_assessment_years_not_opened")!=list(range(1970,1980))
            or len(block.get("source_original_1960s_calibration_years",[]))!=10):
            raise ValueError("Original source 1960s GCM years not complete")
        byyear={}
        for y in block["source_original_1960s_calibration_years"]:
            year=y["Historical_year"]
            if year not in YEARS or year in byyear or len(y.get("fixed_offset_scores",[]))!=5:
                raise ValueError("Original 1960s year duplicate/missing")
            variants={}
            base=None
            original_true=None
            for item in y["fixed_offset_scores"]:
                off=item["offset_K"]
                x=item["scores"]
                if off not in OFFSETS or off in variants:
                    raise ValueError("Original five frozen offsets invalid")
                if (x["original_five_day_windows"]!=87 or
                    x["forecast_lead_horizon_days"]!=5 or
                    x["min_strict_above_p95_run_days"]!=3 or
                    x["event_run_between_launches_allowed"] is not False or
                    x["validation_selected_threshold"] is not False):
                    raise ValueError("Original event horizon/threshold definition mismatch")
                for key in ("FNO","Persistence"):
                    c=x[key]
                    if sum(c[k] for k in COUNTS)!=PER_YEAR_CELLS[g]:
                        raise ValueError("Source confusion misses cells or changes grid")
                    if c["TP"]+c["FN"]!=x["observed_qualified_event_days"]:
                        raise ValueError("Original source event truth changed")
                    z=rates(c)
                    for name,field in (("recall","recall"),("precision","precision"),("FPR","false_positive_rate")):
                        observed=z[name]
                        original=c[field]
                        if (observed is None)!=(original is None) or (observed is not None and abs(observed-original)>1e-12):
                            raise ValueError("Source ratios not reproducible")
                if base is None:
                    base={k:x["Persistence"][k] for k in COUNTS}
                    original_true=x["observed_qualified_event_days"]
                elif base!={k:x["Persistence"][k] for k in COUNTS} or original_true!=x["observed_qualified_event_days"]:
                    raise ValueError("Original Persistence or truth changed by forecast offset")
                variants[off]=x
            if set(variants)!=set(OFFSETS):
                raise ValueError("Original fixed offset grid incomplete")
            byyear[year]=variants
        if set(byyear)!=set(YEARS):
            raise ValueError("Original 1960s calibration years incomplete")
        data[g]=byyear
    if set(data)!=set(GCMS):
        raise ValueError("Missing original GCM")
    return data

def aggregate(byyear,years,offset,model):
    return {c:sum(byyear[year][offset][model][c] for year in years) for c in COUNTS}

def select(byyear,years):
    if not years or any(year not in YEARS for year in years):
        raise ValueError("Only Historical 1960s calibration years permitted")
    base=rates(aggregate(byyear,years,0.0,"Persistence"))
    if base["FPR"] is None:
        raise ValueError("Cannot define original Persistence FPR budget")
    evaluated=[]
    feasible=[]
    for off in OFFSETS:
        f=rates(aggregate(byyear,years,off,"FNO"))
        if f["FPR"] is None or f["recall"] is None:
            raise ValueError("Undefined FNO operating point cannot be selected")
        row={"offset_K":off,"FNO_Recall":f["recall"],"FNO_FPR":f["FPR"],
             "FNO_Precision":f["precision"],
             "Persistence_Recall":base["recall"],"Persistence_FPR_budget":base["FPR"],
             "within_baseline_FPR_budget":f["FPR"]<=base["FPR"]}
        evaluated.append(row)
        if row["within_baseline_FPR_budget"]:
            feasible.append(row)
    if not feasible:
        return None,evaluated,base
    chosen=sorted(feasible,key=lambda x:(-x["FNO_Recall"],abs(x["offset_K"]),x["offset_K"]))[0]
    return chosen,evaluated,base

def audit(source):
    source_data=verify(source)
    results=[]
    for g in GCMS:
        byyear=source_data[g]
        selected,points,base=select(byyear,YEARS)
        leave_one=[]
        for omitted in YEARS:
            years=tuple(y for y in YEARS if y!=omitted)
            chosen,_,_=select(byyear,years)
            leave_one.append({
                "omitted_Historical_year":omitted,"remaining_calibration_years":list(years),
                "selected_offset_K":None if chosen is None else chosen["offset_K"]
            })
        results.append({
            "GCM":g,
            "years_used_for_selection":list(YEARS),
            "candidate_fixed_offsets_K":list(OFFSETS),
            "FPR_constraint":"pooled FNO FPR <= SAME 1960s pooled Persistence FPR",
            "primary_objective":"maximum pooled FNO recall among FPR-feasible offsets",
            "tie_break":"minimum absolute Kelvin shift, then lower numeric Kelvin shift",
            "no_feasible_offset":selected is None,
            "selected_offset_K":None if selected is None else selected["offset_K"],
            "selected_operating_point":selected,
            "candidate_operating_points":points,
            "original_Persistence_baseline":base,
            "leave_one_calendar_year_out_selection":leave_one,
            "LOYO_all_10_same_as_full_selection":all(
                r["selected_offset_K"]==(None if selected is None else selected["offset_K"])
                for r in leave_one),
            "later_1970s_assessment_forecast_read":False
        })
    return {
        "status":STATUS,"GCMs":list(GCMS),
        "calibration_years":list(YEARS),
        "reserved_1970s_assessment_years":list(range(1970,1980)),
        "source_five_offsets_K":list(OFFSETS),
        "selection_uses_only_1960s_Historical":True,
        "target_FPR_budget_calibration_same_1960s_Persistence":True,
        "no_post_1969_data_or_forecasts_accessed":True,
        "assessment_1970s_TAS_chunks_read":0,
        "assessment_1970s_FNO_forecasts_read":0,
        "original_Historical_TAS_chunks_reopened":0,
        "future_SSP_TAS_chunks_read":0,
        "new_FNO_training":False,"P95_recalibration":False,
        "selected_from_candidate_fixed_grid_not_continuous_optimization":True,
        "posthoc_calibration_policy_exploratory":True,
        "old_2005_2014_validation_not_used_for_selection":True,
        "independent_blind_future_skill_established":False,
        "GCM_results":results
    }

def run(path,output_dir):
    p=Path(path)
    source=json.loads(p.read_text())
    result=audit(source)
    result["original_v624_JSON_SHA256"]=hashlib.sha256(p.read_bytes()).hexdigest()
    out=Path(output_dir)
    if out.exists():
        raise FileExistsError("Freeze policy without overwriting previous selections")
    out.mkdir(parents=True)
    (out/"v625_frozen_1960s_ONLY_FPR_constrained_FNO_offset_policy_NO_1970S.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v624-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run(a.v624_source,a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="GCM_results"},indent=2))
