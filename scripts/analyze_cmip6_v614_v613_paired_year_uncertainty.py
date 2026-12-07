"""E1 v6.14: frozen v6.13 Historical validation paired-year uncertainty.

Only original saved v6.13 JSON metrics/checkpoint SHA, no TAS source reads.
Pair the 10 annual RMSEs by GCM/year, bootstrap independent calendar-year
clusters within each GCM (NOT pixels/days as independent observations).
Two-sided exact sign-test descriptive p-values, deterministic seed 20261207.
This is NOT untouched validation (2005 had been examined) or SSP evidence.
"""
from __future__ import annotations
import argparse,hashlib,json,csv
from pathlib import Path
import numpy as np

STATUS="v614_SOURCE_LOCKED_V613_HISTORICAL_PAIRED_YEAR_BOOTSTRAP_NOT_BLIND"
PARENT_STATUS="v613_TWO_GCM_FULL_1980_2004_JJA_TRAIN_2005_2014_HISTORICAL_VALIDATION_FIXED_COARSE_FNO"
SEED=20261207
BOOTSTRAP_REPS=10000
YEARS=tuple(range(2005,2015))
GCMS=("CESM2","CNRM-CM6-1")

def binomial_sign_p_exact_two_sided(differences):
    """Two-sided exact symmetric-sign null; drop exactly zero differences."""
    import math
    nz=np.asarray(differences,dtype=float)
    nz=nz[nz!=0]
    n=len(nz)
    if n==0:return 1.
    k=int(np.sum(nz>0))
    lower=min(k,n-k)
    return min(1.,2*sum(math.comb(n,i) for i in range(lower+1))/(2**n))

def evaluate_per_gcm(gcm,record,seed=SEED,nboot=BOOTSTRAP_REPS):
    if (record.get("GCM")!=gcm or
        record.get("train_years")!=25 or record.get("validation_years")!=10 or
        record.get("train_daily_pairs")!=2300 or
        record.get("validation_daily_pairs")!=920 or
        record.get("fixed_epochs")!=2 or record.get("seed")!=11 or
        record.get("validation_2005_previously_seen_in_v612_pilot") is not True or
        record.get("future_SSP_target_read") is not False):
        raise ValueError("Original immutable fixed v6.13 training protocol mismatch")
    annual=record["validation_per_year"]
    if len(annual)!=10 or [x["Historical_year"] for x in annual]!=list(YEARS):
        raise ValueError("Original source annual validation years not complete/order-locked")
    f=np.array([r["same_grid_same_dates_FNO_RMSE_K"] for r in annual],dtype=float)
    p=np.array([r["same_grid_same_dates_Persistence_RMSE_K"] for r in annual],dtype=float)
    if not np.isfinite(f).all() or not np.isfinite(p).all() or (f<=0).any() or (p<=0).any():
        raise ValueError("Original RMSE values must be positive and finite")
    if (abs(np.sqrt(np.mean(f*f))-record["validation_all_2005_2014_FNO_RMSE_K"])>1e-6 or
        abs(np.sqrt(np.mean(p*p))-record["validation_all_2005_2014_Persistence_RMSE_K"])>1e-6):
        raise ValueError("Original pooled RMSE not reconstructible from same-size annual cohorts")
    if nboot<1000 or nboot>100000:raise ValueError("Bootstraps must be bounded")
    delta=p-f
    rng=np.random.default_rng(seed)
    resample=rng.integers(0,len(YEARS),size=(nboot,len(YEARS)))
    paired_mean=np.mean(delta[resample],axis=1)
    paired_reduction_pct=100*(1-np.sqrt(np.mean(f[resample]**2,axis=1))/
                                   np.sqrt(np.mean(p[resample]**2,axis=1)))
    lo,hi=np.quantile(paired_mean,[0.025,0.975])
    prlo,prhi=np.quantile(paired_reduction_pct,[0.025,0.975])
    original_rel_reduction=100*(1-record["validation_all_2005_2014_FNO_RMSE_K"]/
                                 record["validation_all_2005_2014_Persistence_RMSE_K"])
    return {
        "GCM":gcm,"validation_years":list(YEARS),"year_cluster_count":10,
        "paired_years_better_FNO":int(np.sum(delta>0)),
        "paired_years_worse_FNO":int(np.sum(delta<0)),
        "paired_years_equal":int(np.sum(delta==0)),
        "mean_annual_paired_Persistence_minus_FNO_RMSE_K":float(np.mean(delta)),
        "mean_annual_paired_improvement_bootstrap_95pct_CI_K":[float(lo),float(hi)],
        "pooled_all_grid_days_Persistence_RMSE_K":float(record["validation_all_2005_2014_Persistence_RMSE_K"]),
        "pooled_all_grid_days_FNO_RMSE_K":float(record["validation_all_2005_2014_FNO_RMSE_K"]),
        "original_pooled_RMSE_relative_reduction_pct":float(original_rel_reduction),
        "paired_year_cluster_bootstrap_pooled_RMSE_reduction_95pct_CI_pct":[float(prlo),float(prhi)],
        "two_sided_exact_sign_test_p_descriptive":float(binomial_sign_p_exact_two_sided(delta)),
        "year_cluster_bootstrap_reps":nboot,
        "rng_seed":seed,
        "validation_2005_previously_seen":True,
        "validation_not_final_blind_test":True,
        "year_sample_units_not_independent_future_GCM_replicates":True,
        "temporal_dependence_across_years_not_assessed":True,
        "future_SSP_temperature_values_read":False,
        "future_climate_shift_model_skill_tested":False,
        "paired_annual_records":[
            {"Historical_year":year,
             "Persistence_RMSE_K":float(pp),
             "FNO_RMSE_K":float(ff),
             "Persistence_minus_FNO_RMSE_K":float(d)}
            for year,pp,ff,d in zip(YEARS,p,f,delta)
        ]
    }

def run(source_path,source_ckpt_dir,dest):
    p=Path(source_path);d=json.loads(p.read_text())
    if (d.get("status")!=PARENT_STATUS or
        d.get("all_70_original_full_Historical_JJA_years_used") is not True or
        d.get("no_interannual_day_pair_concatenation") is not True or
        d.get("fixed_v612_architecture_optimizer_epochs_seed") is not True or
        d.get("coarse_pooled_not_native_grid") is not True or
        d.get("train_only_normalization") is not True or
        d.get("validation_2005_already_seen_in_earlier_pilots") is not True or
        d.get("blind_Historical_validation_claim") is not False or
        d.get("SSP_future_TAS_chunks_read")!=0 or
        d.get("independent_2060s_prospective_skill_claimed") is not False):
        raise ValueError("Original v6.13 source outcome/provenance contract mismatch")
    indexed={r["GCM"]:r for r in d["GCM_results"]}
    if len(d["GCM_results"])!=2 or set(indexed)!=set(GCMS):
        raise ValueError("Original GCM checkpoints/results inventory incomplete")
    check={}
    for g in GCMS:
        rec=indexed[g]
        file=Path(source_ckpt_dir)/rec["checkpoint_file"]
        if not file.is_file():raise FileNotFoundError("Original FNO checkpoint unavailable")
        sha=hashlib.sha256(file.read_bytes()).hexdigest()
        if sha!=rec["checkpoint_SHA256"]:
            raise ValueError("Original frozen FNO checkpoint SHA mismatch")
        check[g]={"file":file.name,"original_SHA256":sha}
    rows=[evaluate_per_gcm(g,indexed[g]) for g in GCMS]
    output=Path(dest)
    if output.exists():raise FileExistsError("Do not overwrite uncertainty source evidence")
    output.mkdir(parents=True)
    report={
        "status":STATUS,"original_v613_results_SHA256":hashlib.sha256(p.read_bytes()).hexdigest(),
        "original_v613_checkpoint_SHA256":check,
        "original_CI_run_ID":47878039126,
        "bootstrap_method":"paired calendar year resampling, 10 within-GCM years, per-GCM independent RNG",
        "bootstrap_reps":BOOTSTRAP_REPS,"rng_seed":SEED,
        "two_sided_sign_test":"exact, descriptive, exploratory, unadjusted for two GCM comparisons",
        "same_training_models_frozen_as_v613":True,
        "trained_any_new_FNO":False,
        "read_any_original_temperature_chunk":False,
        "read_any_future_SSP_TAS":False,
        "2005_Historical_validation_previously_seen":True,
        "independent_blind_skill_claim":False,
        "prospective_SSP_generalization_claim":False,
        "GCM_results":rows
    }
    (output/"v614_source_locked_two_GCM_Historical_paired_year_uncertainty_NOT_BLIND.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    with (output/"v614_source_locked_20_GCM_year_pairs.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=["GCM","Historical_year",
          "Persistence_RMSE_K","FNO_RMSE_K","Persistence_minus_FNO_RMSE_K"])
        w.writeheader()
        for r in rows:
            for a in r["paired_annual_records"]:
                w.writerow({"GCM":r["GCM"],**a})
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v613-source",required=True)
    p.add_argument("--v613-checkpoint-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run(a.v613_source,a.v613_checkpoint_dir,a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="GCM_results"},indent=2))
