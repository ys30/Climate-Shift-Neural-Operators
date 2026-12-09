"""v6.42 whole-calendar-year paired bootstrap for source-authenticated v6.40 arms.

Bootstrap year blocks jointly across seed/epoch arms within each GCM. Seed
and training-budget contrasts remain descriptive fixed-design comparisons.
No reruns, climate TAS reads, 1970s assessment, or future SSP outcomes.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v641_multiseed_historical_fiveday import (
    source_audit, GCMS, SEEDS, EPOCHS, YEAR_RANGE, COUNTS
)
REPS=10000
SEED=20261209
STATUS="v642_AUTHENTIC_2005_2014_HISTORICAL_YEARPAIRED_SEED_BUDGET_UNCERTAINTY_NOT_BLIND"

def _ratio(t,n):
    t=np.asarray(t,dtype=np.float64)
    n=np.asarray(n,dtype=np.float64)
    return np.divide(t,n,out=np.full(t.shape,np.nan,dtype=np.float64),where=n!=0)

def bootstrap(raw:bytes,reps=REPS,seed=SEED):
    if reps<100 or reps>100000 or type(seed) is not int:
        raise ValueError("Invalid reproducibility bootstrap policy")
    prior=source_audit(raw)
    original=json.loads(raw)
    lookup={(x["GCM"],x["seed"],x["epochs"],x["year"]):x
            for x in original["annual_results"]}
    all_arms=[]; contrasts=[]; ranges=[]
    for g_index,g in enumerate(GCMS):
        # Critically: one resampled calendar-year index array for ALL seeds and
        # epoch budgets within the source GCM, preserving between-arm pairing.
        idx=np.random.default_rng(seed+g_index).integers(0,len(YEAR_RANGE),size=(reps,len(YEAR_RANGE)))
        source={}
        for arm in ((s,e) for s in SEEDS for e in EPOCHS):
            s,e=arm
            source[arm]={model:np.array([[lookup[(g,s,e,y)][model][k] for k in COUNTS]
                                       for y in YEAR_RANGE],dtype=np.int64)
                         for model in ("FNO","Persistence")}
        def recall_delta(arr,indices):
            f=arr["FNO"][indices].sum(axis=1)
            p=arr["Persistence"][indices].sum(axis=1)
            r=_ratio(f[:,0],f[:,0]+f[:,2])-_ratio(p[:,0],p[:,0]+p[:,2])
            if not np.isfinite(r).all():raise ValueError("Undefined resampled recall")
            return r*100
        boots={};points={}
        for s in SEEDS:
            for e in EPOCHS:
                arm=(s,e)
                points[arm]=float(recall_delta(source[arm],np.arange(10)[None,:])[0])
                boots[arm]=recall_delta(source[arm],idx)
                ci=np.quantile(boots[arm],[.025,.975])
                all_arms.append({"GCM":g,"seed":s,"epochs":e,
                   "FNO_minus_Persistence_Recall_pp":points[arm],
                   "year_paired_bootstrap_CI_low_pp":float(ci[0]),
                   "year_paired_bootstrap_CI_high_pp":float(ci[1]),
                   "bootstrap_fraction_delta_below_0":float(np.mean(boots[arm]<0)),
                   "source_original_v641_gap_verified":True})
        for s in SEEDS:
            change=boots[(s,6)]-boots[(s,2)]
            c0=points[(s,6)]-points[(s,2)]
            ci=np.quantile(change,[.025,.975])
            contrasts.append({"GCM":g,"seed":s,
                 "six_minus_two_epoch_Recall_gap_change_pp":c0,
                 "year_paired_CI_low_pp":float(ci[0]),
                 "year_paired_CI_high_pp":float(ci[1]),
                 "bootstrap_fraction_change_positive":float(np.mean(change>0)),
                 "years_paired_same_resample_across_arms":True})
        for e in EPOCHS:
            a=np.stack([boots[(s,e)] for s in SEEDS],axis=0)
            bs_span=a.max(axis=0)-a.min(axis=0)
            point_span=max(points[(s,e)] for s in SEEDS)-min(points[(s,e)] for s in SEEDS)
            ci=np.quantile(bs_span,[.025,.975])
            ranges.append({"GCM":g,"epochs":e,
                "observed_three_seed_Recall_gap_range_pp":point_span,
                "resampled_three_fixed_seed_range_CI_low_pp":float(ci[0]),
                "resampled_three_fixed_seed_range_CI_high_pp":float(ci[1]),
                "seed_count":len(SEEDS),
                "not_random_seed_population_interval":True})
    if len(all_arms)!=12 or len(contrasts)!=6 or len(ranges)!=4:
        raise ValueError("Incomplete source cohort")
    previous={(x["GCM"],x["seed"],x["epochs"]):x
              for x in prior["original_arm_rows"]}
    for r in all_arms:
        p=previous[(r["GCM"],r["seed"],r["epochs"])]["FNO_minus_Persistence_recall_pp"]
        if abs(p-r["FNO_minus_Persistence_Recall_pp"])>1e-10:
            raise ValueError("Bootstrap point estimate not identical to source v641")
    return {"status":STATUS,
      "original_v640_JSON_SHA256":hashlib.sha256(raw).hexdigest(),
      "source_original_v641_all_counts_replayed":True,
      "bootstrap_replicates":reps,"random_seed_first_GCM":seed,
      "year_block_unit":"10 entire calendar summers matched within each GCM across models/arms",
      "year_dependence_assumed_exchangeable_not_serial_corrected":True,
      "models_seeds_fixed_nonrandom_design":True,
      "bootstrap_intervals_descriptive_not_cross_GCM_population_inference":True,
      "previously_inspected_Historical_not_blind":True,
      "1970s_original_assessment_read":False,
      "future_SSP_TAS_chunks_read":0,"new_training_or_inference":False,
      "new_prospective_climate_skill_established":False,
      "per_arm":all_arms,"within_seed_epoch_contrasts":contrasts,
      "fixed_three_seed_ranges":ranges}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--v640",type=Path,required=True)
    ap.add_argument("--output-dir",type=Path,required=True)
    a=ap.parse_args()
    out=bootstrap(a.v640.read_bytes())
    if a.output_dir.exists():raise FileExistsError("Refuse source result overwrite")
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"v642_real_Historical_yearpaired_12arm_uncertainty.json").write_text(
        json.dumps(out,indent=2,allow_nan=False)+"\n")
    for file,key in (("S3_12arm_Recall_yearpaired_CI.csv","per_arm"),
                     ("S4_six_vs_two_epoch_yearpaired_CI.csv","within_seed_epoch_contrasts"),
                     ("S5_three_fixed_seed_range_yearpaired_CI.csv","fixed_three_seed_ranges")):
        rows=out[key]
        with (a.output_dir/file).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader();w.writerows(rows)
    print(out["status"],out["original_v640_JSON_SHA256"])
    for x in out["per_arm"]:
        print("ARM",x["GCM"],x["seed"],x["epochs"],
              f'delta={x["FNO_minus_Persistence_Recall_pp"]:+.4f}',
              f'CI=[{x["year_paired_bootstrap_CI_low_pp"]:+.4f},{x["year_paired_bootstrap_CI_high_pp"]:+.4f}]')
    for x in out["within_seed_epoch_contrasts"]:
        print("EPOCH",x["GCM"],x["seed"],f'6minus2={x["six_minus_two_epoch_Recall_gap_change_pp"]:+.4f}',
              f'CI=[{x["year_paired_CI_low_pp"]:+.4f},{x["year_paired_CI_high_pp"]:+.4f}]')
if __name__=="__main__":main()
