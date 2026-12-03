"""Quantify temperature-RMSE vs persistent heat-event Recall discordance.

Source only: three independent original-frozen 84-row GCM CI artifacts
(AWI #47169702386, BCC/CAMS #47179835521), with exact source identity
and 1-day replay gates through v572.load. No re-training, no p-values.
"""
from __future__ import annotations
import argparse,csv,json,math
from collections import defaultdict
from pathlib import Path
import numpy as np
from scripts.synthesize_cmip6_v572_three_gcm_multilead_fno import load, SOURCE_RUNS

STATUS="v573_3GCM_RMSE_RECALL_DISCORDANCE_DESCRIPTIVE_NOT_CAUSAL"
CONDITIONS={(2040,"ssp245"),(2040,"ssp585"),(2050,"ssp245"),(2050,"ssp585")}
LEADS=(1,3,5)
SOURCE_FIELDS=("TP_area","FP_area","FN_area","TN_area")

def normalize(row):
    vals={k:float(row[k]) for k in SOURCE_FIELDS}
    if not all(math.isfinite(v) and v>=0 for v in vals.values()):
        raise ValueError("Invalid source-native weighted confusion areas")
    total=sum(vals.values())
    if total<=0:raise ValueError("Zero area target support")
    positive_ref=vals["TP_area"]+vals["FN_area"]
    positive_pred=vals["TP_area"]+vals["FP_area"]
    if positive_ref<=0:raise ValueError("No true extreme event days")
    # Source metrics are area weighted; internal numeric checks are descriptive
    recall=vals["TP_area"]/positive_ref
    fpr=vals["FP_area"]/(vals["FP_area"]+vals["TN_area"])
    if abs(recall-float(row["recall"]))>1e-10 or abs(fpr-float(row["fpr"]))>1e-10:
        raise ValueError("Source Recall/FPR inconsistent with archived TP/FP/FN/TN")
    return {
       "reference_event_area_rate":positive_ref/total,
       "predicted_event_area_rate":positive_pred/total,
       "predicted_to_reference_event_area_ratio":positive_pred/positive_ref,
       "missed_reference_event_area_rate":vals["FN_area"]/total,
       "false_alarm_area_rate":vals["FP_area"]/total,
       "event_precision":vals["TP_area"]/positive_pred if positive_pred else 0.,
       "event_CSI":vals["TP_area"]/(vals["TP_area"]+vals["FP_area"]+vals["FN_area"])
                      if positive_ref+vals["FP_area"] else 0.,
    }

def analyze(paths,output):
    if set(paths)!=set(SOURCE_RUNS):
        raise ValueError("All three original independent GCM CI sources required")
    allrows=[];provenance={}
    for g in SOURCE_RUNS:
        rows,fp=load(g,paths[g])
        provenance[g]=fp
        for row in rows:
            row=dict(row)
            row.update(normalize(row))
            allrows.append(row)
    if len(allrows)!=252:raise ValueError("Original combined source 252 row gate failed")
    bygroup=defaultdict(list)
    for row in allrows:
        key=(row["gcm"],int(row["year"]),row["scenario"],int(row["lead_days"]),row["model"])
        bygroup[key].append(row)
    cases=[]
    for g in SOURCE_RUNS:
      for yr,ssp in sorted(CONDITIONS):
       for h in LEADS:
        def group(model):
            v=bygroup[(g,yr,ssp,h,model)]
            if len(v)!=(1 if model=="Persistence" else 3):
                raise ValueError("Source seed count mismatch")
            return {key:float(np.mean([float(z[key]) for z in v])) for key in (
                "recall","fpr","rmse_K","mae_K","bias_K",
                "reference_event_area_rate","predicted_event_area_rate",
                "predicted_to_reference_event_area_ratio","missed_reference_event_area_rate",
                "false_alarm_area_rate","event_precision","event_CSI")}
        base=group("Persistence");fno=group("FNO 4x")
        if abs(base["reference_event_area_rate"]-fno["reference_event_area_rate"])>1e-10:
            raise ValueError("True event rate differs between matched model arms")
        delta_rmse=fno["rmse_K"]-base["rmse_K"]
        delta_recall_pp=100*(fno["recall"]-base["recall"])
        cases.append({
          "gcm":g,"year":yr,"scenario":ssp,"lead_days":h,
          "FNO4x_lower_RMSE":delta_rmse<0,
          "FNO4x_lower_Recall":delta_recall_pp<0,
          "discordant_better_RMSE_worse_Recall":delta_rmse<0 and delta_recall_pp<0,
          "delta_RMSE_K":delta_rmse,"delta_Recall_pp":delta_recall_pp,
          "delta_FPR_pp":100*(fno["fpr"]-base["fpr"]),
          "delta_precision_pp":100*(fno["event_precision"]-base["event_precision"]),
          "delta_CSI_pp":100*(fno["event_CSI"]-base["event_CSI"]),
          "delta_predicted_event_rate_pp":
                100*(fno["predicted_event_area_rate"]-base["predicted_event_area_rate"]),
          "reference_event_area_rate":base["reference_event_area_rate"],
          "persistence_predicted_event_rate":base["predicted_event_area_rate"],
          "FNO4x_predicted_event_rate":fno["predicted_event_area_rate"],
          "persistence_event_area_ratio":base["predicted_to_reference_event_area_ratio"],
          "FNO4x_event_area_ratio":fno["predicted_to_reference_event_area_ratio"],
          "persistence_missed_event_area_rate":base["missed_reference_event_area_rate"],
          "FNO4x_missed_event_area_rate":fno["missed_reference_event_area_rate"],
        })
    if len(cases)!=36:raise ValueError("Expected 3GCM × 4cases ×3leads")
    summary=[]
    for g in SOURCE_RUNS:
        for h in LEADS:
            group=[a for a in cases if a["gcm"]==g and a["lead_days"]==h]
            if len(group)!=4:raise ValueError("Correlated scenario size changed")
            fields=("delta_RMSE_K","delta_Recall_pp","delta_FPR_pp",
                    "delta_precision_pp","delta_CSI_pp","delta_predicted_event_rate_pp",
                    "reference_event_area_rate","persistence_event_area_ratio",
                    "FNO4x_event_area_ratio")
            summary.append({
              "gcm":g,"lead_days":h,"correlated_conditions":4,
              "discordant_conditions":sum(v["discordant_better_RMSE_worse_Recall"] for v in group),
              "FNO4x_lower_RMSE_conditions":sum(v["FNO4x_lower_RMSE"] for v in group),
              "FNO4x_lower_Recall_conditions":sum(v["FNO4x_lower_Recall"] for v in group),
              **{"mean_"+key:float(np.mean([v[key] for v in group])) for key in fields},
            })
    overall=sum(r["discordant_better_RMSE_worse_Recall"] for r in cases)
    if overall!=32:
        raise ValueError("Unexpected case-level RMSE/Recall discordance pattern")
    if {r["gcm"]:sum(v["discordant_better_RMSE_worse_Recall"] for v in cases if v["gcm"]==r["gcm"]) for r in summary}!={"AWI":8,"BCC":12,"CAMS":12}:
        raise ValueError("GCM source heterogeneity changed")
    out=Path(output)
    if out.exists():raise FileExistsError("Do not overwrite original analysis evidence")
    out.mkdir(parents=True)
    for fname,data in [
        ("v573_36_case_discordance_and_event_area_diagnostics.csv",cases),
        ("v573_9_gcm_lead_event_fidelity_summary.csv",summary)]:
        with (out/fname).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]))
            w.writeheader();w.writerows(data)
    manifest={
      "status":STATUS,"original_source_artifacts":provenance,
      "independent_GCM_count":3,"frozen_original_source_records":252,
      "GCM_correlated_year_SSP_lead_contrasts":36,
      "discordant_lower_RMSE_lower_Recall_contrasts":overall,
      "discordant_by_GCM":{"AWI":8,"BCC":12,"CAMS":12},
      "independent_GCM_replicates_not_36":True,
      "full_native_daily_error_decomposition_performed":False,
      "threshold_proximity_attribution_performed":False,
      "causal_attribution_claimed":False,
      "original_source_84row_equivalence_pass":False,
      "original_source_strict_matches":81,
      "no_training_no_teacher_forcing":True,
      "interpretation":"Pairwise model-metric disagreement and source-event-area diagnostics, not a causal explanation of error mechanisms.",
    }
    (out/"v573_discordance_source_provenance.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for g in SOURCE_RUNS:p.add_argument("--"+g.lower()+"-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(analyze({g:getattr(a,g.lower()+"_dir") for g in SOURCE_RUNS},a.output_dir),indent=2))
