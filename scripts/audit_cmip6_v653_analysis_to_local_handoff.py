"""v6.53 research-only transfer manifest for OFF-GITHUB manuscript editing.

No manuscript is generated, edited, committed, published or submitted.
The authenticated numerical analysis stays in GitHub CI and yields a small
machine-readable source-of-truth handoff for downstream LOCAL editorial files.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

STATUS="v653_ANALYSIS_ONLY_SOURCE_HANDOFF_LOCAL_MANUSCRIPT_POLICY"

def audit(raw650,raw651):
    a=json.loads(raw650);b=json.loads(raw651)
    if (a.get("status")!="v650_AUTHENTIC_ORIGINAL_1970s_PREDICTED_POSITIVES_SOURCE_COUNTS_NOT_BLIND"
        or a.get("source_original_statistical_bootstrap_replayed") is not True
        or a.get("future_SSP_TAS_chunks_read")!=0
        or b.get("status")!="v651_SOURCE_AUTHENTICATED_1960S_ONLY_FPR_POLICY_FAIRNESS_AUDIT"
        or b.get("original_v625_decision_exact_source_recomputed") is not True
        or b.get("no_1970s_forecast_scores_read") is not True
        or len(a.get("original_per_GCM_counts",[]))!=2
        or len(b.get("decisions",[]))!=2):
        raise ValueError("Source-provenance or cohort/decision audit failed")
    f={x["GCM"]:x for x in a["original_per_GCM_counts"]}
    p={x["GCM"]:x for x in b["decisions"]}
    if set(f)!=set(p) or set(f)!={"CESM2","CNRM-CM6-1"}:
        raise ValueError("The two source GCMs do not match")
    rows=[]
    for g in ("CESM2","CNRM-CM6-1"):
        x=f[g];y=p[g]
        assert y["selected_offset_K"]==0
        assert y["exact_equal_FPR_grid_candidate_exists"] is False
        assert x["FNO_predicted_positive"]==x["FNO_TP"]+x["FNO_FP"]
        assert x["Persistence_predicted_positive"]==x["Persistence_TP"]+x["Persistence_FP"]
        rows.append({"GCM":g,"original_Historical_assessment":"1970–1979",
            "training_years":"1980–2004","calibration_years":"1960–1969",
            "scored_overlapping_units":x["original_scored_units"],
            "truth_positive_units":x["original_truth_event_positive"],
            "truth_prevalence_percent":x["truth_event_prevalence_percent"],
            "FNO_TP":x["FNO_TP"],"Persistence_TP":x["Persistence_TP"],
            "FNO_FP":x["FNO_FP"],"Persistence_FP":x["Persistence_FP"],
            "FNO_predicted_positive":x["FNO_predicted_positive"],
            "Persistence_predicted_positive":x["Persistence_predicted_positive"],
            "FNO_Recall_percent":x["FNO_Recall_percent"],
            "Persistence_Recall_percent":x["Persistence_Recall_percent"],
            "selected_FNO_offset_K":0,
            "calibration_equal_FPR_matched":False,
            "calibration_FPR_ceiling_constraint":True})
    return {"status":STATUS,
        "output_type":"research data/analysis provenance ONLY, not manuscript text",
        "manuscript_storage_policy":"LOCAL_ONLY_NO_NEW_GITHUB_MANUSCRIPT_COMMITS",
        "github_scope":"analysis scripts, source results, CI, model/data provenance",
        "local_scope":"main manuscript, supplement, reviewer letters and journal editing",
        "v650_original_sha256":hashlib.sha256(raw650).hexdigest(),
        "v651_original_sha256":hashlib.sha256(raw651).hexdigest(),
        "no_original_TAS_read":True,"new_training_or_inference":False,
        "no_future_SSP_claim":True,"doi_issued":False,
        "source_rows":rows}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--v650",type=Path,required=True)
    parser.add_argument("--v651",type=Path,required=True)
    parser.add_argument("--out",type=Path,required=True)
    z=parser.parse_args()
    result=audit(z.v650.read_bytes(),z.v651.read_bytes())
    if z.out.exists():raise FileExistsError("Cannot overwrite evidence source")
    z.out.parent.mkdir(parents=True,exist_ok=True)
    z.out.write_text(json.dumps(result,indent=2)+"\n")
    print("PASS analysis-only original 1970s numeric handoff, no manuscript GitHub updates")
if __name__=="__main__":main()
