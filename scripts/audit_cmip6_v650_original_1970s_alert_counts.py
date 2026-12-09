"""v6.50 original 1970s positive-alert counts from authenticated v6.26/v6.27.

This reproduces each original confusion matrix through the v6.33 byte-level
source audit, not new forecast inference. All metrics retain overlapping
forecast-origin/day/cell score units, not unique physical heatwave episodes.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
from scripts.audit_cmip6_v633_original_v626_v627_archive_replay import audit
GCMS=("CESM2","CNRM-CM6-1")
STATUS="v650_AUTHENTIC_ORIGINAL_1970s_PREDICTED_POSITIVES_SOURCE_COUNTS_NOT_BLIND"

def summarize(raw626:bytes,raw627:bytes):
    source=audit(raw626,raw627)
    if (source.get("status")!="v633_AUTHENTIC_ORIGINAL_V626_V627_STATISTICAL_JSON_REPLAY_VERIFIED"
        or source.get("GCM_year_rows")!=20
        or source.get("bootstrap_replicates_per_GCM")!=10000
        or source.get("future_SSP_TAS_chunks_read")!=0
        or source.get("new_checkpoint_inference") is not False
        or source.get("published_v627_exact_deterministic_recomputation") is not True):
        raise ValueError("v6.33 source-chain contract changed")
    rows=source["per_year_counts_and_rates"]
    if {(x["GCM"],x["year"]) for x in rows}!={(g,y) for g in GCMS for y in range(1970,1980)}:
        raise ValueError("Duplicate/missing primary source year")
    output=[]
    annual=[]
    for g,total_expected in (("CESM2",3758400),("CNRM-CM6-1",2227200)):
        group=[x for x in rows if x["GCM"]==g]
        total=sum(x["total_launch_day_cells"] for x in group)
        observed=sum(x["truth_qualified_event_days"] for x in group)
        if total!=total_expected or observed<=0:
            raise ValueError("Original primary observed/total denominator differs")
        counts={}
        for model in ("FNO","Persistence"):
            z={c:sum(x[f"{model}_{c}"] for x in group) for c in ("TP","FP","FN","TN")}
            if any(v<0 or type(v) is not int for v in z.values()) or sum(z.values())!=total or z["TP"]+z["FN"]!=observed:
                raise ValueError("Original pooled event confusion non-reconcilable")
            counts[model]=z
        x={"GCM":g,"original_years":10,"original_scored_units":total,
           "original_truth_event_positive":observed,
           "truth_event_prevalence_percent":100*observed/total}
        for model,z in counts.items():
            x.update({f"{model}_{key}":z[key] for key in z})
            x[f"{model}_predicted_positive"]=z["TP"]+z["FP"]
            x[f"{model}_predicted_positive_fraction_percent"]=100*(z["TP"]+z["FP"])/total
            x[f"{model}_Recall_percent"]=100*z["TP"]/observed
            x[f"{model}_Precision_percent"]=100*z["TP"]/(z["TP"]+z["FP"]) if z["TP"]+z["FP"] else None
            x[f"{model}_FPR_percent"]=100*z["FP"]/(z["FP"]+z["TN"]) if z["FP"]+z["TN"] else None
        if x["FNO_Recall_percent"]>=x["Persistence_Recall_percent"]:
            raise ValueError("Original primary source recall ordering changed")
        output.append(x)
        for y in group:
            a={"GCM":g,"year":y["year"],"observed_event_positive":y["truth_qualified_event_days"],
               "total_scored_units":y["total_launch_day_cells"]}
            for model in ("FNO","Persistence"):
                for c in ("TP","FP","FN","TN"):
                    a[f"{model}_{c}"]=y[f"{model}_{c}"]
                a[f"{model}_predicted_positive"]=y[f"{model}_TP"]+y[f"{model}_FP"]
            annual.append(a)
    return {"status":STATUS,
        "original_v626_sha256":hashlib.sha256(raw626).hexdigest(),
        "original_v627_sha256":hashlib.sha256(raw627).hexdigest(),
        "source_original_statistical_bootstrap_replayed":True,
        "source_assessment_decade":"1970–1979 earlier than 1980–2004 training; not blind",
        "overlapping_launch_cell_units_not_independent_events":True,
        "future_SSP_TAS_chunks_read":0,"new_training_or_inference":False,
        "model_alert_policy":"1960s FPR-constrained, fixed 0 K",
        "original_per_GCM_counts":output,"original_20_annual_counts":annual}

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--v626",type=Path,required=True)
    a.add_argument("--v627",type=Path,required=True)
    a.add_argument("--output-dir",type=Path,required=True)
    q=a.parse_args()
    d=summarize(q.v626.read_bytes(),q.v627.read_bytes())
    if q.output_dir.exists():raise FileExistsError("Refuse replacement of source-locked table")
    q.output_dir.mkdir(parents=True)
    (q.output_dir/"v650_1970s_source_alert_counts_sha256.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    for f,k in (("Table1_original_1970s_positive_alert_counts.csv","original_per_GCM_counts"),
                ("TableS1_original_20year_confusion_counts.csv","original_20_annual_counts")):
        rows=d[k]
        with (q.output_dir/f).open("w",newline="") as out:
            w=csv.DictWriter(out,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    print("PASS",d["status"])
    for x in d["original_per_GCM_counts"]:
        print("PRIMARY",x["GCM"],
              "N",x["original_scored_units"],"truth_pos",x["original_truth_event_positive"],
              "FNO_pred_pos",x["FNO_predicted_positive"],
              "Persistence_pred_pos",x["Persistence_predicted_positive"],
              "FNO_FP",x["FNO_FP"],"Persistence_FP",x["Persistence_FP"],
              "FNO_alert_fraction_percent",format(x["FNO_predicted_positive_fraction_percent"],".6f"),
              "Persistence_alert_fraction_percent",format(x["Persistence_predicted_positive_fraction_percent"],".6f"))
if __name__=="__main__":main()
