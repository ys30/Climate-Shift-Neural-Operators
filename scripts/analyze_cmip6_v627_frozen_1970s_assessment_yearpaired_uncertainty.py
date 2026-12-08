"""E1 v6.27 reserved 1970s internal assessment paired-year uncertainty.

Read ONLY original v6.26 source-pinned GCM-year confusion/recursive RMSE
JSON. Pair FNO and Persistence on SAME historical year (1970-1979),
10,000 reproducible whole-calendar-year bootstrap replicates per GCM.
No temperature chunks, checkpoint loads, P95 fits, re-selections or SSP.
1970s source QC was previously inspected, and assessment is early Historical,
not a prospective blind future climate-shift evaluation.
"""
from __future__ import annotations
import argparse,hashlib,json,csv
from pathlib import Path
import numpy as np
STATUS="v627_FROZEN_V626_1970S_INTERNAL_ASSESSMENT_YEAR_PAIRED_UNCERTAINTY_NOT_BLIND"
SOURCE_STATUS="v626_FROZEN_1960S_SELECTED_FNO_OFFSETS_1970S_INTERNAL_HISTORICAL_ASSESSMENT_NOT_BLIND"
GCMS=("CESM2","CNRM-CM6-1")
YEARS=tuple(range(1970,1980))
COUNTS=("TP","FP","FN","TN")
METRICS=("recall","precision","FPR")
SEED=20261208
BOOTSTRAPS=10000
GRIDS={"CESM2":(24,36),"CNRM-CM6-1":(16,32)}

def rates(q):
    tp,fp,fn,tn=(int(q[k]) for k in COUNTS)
    if min(tp,fp,fn,tn)<0:
        raise ValueError("Invalid original negative confusion count")
    return {"recall":tp/(tp+fn) if tp+fn else None,
            "precision":tp/(tp+fp) if tp+fp else None,
            "FPR":fp/(fp+tn) if fp+tn else None}

def verify(d):
    if (d.get("status")!=SOURCE_STATUS or d.get("GCMs")!=list(GCMS)
        or d.get("calibration_years_not_reopened")!=list(range(1960,1970))
        or d.get("internal_assessment_years")!=list(YEARS)
        or d.get("assessment_only_frozen_selected_offset") is not True
        or d.get("other_four_offsets_not_evaluated_on_1970s") is not True
        or d.get("1970s_used_to_select_or_modify_offset") is not False
        or d.get("no_new_FNO_training") is not True
        or d.get("P95_refitted") is not False
        or d.get("future_SSP_tas_chunks_read")!=0
        or d.get("early_Historical_internal_assessment_only") is not True
        or len(d.get("GCM_results",[]))!=2):
        raise ValueError("Original frozen selected-only 1970s source contract changed")
    cohorts={}
    for g in d["GCM_results"]:
        name=g.get("GCM")
        if (name not in GCMS or name in cohorts
            or g.get("selected_offset_from_1960s_K")!=0.
            or g.get("source_assessment_Historical_years")!=list(YEARS)
            or len(g.get("per_year_internal_assessment",[]))!=10):
            raise ValueError("Original GCM source/selected offset missing or changed")
        annual={}
        for yr in g["per_year_internal_assessment"]:
            year=yr["Historical_year"]
            if (year not in YEARS or year in annual
                or yr.get("selected_1960s_only_offset_K")!=0.
                or yr.get("no_1970s_offset_selection") is not True
                or len(yr.get("fno_RMSE_by_recursive_day_K",[]))!=5
                or len(yr.get("Persistence_RMSE_by_recursive_day_K",[]))!=5):
                raise ValueError("Original source 1970s assessment incomplete or duplicate")
            x=yr["selected_frozen_FNO_vs_Persistence_event_scores"]
            if (x.get("original_five_day_windows")!=87
                or x.get("forecast_lead_horizon_days")!=5
                or x.get("min_strict_above_p95_run_days")!=3
                or x.get("event_run_between_launches_allowed") is not False
                or x.get("validation_selected_threshold") is not False):
                raise ValueError("Original source event horizon/threshold inconsistent")
            for model in ("FNO","Persistence"):
                q=x[model]
                if (sum(q[k] for k in COUNTS)!=87*5*GRIDS[name][0]*GRIDS[name][1]
                    or q["TP"]+q["FN"]!=x["observed_qualified_event_days"]):
                    raise ValueError("Original source confusion totals or truth invalid")
                computed=rates(q)
                for key,oldkey in (("recall","recall"),("precision","precision"),("FPR","false_positive_rate")):
                    value=computed[key]
                    original=q[oldkey]
                    if (value is None)!=(original is None) or (value is not None and abs(value-original)>1e-12):
                        raise ValueError("Original source rates fail confusion replay")
            annual[year]=yr
        if set(annual)!=set(YEARS):
            raise ValueError("Incomplete original ten assessment years")
        cohorts[name]=annual
    if set(cohorts)!=set(GCMS):
        raise ValueError("Missing original GCM source result")
    return cohorts

def analyze(d,reps=BOOTSTRAPS,seed=SEED):
    if not 1000<=reps<=100000:
        raise ValueError("Bootstrap repeats outside fixed safe range")
    sources=verify(d)
    output=[]
    for ix,g in enumerate(GCMS):
        annual=sources[g]
        arr={model:np.array([
          [annual[year]["selected_frozen_FNO_vs_Persistence_event_scores"][model][c]
           for c in COUNTS] for year in YEARS],dtype=np.int64)
          for model in ("FNO","Persistence")}
        ids=np.random.default_rng(seed+ix).integers(0,10,size=(reps,10))
        actual={m:rates(dict(zip(COUNTS,map(int,v.sum(axis=0))))) for m,v in arr.items()}
        r={}
        for metric in METRICS:
            difference=actual["FNO"][metric]-actual["Persistence"][metric] if (
                actual["FNO"][metric] is not None and actual["Persistence"][metric] is not None) else None
            if difference is None:raise ValueError("Original yearly pooled rate is undefined")
            boot=[]
            for inds in ids:
                f=rates(dict(zip(COUNTS,map(int,arr["FNO"][inds].sum(axis=0)))))[metric]
                p=rates(dict(zip(COUNTS,map(int,arr["Persistence"][inds].sum(axis=0)))))[metric]
                if f is None or p is None:
                    raise ValueError("Undefined resampled rate, confidence bound blocked")
                boot.append((f-p)*100)
            year_deltas=[]
            for year in YEARS:
                x=annual[year]["selected_frozen_FNO_vs_Persistence_event_scores"]
                f=rates(x["FNO"])[metric];p=rates(x["Persistence"])[metric]
                year_deltas.append(None if f is None or p is None else f-p)
            lower,upper=np.quantile(boot,[.025,.975])
            r[metric]={
               "FNO_pooled_percent":actual["FNO"][metric]*100,
               "Persistence_pooled_percent":actual["Persistence"][metric]*100,
               "FNO_minus_Persistence_percentage_points":difference*100,
               "paired_calendar_year_95_CI_percentage_points":[float(lower),float(upper)],
               "years_FNO_higher":sum(v is not None and v>0 for v in year_deltas),
               "years_FNO_lower":sum(v is not None and v<0 for v in year_deltas),
               "years_equal":sum(v==0 for v in year_deltas if v is not None),
               "years_undefined":sum(v is None for v in year_deltas)
            }
        output.append({
          "GCM":g,"1960s_selected_frozen_offset_K":0.,
          "original_1970s_Historical_years":list(YEARS),
          "original_FNO_vs_Persistence_event_metrics":r,
          "original_source_per_year_confusions":[
            {"year":year,**annual[year]["selected_frozen_FNO_vs_Persistence_event_scores"]}
            for year in YEARS]
        })
    return {
      "status":STATUS,"GCMs":list(GCMS),
      "original_1970s_years":list(YEARS),"paired_calendar_year_bootstrap_reps":reps,
      "bootstrap_seed_first_GCM":seed,"FNO_offsets_selected_before_assessment":True,
      "new_FNO_training":False,"P95_refitted":False,"offset_reselected":False,
      "Historical_temperature_chunks_read":0,"future_SSP_TAS_chunks_read":0,
      "early_Historical_internal_assessment_not_blind":True,
      "between_year_serial_dependence_not_modeled":True,
      "overlapping_forecast_launches_not_independent":True,
      "prospective_SSP_generalization_established":False,
      "GCM_results":output
    }

def run(source_path,out_dir):
    p=Path(source_path)
    raw=p.read_bytes()
    result=analyze(json.loads(raw))
    result["original_v626_JSON_SHA256"]=hashlib.sha256(raw).hexdigest()
    out=Path(out_dir)
    if out.exists():raise FileExistsError("Do not overwrite frozen 1970s source audit")
    out.mkdir(parents=True)
    (out/"v627_two_GCM_1970s_internal_assessment_10k_paired_year_CI_NOT_BLIND.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (out/"v627_two_GCM_1970s_internal_assessment_event_rates_CI.csv").open("w",newline="") as f:
        fields=("GCM","metric","FNO_percent","Persistence_percent","difference_pp",
                "lower95_pp","upper95_pp","years_FNO_higher","years_FNO_lower")
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for g in result["GCM_results"]:
            for metric,x in g["original_FNO_vs_Persistence_event_metrics"].items():
                w.writerow(dict(zip(fields,(g["GCM"],metric,x["FNO_pooled_percent"],
                   x["Persistence_pooled_percent"],x["FNO_minus_Persistence_percentage_points"],
                   *x["paired_calendar_year_95_CI_percentage_points"],
                   x["years_FNO_higher"],x["years_FNO_lower"]))))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v626-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run(a.v626_source,a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="GCM_results"},indent=2))
