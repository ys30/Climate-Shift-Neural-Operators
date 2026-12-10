"""v6.61 original-source decision-cost crossover audit, analysis only.

This describes hypothetical costs on overlapping launch/lead/cell scoring units.
It is not a deployed warning utility model, exact-FPR matching or SSP skill.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
EXPECTED={"CESM2":(3758400,36994,9847,14111,92310,107857),
"CNRM-CM6-1":(2227200,25091,7307,10746,34598,54458)}
def audit(raw:bytes):
    d=json.loads(raw)
    if d.get("status")!="v650_AUTHENTIC_ORIGINAL_1970s_PREDICTED_POSITIVES_SOURCE_COUNTS_NOT_BLIND" or d.get("future_SSP_TAS_chunks_read")!=0 or d.get("source_original_statistical_bootstrap_replayed") is not True:
        raise ValueError("Invalid source-verified original retrospective 1970s audit")
    rows=[]
    for x in d["original_per_GCM_counts"]:
        g=x["GCM"]
        if g not in EXPECTED or (x["original_scored_units"],x["original_truth_event_positive"],x["FNO_TP"],x["Persistence_TP"],x["FNO_FP"],x["Persistence_FP"])!=EXPECTED[g]:
            raise ValueError("Original source counts changed")
        for m in ("FNO","Persistence"):
            if x[m+"_TP"]+x[m+"_FN"]!=x["original_truth_event_positive"] or x[m+"_TP"]+x[m+"_FP"]!=x[m+"_predicted_positive"]:
                raise ValueError("Source confusion invariant fails")
        extra_fno_misses=x["FNO_FN"]-x["Persistence_FN"]
        extra_persistence_false_alarms=x["Persistence_FP"]-x["FNO_FP"]
        if extra_fno_misses<=0 or extra_persistence_false_alarms<=0:
            raise ValueError("Observed tradeoff direction changed")
        cutoff=extra_persistence_false_alarms/extra_fno_misses
        rows.append({"GCM":g,"source_scoring_unit":"overlapping launch-day-cell and lead, not independent events",
          "FNO_extra_FN":extra_fno_misses,"Persistence_extra_FP":extra_persistence_false_alarms,
          "FN_to_FP_cost_ratio_equal_total_loss":cutoff,
          "if_C_FN_over_C_FP_below_cutoff":"FNO has smaller raw confusion-weighted loss",
          "if_C_FN_over_C_FP_above_cutoff":"Persistence has smaller raw confusion-weighted loss",
          "loss_definition":"L=C_FN*FN + C_FP*FP, other costs ignored",
          "cost_ratio_is_hypothetical_not_calibrated":True,
          "strictly_matched_FPR_or_utility_established":False})
    if {x["GCM"] for x in rows}!=set(EXPECTED):raise ValueError("Need two exact original GCMs")
    return {"status":"V661_ORIGINAL_1970S_COST_RATIO_SOURCE_AUDIT_NOT_POLICY_OPTIMIZATION",
      "original_v650_sha256":hashlib.sha256(raw).hexdigest(),
      "source_model_decision":"frozen 1960s FPR-ceiling offset = 0 K",
      "no_1970s_offset_selection_or_recalibration":True,
      "no_new_temperature_or_SSP_reads":True,"no_new_training_or_inference":True,
      "caveat":"Illustrative per-score FN/FP cost tradeoff; overlapping cells/windows, no independent event cost; not exact-FPR matched.",
      "rows":rows}
def main():
    p=argparse.ArgumentParser();p.add_argument("--source-v650",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
    d=audit(a.source_v650.read_bytes())
    if a.output_dir.exists():raise FileExistsError("Do not overwrite original audit")
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"v661_original_1970s_hypothetical_loss_ratio.json").write_text(json.dumps(d,indent=2)+"\n")
    with (a.output_dir/"v661_hypothetical_FP_FN_cost_crossover.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(d["rows"][0]));w.writeheader();w.writerows(d["rows"])
    for x in d["rows"]:print("ORIGINAL",x["GCM"],"additional_FNO_FN",x["FNO_extra_FN"],"additional_Persistence_FP",x["Persistence_extra_FP"],"FN_FP_cost_ratio",format(x["FN_to_FP_cost_ratio_equal_total_loss"],".8f"))
    print("PASS: original-source diagnostic, not utility or exact-FPR proof")
if __name__=="__main__":main()
