"""v6.16: frozen v6.15 lead1–5 Historical JJA paired-year uncertainty.

Only read source-authenticated v6.15 100-row result artifact, v6.14 source
bootstrap audit and original v6.13 model result manifests. NO TAS/SSP
array access and NO model training. Year-block bootstrap (10,000 fixed seed)
within each GCM; 10 two-sided exact sign tests adjusted via Holm across
2 GCMs x 5 lead times. Fixed common 87 summer start days per year/lead.
This Historical validation is NOT an untouched/blinded test; lead-pair
differences are descriptive, not independent multi-GCM climate evidence.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np

STATUS="v616_SOURCE_LOCKED_V615_HISTORICAL_MULTILEAD_YEAR_BOOTSTRAP_HOLM_NOT_BLIND"
V615_STATUS="v615_SOURCE_LOCKED_FROZEN_HISTORICAL_JJA_RECURSIVE_LEAD1_TO_5_NOT_BLIND"
V614_STATUS="v614_SOURCE_LOCKED_V613_HISTORICAL_PAIRED_YEAR_BOOTSTRAP_NOT_BLIND"
YEAR_IDS=tuple(range(2005,2015))
LEADS=(1,2,3,4,5)
GCMS=("CESM2","CNRM-CM6-1")
NBOOT=10000
SEED=20261207

def exact_sign_two_sided(diff):
    """Exact sign-test p with zero differences excluded."""
    d=np.asarray(diff,dtype=np.float64)
    nz=d[d!=0]
    n=len(nz)
    if n==0:
        return 1.0
    k=min(int((nz>0).sum()),int((nz<0).sum()))
    return min(1.,2*sum(math.comb(n,j) for j in range(k+1))/2**n)

def holm_adjust(pvals):
    p=np.asarray(pvals,dtype=float)
    if p.ndim!=1 or len(p)==0 or ((p<0)|(p>1)|(~np.isfinite(p))).any():
        raise ValueError("Holm requires finite exact probabilities")
    ids=np.argsort(p,kind="stable")
    ordered=np.maximum.accumulate(np.minimum(1.,(len(p)-np.arange(len(p)))*p[ids]))
    result=np.empty_like(ordered)
    result[ids]=ordered
    return result

def validate_originals(source,previous,old_v613):
    if (source.get("status")!=V615_STATUS
        or source.get("models_trained_in_this_run") is not False
        or source.get("SSP_future_TAS_chunks_read")!=0
        or source.get("future_SSP_skill_claim") is not False
        or source.get("independent_blind_Historical_validation") is not False
        or source.get("same_launches_per_GCM_year_per_lead")!=87
        or source.get("fixed_frozen_recursive_no_teacher_forcing") is not True
        or source.get("same_grid_same_target_FNO_vs_Persistence") is not True
        or source.get("original_frozen_model_CI")!=47878039126
        or source.get("original_source_Historical_statistics_CI")!=47887213697
        or source.get("Historical_years")!=list(YEAR_IDS)
        or source.get("lead_days")!=list(LEADS)
        or previous.get("status")!=V614_STATUS
        or previous.get("read_any_future_SSP_TAS") is not False
        or previous.get("trained_any_new_FNO") is not False
        or previous.get("independent_blind_skill_claim") is not False
        or old_v613.get("SSP_future_TAS_chunks_read")!=0
        or old_v613.get("blind_Historical_validation_claim") is not False):
        raise ValueError("Source-lead/model provenance gating failed")
    if source.get("source_v614_stats_SHA256") is None:
        raise ValueError("Source v6.14 sha missing")
    if source.get("source_v613_results_SHA256") is None:
        raise ValueError("Source v6.13 sha missing")
    original_sha={x["GCM"]:x["checkpoint_SHA256"] for x in old_v613["GCM_results"]}
    if (len(old_v613["GCM_results"])!=2 or set(original_sha)!=set(GCMS)
        or source.get("checkpoints_locked_to_v613_SHA256")!=original_sha):
        raise ValueError("Original model checkpoint hashes changed")
    for g in GCMS:
        if (previous["original_v613_checkpoint_SHA256"][g]["original_SHA256"]
            !=original_sha[g]):
            raise ValueError("v6.14 audited checkpoint identity changed")
    raw=source.get("all_rows",[])
    if len(raw)!=100:
        raise ValueError("Original v6.15 must have precisely 100 per-GCM-year-lead rows")
    indexed={}
    for x in raw:
        identity=(x.get("GCM"),x.get("Historical_year"),x.get("lead_days"))
        if (identity in indexed or identity[0] not in GCMS or
            identity[1] not in YEAR_IDS or identity[2] not in LEADS or
            x.get("same_initial_day_count")!=87 or
            x.get("same_original_target_calendar_days")!=87 or
            x.get("recursive_no_teacher_forcing") is not True or
            x.get("checkpoints_frozen") is not True or
            x.get("SSP_target_values_opened") is not False):
            raise ValueError("Missing, duplicate, or invalid frozen same-origin lead/year")
        for metric in ("fno_RMSE_K","Persistence_RMSE_K","fno_MAE_K","Persistence_MAE_K"):
            if not np.isfinite(x.get(metric,np.nan)) or x[metric]<=0:
                raise ValueError("Original lead-year metric nonfinite or nonpositive")
        indexed[identity]=x
    expected={(g,y,l) for g in GCMS for y in YEAR_IDS for l in LEADS}
    if set(indexed)!=expected:
        raise ValueError("Full 2x10x5 frozen source matrix incomplete")
    return indexed

def compute(source,previous,old_v613,seed=SEED,nboot=NBOOT):
    if nboot<1000 or nboot>100000:
        raise ValueError("Unbounded year-block bootstrap")
    ids=validate_originals(source,previous,old_v613)
    results=[]
    # Same sampled calendar years for all lead-pairs per GCM.
    for g_index,g in enumerate(GCMS):
        rng=np.random.default_rng(seed+g_index)
        resamples=rng.integers(0,10,size=(nboot,10))
        by_lead={}
        for lead in LEADS:
            rows=[ids[(g,year,lead)] for year in YEAR_IDS]
            baseline=np.array([x["Persistence_RMSE_K"] for x in rows],dtype=float)
            fno=np.array([x["fno_RMSE_K"] for x in rows],dtype=float)
            delta=baseline-fno
            original_base=float(np.sqrt(np.mean(baseline**2)))
            original_fno=float(np.sqrt(np.mean(fno**2)))
            relative=100.*(1.-original_fno/original_base)
            boot_absolute=np.mean(delta[resamples],axis=1)
            boot_relative=100.*(1.-np.sqrt(np.mean(fno[resamples]**2,axis=1))/
                                     np.sqrt(np.mean(baseline[resamples]**2,axis=1)))
            abs_ci=np.quantile(boot_absolute,[.025,.975])
            rel_ci=np.quantile(boot_relative,[.025,.975])
            by_lead[lead]=boot_relative
            results.append({
                "GCM":g,"lead_days":lead,"Historical_year_count":10,
                "same_initialization_count_per_year":87,
                "pooled_Persistence_RMSE_K":original_base,
                "pooled_FNO_RMSE_K":original_fno,
                "pooled_FNO_relative_RMSE_reduction_pct":relative,
                "annual_Persistence_minus_FNO_mean_K":float(delta.mean()),
                "year_paired_mean_K_bootstrap_95_CI":[float(x) for x in abs_ci],
                "year_block_pooled_relative_reduction_95_CI_pct":[float(x) for x in rel_ci],
                "FNO_better_annual_years":int((delta>0).sum()),
                "FNO_worse_annual_years":int((delta<0).sum()),
                "ties":int((delta==0).sum()),
                "two_sided_unadjusted_exact_sign_p":float(exact_sign_two_sided(delta)),
                "Holm_adjusted_sign_p_across_10_GCM_leads":None,
                "Historical_validation_previously_inspected":True,
                "independent_future_climate_test":False,
                "same_model_v613_no_retraining":True
            })
        # Comparisons of lead-5 relative improvement vs lead-1 use exactly
        # the same 10 bootstrap year indices; observational, exploratory.
        diff=by_lead[5]-by_lead[1]
        ci=np.quantile(diff,[.025,.975])
        results[-1]["lead5_minus_lead1_relative_reduction_bootstrap_95_CI_percentage_points"]=[
            float(ci[0]),float(ci[1])]
        results[-1]["lead5_minus_lead1_observed_reduction_percentage_points"]=float(
            results[-1]["pooled_FNO_relative_RMSE_reduction_pct"]-
            results[-5]["pooled_FNO_relative_RMSE_reduction_pct"]
        )
    adjusted=holm_adjust([r["two_sided_unadjusted_exact_sign_p"] for r in results])
    for r,p in zip(results,adjusted):
        r["Holm_adjusted_sign_p_across_10_GCM_leads"]=float(p)
    return {
        "status":STATUS,"GCMs":list(GCMS),"Historical_years":list(YEAR_IDS),
        "lead_days":list(LEADS),"GCM_year_lead_rows_original":100,
        "year_block_bootstrap_reps":nboot,"seed":seed,
        "statistical_family_comparisons":10,
        "multiplicity_correction":"Holm for ten two-sided exact sign tests (2 GCM x 5 lead)",
        "lead5_minus_lead1_delta_CI_exploratory":True,
        "interannual_dependence_not_modeled":True,
        "same_original_frozen_checkpoints":True,
        "new_FNO_training":False,"original_tas_source_chunks_read":0,
        "SSP_future_tas_chunks_read":0,
        "historical_validation_not_untouched_blind":True,
        "future_SSP_skill_established":False,
        "results":results
    }

def run(v615_path,v614_path,v613_path,outdir):
    ps={k:Path(v) for k,v in (("v615",v615_path),("v614",v614_path),("v613",v613_path))}
    data={k:json.loads(p.read_text()) for k,p in ps.items()}
    if (data["v615"].get("source_v613_results_SHA256")!=hashlib.sha256(ps["v613"].read_bytes()).hexdigest()
        or data["v615"].get("source_v614_stats_SHA256")!=hashlib.sha256(ps["v614"].read_bytes()).hexdigest()
        or data["v614"].get("original_v613_results_SHA256")!=hashlib.sha256(ps["v613"].read_bytes()).hexdigest()):
        raise ValueError("Original source outcome JSON SHA256 chain changed")
    result=compute(data["v615"],data["v614"],data["v613"])
    result["original_source_sha256"]={k:hashlib.sha256(p.read_bytes()).hexdigest() for k,p in ps.items()}
    out=Path(outdir)
    if out.exists():raise FileExistsError("Never overwrite original independent analysis output")
    out.mkdir(parents=True)
    (out/"v616_frozen_Historical_recursive_1to5_leads_twoGCM_pairedYear_CI.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    fields=["GCM","lead_days","pooled_Persistence_RMSE_K","pooled_FNO_RMSE_K",
            "pooled_FNO_relative_RMSE_reduction_pct","annual_Persistence_minus_FNO_mean_K",
            "FNO_better_annual_years","FNO_worse_annual_years",
            "two_sided_unadjusted_exact_sign_p","Holm_adjusted_sign_p_across_10_GCM_leads",
            "year_block_pooled_relative_reduction_95_CI_pct"]
    with (out/"v616_frozen_Historical_recursive_paired_year_summary_10_rows.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader()
        for r in result["results"]:
            w.writerow({name:r[name] for name in fields})
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v615-source",required=True)
    p.add_argument("--v614-source",required=True)
    p.add_argument("--v613-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run(a.v615_source,a.v614_source,a.v613_source,a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="results"},indent=2))
