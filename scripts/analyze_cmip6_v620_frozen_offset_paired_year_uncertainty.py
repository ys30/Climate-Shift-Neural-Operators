"""v6.20 source-locked five-offset FNO Historical hot-event tradeoff audit.

Only original v6.19 result JSON. No temperatures, checkpoints, P95,
retraining, selection of an 'optimal' offset, or future SSP TAS.
Year-block paired bootstrap 10k reps, identical year index per model/offset.
This is retrospective sensitivity to previously inspected Historical data.
"""
from __future__ import annotations
import argparse, hashlib, json, csv
from pathlib import Path
import numpy as np
from scripts.analyze_cmip6_v618_frozen_historical_event_year_uncertainty import rates

STATUS="v620_FROZEN_V619_FIVE_OFFSET_HISTORICAL_EVENT_PAIRED_YEAR_UNCERTAINTY_NOT_CALIBRATED"
SOURCE_STATUS="v619_FIXED_OFFSETS_FROZEN_HISTORICAL_P95_EVENT_SENSITIVITY_NOT_CALIBRATED"
GCMS=("CESM2","CNRM-CM6-1")
YEARS=tuple(range(2005,2015))
OFFSETS=(-1.0,-0.5,0.0,0.5,1.0)
METRICS=("recall","precision","false_positive_rate")
COUNTS=("TP","FP","FN","TN")
SEED=20261207
REPS=10000
GRIDS={"CESM2":(24,36),"CNRM-CM6-1":(16,32)}

def verify(source):
    if (source.get("status")!=SOURCE_STATUS
        or tuple(source.get("offsets_K",()))!=OFFSETS
        or source.get("GCMs")!=list(GCMS)
        or source.get("model_trained") is not False
        or source.get("offset_selection_or_tuning_performed") is not False
        or source.get("zero_offset_exact_source_replayed_all_years") is not True
        or source.get("original_future_SSP_tas_chunks_read")!=0
        or source.get("threshold_fitted_on_validation") is not False
        or source.get("threshold_fitted_on_future_SSP") is not False
        or source.get("independent_blind_validation_claim") is not False
        or len(source.get("GCM_results",[]))!=2):
        raise ValueError("Original v6.19 source gate invalid")
    records={}
    for gsource in source["GCM_results"]:
        g=gsource["GCM"]
        if (g not in GCMS or g in records
            or gsource.get("coarse_grid")!=list(GRIDS[g])
            or gsource.get("original_validation_years")!=list(YEARS)
            or gsource.get("original_train_1980_2004_years")!=list(range(1980,2005))
            or gsource.get("original_v617_zero_offset_confusions_replayed") is not True
            or len(gsource.get("per_year_fixed_offset_rows",[]))!=10):
            raise ValueError("GCM/years/source zero-offset replay missing")
        byyear={}
        for y in gsource["per_year_fixed_offset_rows"]:
            yr=y["Historical_year"]
            if (yr not in YEARS or yr in byyear
                or y.get("zero_offset_exact_v617_source_replay") is not True
                or len(y.get("fixed_offset_scores",[]))!=5):
                raise ValueError("Original year/source offset cohort invalid")
            offsets={}
            baseline=None
            observed=None
            for entry in y["fixed_offset_scores"]:
                k=entry["offset_K"]
                if k not in OFFSETS or k in offsets:
                    raise ValueError("Missing/duplicated prespecified offset")
                x=entry["scores"]
                if (x.get("original_five_day_windows")!=87
                    or x.get("forecast_lead_horizon_days")!=5
                    or x.get("min_strict_above_p95_run_days")!=3
                    or x.get("event_run_between_launches_allowed") is not False
                    or x.get("validation_selected_threshold") is not False):
                    raise ValueError("Original fixed hot-event definition changed")
                for model in ("FNO","Persistence"):
                    c=x[model]
                    if any(type(c[q]) is not int or c[q]<0 for q in COUNTS):
                        raise ValueError("Missing or invalid original confusion counts")
                    if sum(c[q] for q in COUNTS)!=87*5*GRIDS[g][0]*GRIDS[g][1]:
                        raise ValueError("Invalid full forecast cell counts")
                    if c["TP"]+c["FN"]!=x["observed_qualified_event_days"]:
                        raise ValueError("Source truth hot-event days inconsistent")
                    for metric,z in rates(c).items():
                        if (z is None)!=(c[metric] is None) or (z is not None and abs(z-c[metric])>1e-12):
                            raise ValueError("Original source event ratios mismatched counts")
                if baseline is None:
                    baseline={q:x["Persistence"][q] for q in COUNTS}
                    observed=x["observed_qualified_event_days"]
                elif (baseline!={q:x["Persistence"][q] for q in COUNTS}
                      or observed!=x["observed_qualified_event_days"]):
                    raise ValueError("Persistence or Historical truth changed with forecast offset")
                offsets[k]=x
            if set(offsets)!=set(OFFSETS):
                raise ValueError("Five fixed offsets absent")
            byyear[yr]=offsets
        if set(byyear)!=set(YEARS):
            raise ValueError("Ten original Historical years absent")
        records[g]=byyear
    if set(records)!=set(GCMS):
        raise ValueError("Two original GCMs incomplete")
    return records

def pooled(rows,model):
    c={q:sum(z[model][q] for z in rows) for q in COUNTS}
    return rates(c)

def analyze(source,seed=SEED,reps=REPS):
    if not 1000<=reps<=100000:
        raise ValueError("Year bootstrap reps out of bounds")
    records=verify(source)
    output=[]
    for ig,g in enumerate(GCMS):
        byyear=records[g]
        rng=np.random.default_rng(seed+ig)
        draws=rng.integers(0,10,size=(reps,10))
        for offset in OFFSETS:
            rows=[byyear[y][offset] for y in YEARS]
            a=pooled(rows,"FNO")
            b=pooled(rows,"Persistence")
            annual=[{m:rates(x["FNO"])[m]-rates(x["Persistence"])[m]
                     for m in METRICS} for x in rows]
            stats={}
            for m in METRICS:
                if a[m] is None or b[m] is None or any(z[m] is None for z in annual):
                    raise ValueError("Undefined original metric denominator; no invented CI")
                delta=(a[m]-b[m])*100.
                differences=[]
                for idxs in draws:
                    sample=[rows[int(i)] for i in idxs]
                    rf=pooled(sample,"FNO")[m]
                    rp=pooled(sample,"Persistence")[m]
                    if rf is None or rp is None:
                        raise ValueError("Undefined resampled event rate")
                    differences.append((rf-rp)*100.)
                lower,upper=np.quantile(differences,[.025,.975])
                yearly=np.array([x[m] for x in annual])
                stats[m]={
                    "FNO_pct":a[m]*100,
                    "Persistence_pct":b[m]*100,
                    "FNO_minus_Persistence_percentage_points":float(delta),
                    "paired_year_bootstrap_95_CI_percentage_points":[float(lower),float(upper)],
                    "years_FNO_higher":int((yearly>0).sum()),
                    "years_FNO_lower":int((yearly<0).sum()),
                    "years_tied":int((yearly==0).sum())
                }
            output.append({"GCM":g,"forecast_additive_offset_K":offset,
                           "original_Historical_year_count":10,
                           "original_v617_zero_offset_replayed":True,
                           "offset_not_selected_or_calibrated":True,
                           "metrics":stats})
    return {
        "status":STATUS,"offsets_K":list(OFFSETS),"GCMs":list(GCMS),
        "Historical_validation_years":list(YEARS),
        "source_GCM_year_offset_rows":100,
        "year_block_bootstrap_reps":reps,"seed":seed,
        "posthoc_exploratory_sensitivity":True,
        "no_best_offset_selected":True,
        "new_model_training":False,"P95_refitted":False,
        "original_Historical_temperature_chunks_read":0,
        "future_SSP_temperature_chunks_read":0,
        "blinded_Historical_validation":False,
        "prospective_SSP_event_skill_established":False,
        "rows":output
    }

def run(source_path,output_dir):
    p=Path(source_path)
    data=json.loads(p.read_text())
    report=analyze(data)
    report["original_v619_JSON_SHA256"]=hashlib.sha256(p.read_bytes()).hexdigest()
    out=Path(output_dir)
    if out.exists():raise FileExistsError("Original offset analysis would be overwritten")
    out.mkdir(parents=True)
    (out/"v620_source_locked_v619_fixed_offset_10k_yearpaired_event_CI.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    with (out/"v620_frozen_Historical_event_10_offset_trades.csv").open("w",newline="") as f:
        fields=("GCM","offset_K","metric","FNO_pct","Persistence_pct",
                "difference_pp","ci_lower_pp","ci_upper_pp","years_FNO_higher","years_FNO_lower")
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        for r in report["rows"]:
            for m,v in r["metrics"].items():
                w.writerow(dict(zip(fields,(r["GCM"],r["forecast_additive_offset_K"],m,
                    v["FNO_pct"],v["Persistence_pct"],
                    v["FNO_minus_Persistence_percentage_points"],
                    *v["paired_year_bootstrap_95_CI_percentage_points"],
                    v["years_FNO_higher"],v["years_FNO_lower"]))))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v619-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    report=run(a.v619_source,a.output_dir)
    print(json.dumps({k:v for k,v in report.items() if k!="rows"},indent=2))
