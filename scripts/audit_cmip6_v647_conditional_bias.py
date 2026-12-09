"""v6.47 archived source audit of conditional extreme-event temperature bias.

No source TAS, forecast, checkpoint or 1970s/SSP data read. Authenticate every
original 600-row v6.47 record and compute pooled conditional means with
paired whole-calendar-year descriptive bootstrap within each source GCM.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v646_source_fn_partition import (
    verify as verify_v646, GCMS, SEEDS, EPOCHS, YEARS, LEADS, A, B
)
SOURCE="v647_ORIGINAL_HISTORICAL_CONDITIONAL_EVENT_TEMPERATURE_MARGIN_DIAGNOSTICS_NOT_BLIND"
STATUS="v647_AUTHENTIC_CONDITIONAL_EVENT_BIAS_MARGINS_REPLAY_NOT_BLIND"
STRATA=("event","FN","FN_below","FN_run_break")
METRICS=("FNO_error_sum_K","Persistence_error_sum_K","true_margin_sum_K",
         "FNO_margin_sum_K","Persistence_margin_sum_K")
REPS=10000
SEED=20261209

def validate(raw):
    d=json.loads(raw)
    if (d.get("status")!=SOURCE or d.get("number_annual_lead_rows")!=600
        or len(d.get("rows",[]))!=600
        or d.get("conditional_event_and_FN_temperature_sums") is not True
        or d.get("conditioned_on_truth_qualified_3day_event") is not True
        or d.get("all_original_FNO_FN_partitioned") is not True
        or d.get("per_year_lead_confusion_and_aggregate_RMSE_reproduce_v640") is not True
        or d.get("original_2005_2014_tas_chunk_sha256_verified") is not True
        or d.get("original_1970s_assessment_TAS_chunks_read")!=0
        or d.get("future_SSP_TAS_chunks_read")!=0
        or d.get("prospective_SSP_generalization") is not False):
        raise ValueError("Original conditional source/provenance gate changed")
    compatible={**d,"status":"v646_REAL_HISTORICAL_FIVE_DAY_FN_SINGLE_DAY_VS_STREAK_BREAK_NOT_BLIND"}
    rows=verify_v646(json.dumps(compatible).encode())
    for key,r in rows.items():
        if r["cond_event_count"]!=r["truth_event_positive"] or r["cond_FN_count"]!=r["FNO_FN"] or r["cond_FN_below_count"]!=r[A] or r["cond_FN_run_break_count"]!=r[B]:
            raise ValueError("Original truth-qualified event/FN conditional denominators changed")
        if r["cond_FN_below_count"]+r["cond_FN_run_break_count"]!=r["cond_FN_count"]:
            raise ValueError("FN subtype conditional sum mismatch")
        for category in STRATA:
            n=r[f"cond_{category}_count"]
            if type(n) is not int or n<0:raise ValueError("Invalid conditional count")
            for metric in METRICS:
                x=r[f"cond_{category}_{metric}"]
                if not isinstance(x,(int,float)) or not np.isfinite(x):raise ValueError("Non-finite conditional temperature sum")
            if r[f"cond_{category}_FNO_squared_error_sum_K2"]<0:raise ValueError("Negative original SSE")
        for b in range(4):
            for field in ("event_FNO_error_sum_K","event_FNO_margin_sum_K","event_Persistence_error_sum_K","FN_FNO_margin_sum_K"):
                value=r[f"margin_bin{b}_{field}"]
                if not np.isfinite(value):raise ValueError("Nonfinite original margin temperature sum")
        for suffix in ("FNO_error_sum_K","Persistence_error_sum_K","true_margin_sum_K","FNO_margin_sum_K","Persistence_margin_sum_K"):
            reconstructed=r[f"cond_FN_below_{suffix}"]+r[f"cond_FN_run_break_{suffix}"]
            if abs(reconstructed-r[f"cond_FN_{suffix}"])>1e-7*max(1,abs(r[f"cond_FN_{suffix}"])):
                raise ValueError("Conditional FN subgroup temperature sums do not reconcile")
        for name,whole in (("event_FNO_error_sum_K","cond_event_FNO_error_sum_K"),
                           ("event_FNO_margin_sum_K","cond_event_FNO_margin_sum_K"),
                           ("event_Persistence_error_sum_K","cond_event_Persistence_error_sum_K"),
                           ("FN_FNO_margin_sum_K","cond_FN_FNO_margin_sum_K")):
            total=sum(r[f"margin_bin{b}_{name}"] for b in range(4))
            if abs(total-r[whole])>1e-7*max(1,abs(r[whole])):
                raise ValueError("Original margin-stratified temperature sums mismatch")
    return rows

def rate_ci(num,den,ids):
    x=np.asarray(num,dtype=float); y=np.asarray(den,dtype=float)
    n=x.sum();d=y.sum()
    if d<=0: return (None,None,None,0)
    draw_den=y[ids].sum(axis=1)
    ok=draw_den>0
    if ok.sum()<.9*len(ok):raise ValueError("Too many undefined year-block resamples")
    vals=x[ids][ok].sum(axis=1)/draw_den[ok]
    lo,hi=np.quantile(vals,[.025,.975])
    return float(n/d),float(lo),float(hi),int(ok.sum())

def audit(raw,reps=REPS,seed=SEED):
    if not 100<=reps<=100000 or type(seed) is not int:raise ValueError("Invalid bootstrap contract")
    rows=validate(raw)
    arm=[];lead_rows=[];margin=[]
    for gi,g in enumerate(GCMS):
        ids=np.random.default_rng(seed+gi).integers(0,len(YEARS),size=(reps,len(YEARS)))
        for s in SEEDS:
            for ep in EPOCHS:
                yr={year:[rows[(g,s,ep,year,lead)] for lead in LEADS] for year in YEARS}
                for subset,lead in (("all",None),*((str(x),x) for x in LEADS)):
                    source=[yr[y] if lead is None else [yr[y][lead-1]] for y in YEARS]
                    for category in STRATA:
                        n=[sum(r[f"cond_{category}_count"] for r in rs) for rs in source]
                        name={"event":"All truth-qualified event days","FN":"FNO false negative event days","FN_below":"FNO FN at/below P95","FN_run_break":"FNO FN above P95 with broken event run"}[category]
                        vals={}
                        for field in METRICS:
                            num=[sum(r[f"cond_{category}_{field}"] for r in rs) for rs in source]
                            p,low,high,defined=rate_ci(num,n,ids)
                            vals[field.replace("_sum_K","_mean_K")] = p
                            if field=="FNO_error_sum_K":
                                vals["yearpaired_FNO_error_CI_low_K"]=low
                                vals["yearpaired_FNO_error_CI_high_K"]=high
                                vals["yearpaired_defined_resamples"]=defined
                        rec={"GCM":g,"seed":s,"epochs":ep,"lead":subset,
                             "stratum":category,"stratum_description":name,
                             "qualified_event_unit_count":int(sum(n)),**vals}
                        if lead is None:arm.append(rec)
                        else:lead_rows.append(rec)
                for b in range(4):
                    source=[yr[y] for y in YEARS]
                    n=[sum(r[f"event_margin_bin{b}_positive"] for r in rs) for rs in source]
                    misses=[sum(r[f"event_margin_bin{b}_FNO_missed"] for r in rs) for rs in source]
                    for field in ("event_FNO_error_sum_K","event_FNO_margin_sum_K","event_Persistence_error_sum_K","FN_FNO_margin_sum_K"):
                        numerator=[sum(r[f"margin_bin{b}_{field}"] for r in rs) for rs in source]
                        denominator=misses if field=="FN_FNO_margin_sum_K" else n
                        p,low,high,defined=rate_ci(numerator,denominator,ids)
                        margin.append({"GCM":g,"seed":s,"epochs":ep,"margin_bin":b,
                          "margin_K":("[0,0.5)","[0.5,1)","[1,2)","[2,infinity)")[b],
                          "conditional":field,
                          "qualified_event_units":int(sum(n)),"FNO_event_FN_units":int(sum(misses)),
                          "conditional_mean_K":p,"yearpaired_CI_low_K":low,"yearpaired_CI_high_K":high,
                          "defined_bootstrap_samples":defined})
    if len(arm)!=48 or len(lead_rows)!=240 or len(margin)!=192:
        raise ValueError("Incomplete original source strata")
    return {"status":STATUS,"original_v647_JSON_SHA256":hashlib.sha256(raw).hexdigest(),
      "original_600_source_lead_rows_validated":True,"bootstrap_reps":reps,
      "paired_resampling_by_whole_calendar_year_and_GCM":True,
      "six_fixed_model_arms_not_independent_climate_realizations":True,
      "source_Historical_previously_inspected_not_blind":True,
      "no_1970s_Historical_TAS_read":True,"future_SSP_TAS_chunks_read":0,
      "new_inference":False,"causal_forecast_smoothing_claim":False,
      "per_arm_conditioned_event_error":arm,
      "per_lead_conditioned_event_error":lead_rows,
      "per_intensity_conditioned_error":margin}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v647",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    result=audit(a.v647.read_bytes())
    if a.output_dir.exists():raise FileExistsError("No overwritten source results")
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"v647_authenticated_conditional_event_bias_summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for name,key in (("S15_conditional_event_bias_12arms.csv","per_arm_conditioned_event_error"),
                     ("S16_conditional_event_bias_5leads.csv","per_lead_conditioned_event_error"),
                     ("S17_conditional_event_bias_P95_margins.csv","per_intensity_conditioned_error")):
        rows=result[key]
        with (a.output_dir/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader();w.writerows(rows)
    print(result["status"],result["original_v647_JSON_SHA256"])
    for r in result["per_arm_conditioned_event_error"]:
        if r["stratum"] in ("event","FN"):
            print("ARM",r["GCM"],r["seed"],r["epochs"],r["stratum"],
                  "N",r["qualified_event_unit_count"],
                  "FNO_bias_K",r["FNO_error_mean_K"],
                  "Persist_bias_K",r["Persistence_error_mean_K"],
                  "FNO_vs_P95_margin_K",r["FNO_margin_mean_K"],
                  "obs_vs_P95_margin_K",r["true_margin_mean_K"])
if __name__=="__main__":main()
