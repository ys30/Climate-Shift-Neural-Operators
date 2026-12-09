"""v6.38 retrospective event-prevalence and threshold policy diagnostic.

Consumes only original archived v6.26 and v6.27 JSON, fully authenticated by
the existing v6.33 statistical replay. No new forecast or SSP target reads.
"""
import argparse, csv, json
from pathlib import Path
from scripts.audit_cmip6_v633_original_v626_v627_archive_replay import audit

def diagnose(raw626,raw627,reps=10000):
    d=audit(raw626,raw627,reps=reps)
    by={}
    annual=[]
    for g in ("CESM2","CNRM-CM6-1"):
        years=[x for x in d["per_year_counts_and_rates"] if x["GCM"]==g]
        if len(years)!=10 or len({x["year"] for x in years})!=10:
            raise ValueError("Need all ten original years and one GCM cohort")
        positive=sum(x["truth_qualified_event_days"] for x in years)
        total=sum(x["total_launch_day_cells"] for x in years)
        fno_tp=sum(x["FNO_TP"] for x in years)
        p_tp=sum(x["Persistence_TP"] for x in years)
        if positive<=0 or total<=positive:raise ValueError("Undefined original event prevalence")
        po={
          "GCM":g,"truth_event_prevalence_percent":100*positive/total,
          "number_source_years":10,"number_event_positive_scored_units":positive,
          "number_scored_units":total,
          "FNO_true_positive_days":fno_tp,
          "Persistence_true_positive_days":p_tp,
          "FNO_missed_true_event_days":positive-fno_tp,
          "Persistence_missed_true_event_days":positive-p_tp,
          "FNO_additional_missed_event_day_units":p_tp-fno_tp,
          "FNO_recall_lower_in_all_years":all(x["FNO_Recall"]<x["Persistence_Recall"] for x in years),
        }
        if not po["FNO_recall_lower_in_all_years"]:
            raise ValueError("Original ten-year recall sign finding changed")
        by[g]=po
        for x in years:
            pos=x["truth_qualified_event_days"]
            total_y=x["total_launch_day_cells"]
            annual.append({"GCM":g,"year":x["year"],
               "event_positive_units":pos,"total_units":total_y,
               "prevalence_percent":100*pos/total_y,
               "FNO_recall_percent":None if x["FNO_Recall"] is None else 100*x["FNO_Recall"],
               "Persistence_recall_percent":None if x["Persistence_Recall"] is None else 100*x["Persistence_Recall"],
               "FNO_minus_Persistence_recall_pp":None if x["FNO_Recall"] is None else 100*(x["FNO_Recall"]-x["Persistence_Recall"]),
               "FNO_FPR_percent":100*x["FNO_FPR"],"Persistence_FPR_percent":100*x["Persistence_FPR"],
               "FNO_precision_percent":None if x["FNO_Precision"] is None else 100*x["FNO_Precision"],
               "Persistence_precision_percent":None if x["Persistence_Precision"] is None else 100*x["Persistence_Precision"]})
    return {"status":"v638_AUTHENTIC_HISTORICAL_CONFUSION_PREVALENCE_DIAGNOSTICS_NOT_PROSPECTIVE",
       "source_v626_SHA256":d["original_v626_SHA256"],
       "source_v627_SHA256":d["original_v627_SHA256"],
       "source_bootstrap_replayed_exactly":True,
       "actual_future_SSP_TAS_reads":0,
       "new_FNO_inference":False,
       "independent_2060s_SSP_generalization_established":False,
       "selected_offset_source":"1960s_fpr_constrained_selection_retrospective_0K",
       "selection_bias_warning":"FPR constrained against Persistence during 1960s; the 1970s FPR/Recall tradeoff is policy-dependent and not a model-universal ranking.",
       "independence_warning":"Year-level observations can be correlated; overlapping launch-day/cell units are not independent physical event episodes.",
       "per_GCM":by,"per_year":annual}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v626",type=Path,required=True);p.add_argument("--v627",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
    d=diagnose(a.v626.read_bytes(),a.v627.read_bytes())
    a.output_dir.mkdir(parents=True,exist_ok=False)
    (a.output_dir/"v638_Historical_event_prevalence_scoring_audit.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    rows=d["per_year"]
    with (a.output_dir/"v638_Historical_20_year_prevalence_and_rates.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print(d["status"])
if __name__=="__main__":main()
