"""v6.41 reproduce actual v6.40 archived seed x epoch Historical event claims.

No forecasting, source TAS or SSP reads. Fail closed on missing/mismatched
source arms, original per-year truth and Persistence counts, or altered hashes.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path

GCMS=("CESM2","CNRM-CM6-1")
SEEDS=(11,23,37)
EPOCHS=(2,6)
YEAR_RANGE=tuple(range(2005,2015))
COUNTS=("TP","FP","FN","TN")
SOURCE_STATUS="v640_NEW_MULTISEED_2005_2014_HISTORICAL_FIVEDAY_RECALL_EXPLORATORY_NOT_BLIND"

def rates(count):
    tp,fp,fn,tn=(count[k] for k in COUNTS)
    if any(type(v) is not int or v<0 for v in (tp,fp,fn,tn)):
        raise ValueError("Non-integer/negative event confusion counts")
    return {"Recall":tp/(tp+fn) if tp+fn else None,
            "Precision":tp/(tp+fp) if tp+fp else None,
            "FPR":fp/(fp+tn) if fp+tn else None}

def source_audit(raw:bytes):
    d=json.loads(raw)
    if (d.get("status")!=SOURCE_STATUS or d.get("predeclared_arms")!=12
        or d.get("GCMs")!=list(GCMS) or d.get("years")!=list(YEAR_RANGE)
        or d.get("previously_inspected_validation_not_blind") is not True
        or d.get("posthoc_seed_selection_performed") is not False
        or d.get("not_original_v626_1970s_assessment") is not True
        or d.get("frozen_offset_K")!=0.
        or d.get("source_original_train_only_monthly_P95_unchanged") is not True
        or d.get("1970s_assessment_temperature_chunks_read")!=0
        or d.get("future_SSP_temperature_chunks_read")!=0
        or d.get("prospective_SSP_validation_established") is not False
        or len(d.get("arm_summaries",[]))!=12
        or len(d.get("annual_results",[]))!=120):
        raise ValueError("Wrong original v6.40 source status or frozen provenance")
    expected={(g,s,e) for g in GCMS for s in SEEDS for e in EPOCHS}
    summaries={(r["GCM"],r["seed"],r["epochs"]):r for r in d["arm_summaries"]}
    if len(summaries)!=12 or set(summaries)!=expected:
        raise ValueError("Incomplete original 12-arm summaries")
    years={}
    for row in d["annual_results"]:
        key=(row["GCM"],row["seed"],row["epochs"],row["year"])
        if key in years or key[:3] not in expected or key[3] not in YEAR_RANGE:
            raise ValueError("Duplicate or unexpected original annual source")
        years[key]=row
    if set(years)!={(g,s,e,y) for g,s,e in expected for y in YEAR_RANGE}:
        raise ValueError("Missing source annual row")
    results=[]
    for g in GCMS:
        original_baseline_by_year={}
        for s in SEEDS:
            for e in EPOCHS:
                summary=summaries[(g,s,e)]
                group=[years[(g,s,e,y)] for y in YEAR_RANGE]
                chk=summary["checkpoint_sha256"]
                if not isinstance(chk,str) or len(chk)!=64 or any(c not in "0123456789abcdef" for c in chk):
                    raise ValueError("Missing checkpoint SHA fingerprint")
                totals={}
                for model in ("FNO","Persistence"):
                    counts={k:sum(row[model][k] for row in group) for k in COUNTS}
                    r=rates(counts)
                    original=summary[model]
                    if any(counts[k]!=original[k] for k in COUNTS):
                        raise ValueError("Original pooled counts disagree with annual source")
                    for short,long in (("Recall","Recall"),("Precision","Precision"),("FPR","FPR")):
                        if (r[short] is None)!=(original[long] is None) or (r[short] is not None and abs(r[short]-original[long])>1e-12):
                            raise ValueError("Original pooled rates not reproducible")
                    totals[model]=(counts,r)
                for row in group:
                    if (row["checkpoint_sha256"]!=chk
                       or row["truth_event_days"]!=row["FNO"]["TP"]+row["FNO"]["FN"]
                       or row["truth_event_days"]!=row["Persistence"]["TP"]+row["Persistence"]["FN"]
                       or sum(row["FNO"][k] for k in COUNTS)!=row["denominator"]
                       or sum(row["Persistence"][k] for k in COUNTS)!=row["denominator"]):
                        raise ValueError("Original annual source truth/denominator mismatch")
                    prev=original_baseline_by_year.setdefault(row["year"],(
                         tuple(row["Persistence"][k] for k in COUNTS),
                         row["truth_event_days"],row["denominator"]))
                    current=(tuple(row["Persistence"][k] for k in COUNTS),row["truth_event_days"],row["denominator"])
                    if prev!=current:
                        raise ValueError("Persistence/truth changed across seed or epoch on same source-year")
                fr=totals["FNO"][1];pr=totals["Persistence"][1]
                if fr["Recall"] is None or pr["Recall"] is None:
                    raise ValueError("Undefined pooled Recall")
                diff=100*(fr["Recall"]-pr["Recall"])
                if abs(diff-summary["FNO_minus_Persistence_recall_pp"])>1e-10:
                    raise ValueError("Original pooled Recall delta altered")
                lower=sum(r["FNO"]["recall"]<r["Persistence"]["recall"] for r in group)
                higher=sum(r["FNO"]["recall"]>r["Persistence"]["recall"] for r in group)
                if lower!=summary["years_FNO_recall_lower"] or higher!=summary["years_FNO_recall_higher"]:
                    raise ValueError("Original year signs changed")
                results.append({"GCM":g,"seed":s,"epochs":e,
                   "FNO_recall_percent":100*fr["Recall"],"Persistence_recall_percent":100*pr["Recall"],
                   "FNO_minus_Persistence_recall_pp":diff,
                   "FNO_FPR_percent":100*fr["FPR"],"Persistence_FPR_percent":100*pr["FPR"],
                   "FNO_precision_percent":None if fr["Precision"] is None else 100*fr["Precision"],
                   "Persistence_precision_percent":None if pr["Precision"] is None else 100*pr["Precision"],
                   "years_FNO_recall_lower":lower,"years_FNO_recall_higher":higher,
                   "checkpoint_sha256":chk})
    contrasts=[]
    for g in GCMS:
        for seed in SEEDS:
            a=next(x for x in results if x["GCM"]==g and x["seed"]==seed and x["epochs"]==2)
            b=next(x for x in results if x["GCM"]==g and x["seed"]==seed and x["epochs"]==6)
            contrasts.append({"GCM":g,"seed":seed,
              "epoch6_minus_epoch2_FNO_Recall_pp":b["FNO_recall_percent"]-a["FNO_recall_percent"],
              "epoch6_minus_epoch2_FNO_FPR_pp":b["FNO_FPR_percent"]-a["FNO_FPR_percent"],
              "epoch6_minus_epoch2_gap_to_Persistence_pp":b["FNO_minus_Persistence_recall_pp"]-a["FNO_minus_Persistence_recall_pp"]})
    aggregated=[]
    for g in GCMS:
        for e in EPOCHS:
            q=[x for x in results if x["GCM"]==g and x["epochs"]==e]
            diffs=[x["FNO_minus_Persistence_recall_pp"] for x in q]
            aggregated.append({"GCM":g,"epochs":e,
              "min_recall_gap_pp":min(diffs),"max_recall_gap_pp":max(diffs),
              "mean_recall_gap_pp":sum(diffs)/3,
              "seeds_FNO_lower_than_Persistence":sum(x<0 for x in diffs),
              "seeds_FNO_higher_than_Persistence":sum(x>0 for x in diffs)})
    return {"status":"v641_REPLAYED_ORIGINAL_V640_MULTISEED_HISTORICAL_FIVEDAY_SOURCE_COUNTS",
       "original_v640_JSON_SHA256":hashlib.sha256(raw).hexdigest(),
       "historical_2005_2014_previously_exposed":True,
       "no_new_inference_or_training":True,"no_1970s_TAS_read":True,
       "future_SSP_TAS_chunks_read":0,"future_SSP_skill_established":False,
       "original_arm_rows":results,"within_seed_epoch_budget_contrasts":contrasts,
       "GCM_epoch_seed_ranges":aggregated}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v640",type=Path,required=True);p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    report=source_audit(a.v640.read_bytes())
    if a.output_dir.exists():raise FileExistsError("Do not overwrite archived reproducibility result")
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"v641_original_12arm_Historical_seed_budget_replay.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    for name,records in (("v641_replayed_12_arm_metrics.csv",report["original_arm_rows"]),
            ("v641_within_seed_epoch_budget_contrasts.csv",report["within_seed_epoch_budget_contrasts"]),
            ("v641_GCM_epoch_seed_ranges.csv",report["GCM_epoch_seed_ranges"])):
        with (a.output_dir/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]))
            w.writeheader();w.writerows(records)
    print("PASS original v6.40 source SHA",report["original_v640_JSON_SHA256"])
    for row in report["original_arm_rows"]:
        print(f"ARM {row['GCM']} seed={row['seed']} epochs={row['epochs']} Recall_FNO={row['FNO_recall_percent']:.4f}% Recall_Persistence={row['Persistence_recall_percent']:.4f}% delta_pp={row['FNO_minus_Persistence_recall_pp']:+.4f} FPR_FNO={row['FNO_FPR_percent']:.4f}% FPR_Persistence={row['Persistence_FPR_percent']:.4f}% years_FNO_lower={row['years_FNO_recall_lower']}/10")
    for row in report["GCM_epoch_seed_ranges"]:
        print(f"RANGE {row['GCM']} epochs={row['epochs']} recall_gap_min_pp={row['min_recall_gap_pp']:+.4f} max_pp={row['max_recall_gap_pp']:+.4f} higher_seeds={row['seeds_FNO_higher_than_Persistence']}/3")
if __name__=="__main__":main()
