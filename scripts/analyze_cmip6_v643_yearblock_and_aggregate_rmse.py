"""v6.43 original 2005–2014 Historical circular year-block sensitivity.

Replays v6.40 original JSON via v6.41. 1-year iid baseline and circular
contiguous 2/3-year blocks resample years jointly across six arms per GCM.
Descriptive annual 5-lead-aggregated RMSE vs event Recall diagnostics only.
NO lead-specific RMSE claims, TAS reads, retraining, or new SSP inference.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v641_multiseed_historical_fiveday import (
    source_audit,GCMS,SEEDS,EPOCHS,YEAR_RANGE,COUNTS
)
STATUS="v643_HISTORICAL_2005_2014_CONTIGUOUS_YEAR_BLOCK_SENSITIVITY_AND_AGGREGATE_RMSE"
REPS=10000
BASE_SEED=20261209
BLOCKS=(1,2,3)

def block_indices(n,block_length,reps,seed):
    """Circular moving blocks of consecutive year indices; truncate to n.

    For block_length=1 this is precisely the iid whole-calendar-year scheme.
    The same result is used across all arms in a GCM, preserving matched years.
    """
    if (n!=10 or block_length not in BLOCKS or not 100<=reps<=100000
        or type(seed) is not int):
        raise ValueError("Unapproved block bootstrap configuration")
    rng=np.random.default_rng(seed)
    starts=rng.integers(0,n,size=(reps,math.ceil(n/block_length)))
    offsets=np.arange(block_length,dtype=np.int64)
    return ((starts[...,None]+offsets)%n).reshape(reps,-1)[:,:n]

def pooled_gap(arr,indices):
    f=arr["FNO"][indices].sum(axis=1)
    p=arr["Persistence"][indices].sum(axis=1)
    den_f=f[:,0]+f[:,2];den_p=p[:,0]+p[:,2]
    if np.any(den_f==0) or np.any(den_p==0):
        raise ValueError("Undefined original resampled event Recall")
    return 100*(f[:,0]/den_f-p[:,0]/den_p)

def ranks_tied(v):
    """Deterministic average ranks for tied values (no SciPy dependency)."""
    a=np.asarray(v,dtype=np.float64)
    if a.ndim!=1 or not np.isfinite(a).all():raise ValueError("Nonfinite rank input")
    order=np.argsort(a,kind="stable")
    out=np.empty(len(a),dtype=float)
    i=0
    while i<len(a):
        j=i+1
        while j<len(a) and a[order[j]]==a[order[i]]:j+=1
        out[order[i:j]]=(i+j-1)/2+1
        i=j
    return out

def spearman(x,y):
    a=ranks_tied(x);b=ranks_tied(y)
    if len(a)<3 or np.std(a)==0 or np.std(b)==0:return None
    return float(np.corrcoef(a,b)[0,1])

def analyze(raw,reps=REPS,seed=BASE_SEED):
    source=source_audit(raw)
    doc=json.loads(raw)
    annual={(r["GCM"],r["seed"],r["epochs"],r["year"]):r for r in doc["annual_results"]}
    verified={(r["GCM"],r["seed"],r["epochs"]):r for r in source["original_arm_rows"]}
    rows=[];rmse=[];budget=[]
    for g_index,g in enumerate(GCMS):
        original={}
        for s in SEEDS:
            for e in EPOCHS:
                group=[annual[(g,s,e,y)] for y in YEAR_RANGE]
                original[(s,e)]={m:np.asarray([[r[m][k] for k in COUNTS] for r in group],dtype=np.int64)
                                 for m in ("FNO","Persistence")}
                if any(not math.isfinite(float(r["five_day_mean_RMSE_FNO_K"])) or
                        not math.isfinite(float(r["five_day_mean_RMSE_Persistence_K"])) or
                        float(r["five_day_mean_RMSE_FNO_K"])<0 or
                        float(r["five_day_mean_RMSE_Persistence_K"])<0 for r in group):
                    raise ValueError("Invalid archived five-lead aggregate RMSE")
                rmse_gap=[float(r["five_day_mean_RMSE_FNO_K"])-float(r["five_day_mean_RMSE_Persistence_K"]) for r in group]
                recall_gap=[100*(r["FNO"]["recall"]-r["Persistence"]["recall"]) for r in group]
                obs_spearman=spearman(rmse_gap,recall_gap)
                rmse.append({"GCM":g,"seed":s,"epochs":e,
                  "years":len(group),
                  "mean_yearly_five_lead_aggregate_FNO_minus_Persistence_RMSE_K":float(np.mean(rmse_gap)),
                  "years_FNO_lower_aggregate_RMSE":sum(x<0 for x in rmse_gap),
                  "years_FNO_lower_event_Recall":sum(x<0 for x in recall_gap),
                  "Spearman_annual_RMSEgap_vs_Recallgap":obs_spearman,
                  "lead_specific_results_available":False,
                  "interpretation":"descriptive annual aggregate association not mechanism or per-lead relation"})
        for length in BLOCKS:
            ids=block_indices(10,length,reps,seed+g_index+100*length)
            gaps={}
            for s in SEEDS:
                for e in EPOCHS:
                    arm=(s,e)
                    b=pooled_gap(original[arm],ids)
                    point=float(pooled_gap(original[arm],np.arange(10)[None,:])[0])
                    if abs(point-verified[(g,s,e)]["FNO_minus_Persistence_recall_pp"])>1e-10:
                        raise ValueError("Source point estimate diverges from v6.41")
                    lo,hi=np.quantile(b,[.025,.975])
                    gaps[arm]=b
                    rows.append({"GCM":g,"seed":s,"epochs":e,"circular_year_block_length":length,
                        "bootstrap_replicates":reps,"original_recall_delta_pp":point,
                        "block_bootstrap_CI_lower_pp":float(lo),
                        "block_bootstrap_CI_upper_pp":float(hi),
                        "upper_CI_below_zero":bool(hi<0),
                        "previously_inspected_2005_2014_not_blind":True})
            for s in SEEDS:
                delta=gaps[(s,6)]-gaps[(s,2)]
                low,high=np.quantile(delta,[.025,.975])
                budget.append({"GCM":g,"seed":s,"circular_year_block_length":length,
                    "epoch6_minus_epoch2_recall_gap_change_pp":float(np.mean([])) if False else
                       float(verified[(g,s,6)]["FNO_minus_Persistence_recall_pp"]-verified[(g,s,2)]["FNO_minus_Persistence_recall_pp"]),
                    "block_bootstrap_CI_lower_pp":float(low),"block_bootstrap_CI_upper_pp":float(high)})
    assert len(rows)==36 and len(rmse)==12 and len(budget)==18
    return {"status":STATUS,"original_v640_JSON_SHA256":hashlib.sha256(raw).hexdigest(),
      "source_v641_confusions_replayed":True,"bootstrap_reps":reps,"seed_first_GCM":seed,
      "block_lengths_years":list(BLOCKS),"year_blocks_joint_across_six_arms":True,
      "circular_blocks_wrap_last_to_first_year":True,
      "circularity_and_10_year_small_sample_limitation":True,
      "serial_dependence_not_proven_or_eliminated":True,
      "bootstrap_intervals_descriptive_not_confirmatory":True,
      "previously_inspected_Historical_not_blind":True,
      "RMSE_from_five_lead_aggregate_only":True,
      "lead_specific_RMSE_and_event_Recall_relationship_unmeasured":True,
      "retrospective_1970s_source_opened":False,"future_SSP_TAS_chunks_read":0,
      "new_FNO_inference":False,"new_training":False,
      "prospective_climate_skill_established":False,
      "arm_block_intervals":rows,"epoch_block_intervals":budget,
      "annual_aggregate_RMSE_event_recall_diagnostics":rmse}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v640",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    output=analyze(a.v640.read_bytes())
    if a.output_dir.exists():raise FileExistsError("Cannot overwrite original source audit")
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"v643_Historical_contiguous_year_block_and_RMSE_diagnostics.json").write_text(
        json.dumps(output,indent=2,allow_nan=False)+"\n")
    for filename,key in (("S6_year_block_1_2_3_Recall_CI.csv","arm_block_intervals"),
                         ("S7_epoch_change_circular_year_block_CI.csv","epoch_block_intervals"),
                         ("S8_annual_aggregate_RMSE_vs_event_Recall.csv","annual_aggregate_RMSE_event_recall_diagnostics")):
        group=output[key]
        with (a.output_dir/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(group[0]))
            w.writeheader();w.writerows(group)
    print(output["status"],output["original_v640_JSON_SHA256"])
    for row in output["arm_block_intervals"]:
        print("BLOCK",row["GCM"],row["seed"],row["epochs"],row["circular_year_block_length"],
          f'gap={row["original_recall_delta_pp"]:+.4f}',
          f'CI=[{row["block_bootstrap_CI_lower_pp"]:+.4f},{row["block_bootstrap_CI_upper_pp"]:+.4f}]')
    for r in output["annual_aggregate_RMSE_event_recall_diagnostics"]:
        print("RMSE",r["GCM"],r["seed"],r["epochs"],
          f'avg_gap_K={r["mean_yearly_five_lead_aggregate_FNO_minus_Persistence_RMSE_K"]:+.4f}',
          "lower_RMSE_years",r["years_FNO_lower_aggregate_RMSE"],
          "annual_rank_rho",r["Spearman_annual_RMSEgap_vs_Recallgap"])
if __name__=="__main__":main()
