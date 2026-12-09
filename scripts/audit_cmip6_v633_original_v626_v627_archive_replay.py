"""v6.33 byte-authenticated replay of original v6.26 -> v6.27 confusion statistics.

No temperature arrays/checkpoints opened; only originally published source JSON
from immutable successful Actions runs. This is retrospective, never SSP validation.
"""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path
from scripts.analyze_cmip6_v627_frozen_1970s_assessment_yearpaired_uncertainty import (
    analyze, verify, rates, GCMS, YEARS, COUNTS, BOOTSTRAPS, SEED
)

def audit(raw626: bytes, raw627: bytes, *, reps=BOOTSTRAPS):
    source=json.loads(raw626)
    published=json.loads(raw627)
    original_sha=hashlib.sha256(raw626).hexdigest()
    if published.get("original_v626_JSON_SHA256")!=original_sha:
        raise ValueError("v627 source SHA mismatch: original v626 bytes changed")
    if published.get("paired_calendar_year_bootstrap_reps")!=reps or published.get("bootstrap_seed_first_GCM")!=SEED:
        raise ValueError("Published bootstrap policy changed")
    if published.get("future_SSP_TAS_chunks_read")!=0 or published.get("offset_reselected") is not False:
        raise ValueError("Published SSP/no-retuning invariant violated")
    cohort=verify(source)
    computed=analyze(source,reps=reps,seed=SEED)
    # Analyze() intentionally omits ONLY the input byte hash appended by run().
    expected={**computed,"original_v626_JSON_SHA256":original_sha}
    if published!=expected:
        raise ValueError("Published v627 JSON does not exactly reproduce from original v626")
    rows=[]
    for g in GCMS:
        annual=cohort[g]
        for year in YEARS:
            score=annual[year]["selected_frozen_FNO_vs_Persistence_event_scores"]
            row={"GCM":g,"year":year,"total_launch_day_cells":87*5*(
                24*36 if g=="CESM2" else 16*32),
                "truth_qualified_event_days":score["observed_qualified_event_days"]}
            for model in ("FNO","Persistence"):
                q=score[model]
                if any(type(q[c]) is not int for c in COUNTS):
                    raise ValueError("Non-integer confusion count")
                for c in COUNTS:row[f"{model}_{c}"]=q[c]
                if q["TP"]+q["FN"]!=row["truth_qualified_event_days"]:
                    raise ValueError("Observed event denominator changed")
                if sum(q[c] for c in COUNTS)!=row["total_launch_day_cells"]:
                    raise ValueError("Wrong source grid/day denominator")
                rr=rates(q)
                row[f"{model}_Recall"]=rr["recall"]
                row[f"{model}_Precision"]=rr["precision"]
                row[f"{model}_FPR"]=rr["FPR"]
            rows.append(row)
    return {
      "status":"v633_AUTHENTIC_ORIGINAL_V626_V627_STATISTICAL_JSON_REPLAY_VERIFIED",
      "original_v626_SHA256":original_sha,
      "original_v627_SHA256":hashlib.sha256(raw627).hexdigest(),
      "GCM_year_rows":len(rows),
      "bootstrap_replicates_per_GCM":reps,
      "original_years":list(YEARS),
      "original_source_temperature_reopened":False,
      "future_SSP_TAS_chunks_read":0,
      "new_checkpoint_inference":False,
      "new_SSP_generalization_established":False,
      "source_original_forecast_arrays_replayed":False,
      "published_v627_exact_deterministic_recomputation":True,
      "per_year_counts_and_rates":rows,
      "original_GCM_summary":published["GCM_results"]
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--v626",type=Path,required=True)
    ap.add_argument("--v627",type=Path,required=True)
    ap.add_argument("--output",type=Path,required=True)
    args=ap.parse_args()
    result=audit(args.v626.read_bytes(),args.v627.read_bytes())
    args.output.parent.mkdir(parents=True,exist_ok=True)
    if args.output.exists():raise FileExistsError("Do not overwrite source audit")
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(result["status"],result["GCM_year_rows"],"original source years")
if __name__=="__main__": main()
