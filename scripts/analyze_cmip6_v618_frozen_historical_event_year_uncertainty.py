"""E1 v6.18 source-locked event Recall/Precision/FPR uncertainty.

Uses ONLY original v6.17 20 GCM-year confusion matrices, immutable SHA
against the actual archived artifact; no temperature reads, model loads or
threshold recalibration. Descriptive exploratory *post hoc* 10,000 paired
calendar-year bootstrap. Statistics are pooled per resample of complete years,
not grid-pixel independence; annual serial dependence is not represented.
All Historical validation was previously inspected: no blind-test claim.
"""
from __future__ import annotations
import argparse,hashlib,json,csv,math
from pathlib import Path
import numpy as np

STATUS="v618_FROZEN_V617_HISTORICAL_EVENT_TRADEOFF_YEAR_BOOTSTRAP_NOT_BLIND"
ORIGINAL="v617_TWO_GCM_FROZEN_HISTORICAL_JJA_MONTHLY_TRAIN_P95_FIVEDAY_EVENT_RUNS_NOT_BLIND"
GCMS=("CESM2","CNRM-CM6-1")
YEARS=tuple(range(2005,2015))
MODELS=("FNO","Persistence")
METRICS=("recall","precision","false_positive_rate")
NBOOT=10000
SEED=20261207
COUNTS=("TP","FP","FN","TN")
GRID={"CESM2":(24,36),"CNRM-CM6-1":(16,32)}

def rates(c):
    tp,fp,fn,tn=[int(c[k]) for k in COUNTS]
    if any(v<0 for v in (tp,fp,fn,tn)):
        raise ValueError("Negative source-event confusion cell")
    return {
        "recall":tp/(tp+fn) if tp+fn else None,
        "precision":tp/(tp+fp) if tp+fp else None,
        "false_positive_rate":fp/(fp+tn) if fp+tn else None
    }

def check_source(source):
    if (source.get("status")!=ORIGINAL
        or source.get("model_trained") is not False
        or source.get("threshold_fitted_on_validation") is not False
        or source.get("threshold_fitted_on_future_SSP") is not False
        or source.get("original_future_SSP_tas_chunks_read")!=0
        or source.get("future_climate_shift_event_skill_established") is not False
        or source.get("independent_blind_validation_claim") is not False
        or source.get("coarse_grid_unweighted_event_scores") is not True
        or source.get("GCMs")!=list(GCMS)
        or len(source.get("GCM_results",[]))!=2):
        raise ValueError("Original Historical-only event result provenance changed")
    indexed={r["GCM"]:r for r in source["GCM_results"]}
    if set(indexed)!=set(GCMS):
        raise ValueError("Original two-GCM event inventory missing or duplicate")
    ret={}
    for g in GCMS:
        x=indexed[g]
        if (x.get("coarse_grid")!=list(GRID[g])
            or x.get("monthly_train_only_p95_quantile")!=.95
            or x.get("original_train_1980_2004_years")!=list(range(1980,2005))
            or x.get("original_validation_years")!=list(YEARS)
            or x.get("source_v615_recursive_RMSE_replayed_all_5leads_10years") is not True
            or x.get("checkpoint_SHA256") is None
            or set(x.get("monthly_train_only_P95_sha256",{}))!={"6","7","8"}
            or len(x.get("per_year_event_rows",[]))!=10):
            raise ValueError("Original training P95 or full validation evidence incomplete")
        years={}
        for y in x["per_year_event_rows"]:
            yr=y["Historical_year"]
            if yr not in YEARS or yr in years or (y.get("forecast_lead_horizon_days")!=5
               or y.get("min_strict_above_p95_run_days")!=3
               or y.get("event_run_between_launches_allowed") is not False
               or y.get("area_weighted") is not False
               or y.get("validation_selected_threshold") is not False
               or y.get("original_five_day_windows")!=87):
                raise ValueError("Duplicate/bad Historical event cohort")
            original_positive=y["observed_qualified_event_days"]
            for model in MODELS:
                c=y[model]
                if sum(int(c[k]) for k in COUNTS)!=87*5*math.prod(GRID[g]):
                    raise ValueError("Incomplete original forecast-grid confusion")
                if int(c["TP"])+int(c["FN"])!=original_positive:
                    raise ValueError("Original observed event-day totals differ")
                recomputed=rates(c)
                for metric in METRICS:
                    prev=c[metric]
                    current=recomputed[metric]
                    if (current is None)!=(prev is None):
                        raise ValueError("Original undefined precision/recall changed")
                    if current is not None and abs(current-prev)>1e-12:
                        raise ValueError("Original event metric and counts inconsistent")
            years[yr]=y
        if set(years)!=set(YEARS):
            raise ValueError("Historical event years incomplete")
        ret[g]=years
    return ret

def from_sample_years(years,chosen,model):
    return {k:sum(years[int(y)][model][k] for y in chosen) for k in COUNTS}

def analyze(source,seed=SEED,nboot=NBOOT):
    if not (1000<=nboot<=100000):
        raise ValueError("Bootstrap allocation outside configured bound")
    indexed=check_source(source)
    result=[]
    for ix,g in enumerate(GCMS):
        cohort=indexed[g]
        rng=np.random.default_rng(seed+ix)
        indices=rng.integers(0,10,size=(nboot,10))
        original={m:from_sample_years(cohort,YEARS,m) for m in MODELS}
        pool={m:rates(original[m]) for m in MODELS}
        rows=[]
        for yr in YEARS:
            model_rates={m:rates(cohort[yr][m]) for m in MODELS}
            rows.append({"Historical_year":yr,"FNO":model_rates["FNO"],
                         "Persistence":model_rates["Persistence"]})
        measures={}
        for metric in METRICS:
            raw_f=pool["FNO"][metric]
            raw_p=pool["Persistence"][metric]
            difference=None if raw_f is None or raw_p is None else raw_f-raw_p
            boot=[]
            for sel in indices:
                selected=[YEARS[int(i)] for i in sel]
                rate_f=rates(from_sample_years(cohort,selected,"FNO"))[metric]
                rate_p=rates(from_sample_years(cohort,selected,"Persistence"))[metric]
                if rate_f is not None and rate_p is not None:
                    boot.append(rate_f-rate_p)
            if len(boot)!=nboot:
                raise ValueError("Undefined bootstrap event-rate denominator; no false CI")
            ci=np.quantile(boot,[.025,.975])
            annual_delta=[
                (row["FNO"][metric]-row["Persistence"][metric])
                if row["FNO"][metric] is not None and row["Persistence"][metric] is not None else None
                for row in rows
            ]
            measures[metric]={
                "FNO_pooled":raw_f,"Persistence_pooled":raw_p,
                "FNO_minus_Persistence_percentage_points":None if difference is None else difference*100,
                "paired_year_cluster_bootstrap_95_CI_percentage_points":[float(v)*100 for v in ci],
                "annual_years_FNO_greater":sum(v is not None and v>0 for v in annual_delta),
                "annual_years_FNO_lower":sum(v is not None and v<0 for v in annual_delta),
                "annual_years_equal":sum(v is not None and v==0 for v in annual_delta),
                "annual_years_undefined":sum(v is None for v in annual_delta)
            }
        result.append({
            "GCM":g,"coarse_grid":list(GRID[g]),
            "p95_monthly_train_only":True,
            "original_frozen_v613_checkpoint_SHA256":source["GCM_results"][ix]["checkpoint_SHA256"],
            "original_cumulative_confusions":original,
            "metrics":measures,"annual_rates":rows,
            "source_Historical_year_count":10,
            "source_original_5day_horizon_count_per_year":87
        })
    return {
        "status":STATUS,"original_v617_artifact_source_required":True,
        "GCMs":list(GCMS),"validation_years":list(YEARS),
        "model_trained":False,"threshold_fitted":False,
        "temperature_chunks_read":0,"SSP_future_tas_chunks_read":0,
        "descriptive_exploratory_post_hoc":True,
        "prior_Historical_validation_data_inspected":True,
        "year_bootstrap_reps":nboot,"seed":seed,
        "resampling_unit":"complete GCM-specific Historical calendar year, not grid cells, launches or forecast days",
        "dependence_between_years_not_modeled":True,
        "same_event_definition_as_v617":True,
        "not_independent_blind_test":True,
        "SSP_event_generalization_established":False,
        "GCM_results":result
    }

def run(source_path,outdir):
    path=Path(source_path)
    source=json.loads(path.read_text())
    result=analyze(source)
    result["original_v617_JSON_SHA256"]=hashlib.sha256(path.read_bytes()).hexdigest()
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite original event analysis")
    out.mkdir(parents=True)
    (out/"v618_original_frozen_Historical_P95_event_yearpaired_tradeoff_CI.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    fields=("GCM","metric","FNO","Persistence","delta_percentage_points",
            "lower_95_CI_pp","upper_95_CI_pp","better_years","worse_years","undefined_years")
    with (out/"v618_Historical_event_P95_recall_precision_FPR_comparison.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=fields)
        writer.writeheader()
        for x in result["GCM_results"]:
            for metric,d in x["metrics"].items():
                writer.writerow(dict(zip(fields,[
                    x["GCM"],metric,d["FNO_pooled"],d["Persistence_pooled"],
                    d["FNO_minus_Persistence_percentage_points"],
                    *d["paired_year_cluster_bootstrap_95_CI_percentage_points"],
                    d["annual_years_FNO_greater"],d["annual_years_FNO_lower"],
                    d["annual_years_undefined"]
                ])))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v617-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run(a.v617_source,a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="GCM_results"},indent=2))
