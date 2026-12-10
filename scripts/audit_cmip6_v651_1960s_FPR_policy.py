"""v6.51 audit 1960s source-only FPR constraint, with no 1970s tuning.

Reads original v6.24 and original selected v6.25, replays five candidate
counts and offset-policy selection, and computes calibration frontier.
No temperatures or future/retrospective 1970s forecast arrays are opened.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
from scripts.select_cmip6_v625_1960s_only_frozen_FPR_budget_offset import (
    audit as recompute,GCMS,OFFSETS,STATUS as STATUS625
)
STATUS="v651_SOURCE_AUTHENTICATED_1960S_ONLY_FPR_POLICY_FAIRNESS_AUDIT"
def verify(raw624:bytes,raw625:bytes):
    source=json.loads(raw624); published=json.loads(raw625)
    recreated=recompute(source)
    expected={**recreated,"original_v624_JSON_SHA256":hashlib.sha256(raw624).hexdigest()}
    if published!=expected or published.get("status")!=STATUS625:
        raise ValueError("v6.25 source decision does not exactly reproduce from original 1960s")
    if published.get("assessment_1970s_TAS_chunks_read")!=0 or published.get("future_SSP_TAS_chunks_read")!=0:
        raise ValueError("1970s/SSP forecast leakage")
    points=[];decisions=[]
    for block in published["GCM_results"]:
        g=block["GCM"]
        feasible=[q for q in block["candidate_operating_points"] if q["within_baseline_FPR_budget"]]
        if block["selected_offset_K"]!=0 or not block["LOYO_all_10_same_as_full_selection"]:
            raise ValueError("Original fixed decision or leave-one-year-out stability changed")
        if (len(feasible)<1 or block["selected_operating_point"]["offset_K"]!=0):
            raise ValueError("No authentic zero-K feasible policy")
        for row in block["candidate_operating_points"]:
            if row["offset_K"] not in OFFSETS:raise ValueError("Unexpected 1960s policy candidate")
            points.append({"GCM":g,"offset_K":row["offset_K"],
              "calibration_FNO_Recall_percent":100*row["FNO_Recall"],
              "calibration_FNO_FPR_percent":100*row["FNO_FPR"],
              "calibration_Persistence_Recall_percent":100*row["Persistence_Recall"],
              "calibration_Persistence_FPR_budget_percent":100*row["Persistence_FPR_budget"],
              "within_Persistence_FPR_budget":row["within_baseline_FPR_budget"],
              "selected_before_1970s":row["offset_K"]==0})
        equal=[x for x in block["candidate_operating_points"]
               if abs(x["FNO_FPR"]-block["original_Persistence_baseline"]["FPR"])<1e-12]
        decisions.append({"GCM":g,"calibration_only_years":"1960–1969",
          "selected_offset_K":0,"source_fpr_constraint":"FNO FPR <= Persistence FPR",
          "number_eligible_grid_offsets":len(feasible),
          "exact_equal_FPR_grid_candidate_exists":bool(equal),
          "calibration_selected_FNO_FPR_percent":100*block["selected_operating_point"]["FNO_FPR"],
          "calibration_baseline_Persistence_FPR_percent":100*block["original_Persistence_baseline"]["FPR"],
          "calibration_selected_FNO_Recall_percent":100*block["selected_operating_point"]["FNO_Recall"],
          "calibration_baseline_Persistence_Recall_percent":100*block["original_Persistence_baseline"]["recall"],
          "all_10_leave_one_year_out_same_0K":True,
          "only_discrete_offsets_tested":list(OFFSETS),
          "unobserved_continuous_equal_FPR_operating_point_NOT_IDENTIFIED":True})
    if len(points)!=10 or len(decisions)!=2 or {r["GCM"] for r in decisions}!=set(GCMS):
        raise ValueError("Wrong original two-GCM five-offset source")
    return {"status":STATUS,"original_v624_sha256":hashlib.sha256(raw624).hexdigest(),
      "original_v625_sha256":hashlib.sha256(raw625).hexdigest(),
      "original_v625_decision_exact_source_recomputed":True,
      "no_1970s_assessment_tas_read":True,"no_1970s_forecast_scores_read":True,
      "future_SSP_TAS_chunks_read":0,
      "FPR_budget_calibration_not_matched_1970s_operating_curve":True,
      "fairness_claim_limited_to_one_sided_FPR_ceiling":True,
      "no_new_1970s_offset_tuning":True,"candidate_points":points,"decisions":decisions}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v624",type=Path,required=True);p.add_argument("--v625",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True);a=p.parse_args()
    d=verify(a.v624.read_bytes(),a.v625.read_bytes())
    if a.output_dir.exists():raise FileExistsError("Immutable audit output already exists")
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"v651_1960s_source_calibration_FPR_policy_audit.json").write_text(json.dumps(d,indent=2)+"\n")
    with (a.output_dir/"S19_1960s_five_offset_FPR_frontier.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(d["candidate_points"][0]));w.writeheader();w.writerows(d["candidate_points"])
    print(d["status"])
    for x in d["decisions"]:
        print("POLICY",x["GCM"],"feasible",x["number_eligible_grid_offsets"],
              "selected_FNO_FPR",x["calibration_selected_FNO_FPR_percent"],
              "budget",x["calibration_baseline_Persistence_FPR_percent"],
              "exact_equal_candidate",x["exact_equal_FPR_grid_candidate_exists"])
if __name__=="__main__":main()
