"""v5.92 paired-year exploratory uncertainty for three actual Historical GCMs.

Unit of paired resampling: original 1970..1979 YEAR (within GCM).
Original seed set (11,22,33) is fixed; NEVER resample pixels or seeds as
independent climate models. The correction is fit only in 1960s; loaded as
an immutable recorded scalar. Model selection was in original 2005..2014.
No prospective SSP generalization or causal/statistical claim.
"""
from __future__ import annotations
import argparse,csv,json,hashlib
from pathlib import Path
import numpy as np
from scripts.synthesize_cmip6_v591_three_gcm_real_historical_holdouts import (
    GCM_CONFIG,MODELS,validate_source,sha
)
from scripts.analyze_cmip6_v569_multilead_persistence_reference import qualified

ARCHIVES={
    "AWI":("v587_AWI_untouched_validation_original_frozen_lead5_daily_predictions.npz",
           "v587_AWI_real_Historical_frozen_forecast_manifest.json",
           "prediction_archive_sha256_by_role",26,27),
    "BCC":("v584_BCC_untouched_validation_original_frozen_lead5_daily_predictions.npz",
           "v584_BCC_real_Historical_frozen_forecast_manifest.json",
           "prediction_archive_SHA256_by_role",23,23),
    "CAMS":("v589_CAMS_untouched_validation_original_frozen_lead5_daily_predictions.npz",
            "v589_CAMS_real_Historical_frozen_forecast_manifest.json",
            "prediction_archive_sha256_by_role",23,23),
}
SEEDS=("11","22","33")
METRICS=("rmse_K","event_recall","event_FPR","event_CSI")
STATUS="v592_PAIRED_YEAR_BOOTSTRAP_REAL_HISTORICAL_1970S_EXPLORATORY_ONLY"

def native_year_counts(pred,truth,p95,months,lat):
    """Keep within-year continuous >=3-day hot runs and native area weights."""
    if pred.shape!=truth.shape or pred.shape[0]!=87:
        raise ValueError("Require exactly one 87-target-day matched summer")
    if months.shape!=(87,) or not np.array_equal(months,[6]*25+[7]*31+[8]*31):
        raise ValueError("Original 1970s native common target months changed")
    w=np.cos(np.deg2rad(np.asarray(lat,dtype=np.float64)))[None,:,None]
    if not np.all(w>0) or len(lat)!=pred.shape[1]:
        raise ValueError("Invalid native GCM latitude weights")
    if p95.shape!=(12,*pred.shape[1:]):
        raise ValueError("Wrong original training-only monthly threshold geometry")
    thr=p95[months-1]
    actual=qualified(truth>thr)
    estimate=qualified(pred>thr)
    tp=float(np.sum(w*(actual & estimate)))
    fp=float(np.sum(w*(~actual & estimate)))
    fn=float(np.sum(w*(actual & ~estimate)))
    tn=float(np.sum(w*(~actual & ~estimate)))
    sse=float(np.sum((pred.astype(np.float64)-truth.astype(np.float64))**2))
    return np.array([sse,tp,fp,fn,tn],dtype=np.float64)

def summary(counts):
    """Aggregate fixed 10-year matched prediction error and weighted event counts."""
    a=np.asarray(counts,dtype=np.float64)
    if a.ndim!=2 or a.shape[1]!=5:
        raise ValueError("Expected year x [SSE TP FP FN TN]")
    sse,tp,fp,fn,tn=a.sum(axis=0)
    if tp+fn<=0 or fp+tn<=0 or tp+fp+fn<=0:
        raise ValueError("Undefined rare event denominator: no fabricated score")
    return {
        "rmse_K":float(np.sqrt(sse/(len(a)*87*a.shape[-1]*0+1))),  # replaced below by cell count
        "event_recall":float(tp/(tp+fn)),
        "event_FPR":float(fp/(fp+tn)),
        "event_CSI":float(tp/(tp+fp+fn)),
    }

def metrics_for_years(counts,indices,cells):
    x=np.asarray(counts)[indices].sum(axis=0)
    sse,tp,fp,fn,tn=x
    if tp+fn<=0 or fp+tn<=0 or tp+fp+fn<=0:
        return None
    return np.array([
        np.sqrt(sse/(len(indices)*87*cells)),
        tp/(tp+fn),fp/(fp+tn),tp/(tp+fp+fn)
    ],dtype=float)

def original_counts(gcm,folder,source_root):
    file,manifest_file,hash_key,nlat,nlon=ARCHIVES[gcm]
    path=folder/file
    archive_manifest=json.loads((folder/manifest_file).read_text())
    if sha(path)!=archive_manifest[hash_key]["untouched_validation"]:
        raise ValueError(gcm+" original frozen 1970s checkpoint forecast SHA mismatch")
    _,_,fit_manifest=GCM_CONFIG[gcm]
    correction=json.loads((source_root/fit_manifest).read_text())
    if (correction.get("GCM")!=gcm or
        correction.get("independent_Historical_holdout_years")!=[1970,1979] or
        correction.get("calibration_parameters_selected_without_1970s_truth") is not True):
        raise ValueError(gcm+" original fit-only correction provenance incompatible")
    with np.load(path,allow_pickle=False) as npz:
        z={k:np.asarray(npz[k]) for k in npz.files}
    truth=z["reference_TAS_K"]
    if (truth.shape!=(10,87,nlat,nlon) or
        not np.array_equal(z["year_ids"],np.arange(1970,1980)) or
        z["historical_train_only_monthly_P95_K"].shape!=(12,nlat,nlon) or
        z["target_month"].shape!=(10,87)):
        raise ValueError(gcm+" source geometry/year identity changed")
    p95=z["historical_train_only_monthly_P95_K"]
    lat=z["native_latitude_degrees"]
    if lat.shape!=(nlat,):
        raise ValueError(gcm+" latitude identity changed")
    model_counts={}
    def by_year(arr):
        return np.stack([native_year_counts(
            arr[i],truth[i],p95,z["target_month"][i],lat
        ) for i in range(10)])
    model_counts["Persistence"]=[by_year(z["persistence_TAS_K"])]
    for model in MODELS[1:]:
        outputs=[]
        for seed in SEEDS:
            raw=z[f"fno4_seed_{seed}_TAS_K"]
            if raw.shape!=truth.shape:
                raise ValueError("Missing original frozen FNO seed tensor")
            if model==MODELS[2]:
                delta=float(correction["fitted_scalar_additive_bias_K_by_seed"][seed])
                if not np.isfinite(delta):
                    raise ValueError("Invalid fit-only offset")
                arr=(raw.astype(np.float64)+delta).astype(np.float32)
            else:
                arr=raw
            outputs.append(by_year(arr))
        model_counts[model]=outputs
    return model_counts,(nlat*nlon),{
        "original_holdout_prediction_sha256":sha(path),
        "original_holdout_forecast_manifest_sha256":sha(folder/manifest_file),
        "original_1960s_fit_bias_manifest_sha256":sha(source_root/fit_manifest),
    }

def paired_bootstrap(counts,cells,iterations=2000,seed=59192):
    if iterations<100 or iterations>100000:
        raise ValueError("Invalid bootstrap size")
    rng=np.random.default_rng(seed)
    base=counts[MODELS[0]][0]
    rows=[]
    point={}
    for model in MODELS:
        seed_metrics=[metrics_for_years(c,np.arange(10),cells) for c in counts[model]]
        if any(x is None for x in seed_metrics):
            raise ValueError("Undefined ten-year event denominator")
        point[model]=np.mean(seed_metrics,axis=0)
    for model in MODELS[1:]:
        diffs=np.zeros((iterations,len(METRICS)),dtype=float)
        valid=0
        for b in range(iterations):
            picked=rng.integers(0,10,size=10)
            p=metrics_for_years(base,picked,cells)
            q=[metrics_for_years(x,picked,cells) for x in counts[model]]
            if p is None or any(x is None for x in q):
                continue
            diffs[valid]=np.mean(q,axis=0)-p
            valid+=1
        if valid<0.95*iterations:
            raise ValueError("Bootstrap undefined too often due to event rarity")
        diffs=diffs[:valid]
        observed=point[model]-point[MODELS[0]]
        for j,metric in enumerate(METRICS):
            lower,upper=np.quantile(diffs[:,j],[.025,.975])
            rows.append({
                "model":model,"contrast":"model minus Persistence",
                "metric":metric,"observed_delta":float(observed[j]),
                "paired_year_bootstrap_lower_2p5":float(lower),
                "paired_year_bootstrap_upper_97p5":float(upper),
                "valid_bootstrap_replicates":valid,
                "resampling_unit":"1970-1979 original Historical year",
                "independent_GCM_or_seed_replication_claimed":False,
                "significance_or_pvalue_claimed":False
            })
    return rows,point

def run(source_root,forecast_root,outdir,iterations=2000):
    sources=Path(source_root); forecasts=Path(forecast_root); out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite exploratory uncertainty")
    results=[];annual=[];provenance={}
    for i,gcm in enumerate(("AWI","BCC","CAMS")):
        original,_=validate_source(gcm,sources/gcm.lower())
        counts,cells,proof=original_counts(gcm,forecasts/gcm.lower(),sources/gcm.lower())
        # Fail closed: recompute every fixed aggregate directly from original forecast arrays,
        # compare original 1970s metrics with previously independently successful audit.
        for model in MODELS:
            for col,original_key in (
                ("rmse_K","RMSE_across_all_10years_K"),
                ("event_recall","weighted_qualified_event_recall"),
                ("event_FPR","weighted_qualified_event_FPR"),
                ("event_CSI","weighted_qualified_event_CSI"),
            ):
                j=METRICS.index(col)
                values=[metrics_for_years(c,np.arange(10),cells) for c in counts[model]]
                if any(v is None for v in values):
                    raise ValueError("Undefined verified source event")
                actual=float(np.mean([v[j] for v in values]))
                expected=original[model][original_key]
                if not np.isclose(actual,expected,rtol=0,atol=2e-5):
                    raise ValueError(f"{gcm} {model} {col} failed archived original source replay: {actual} vs {expected}")
            for sample,c in enumerate(counts[model]):
                for yr in range(10):
                    annual.append({"GCM":gcm,"model":model,
                                   "seed":"" if model==MODELS[0] else SEEDS[sample],
                                   "year":1970+yr,"SSE_K2":float(c[yr,0]),
                                   "event_TP":float(c[yr,1]),"event_FP":float(c[yr,2]),
                                   "event_FN":float(c[yr,3]),"event_TN":float(c[yr,4])})
        uncertain,_=paired_bootstrap(counts,cells,iterations,seed=59192+i)
        for item in uncertain:
            item={"GCM":gcm,**item}
            results.append(item)
        provenance[gcm]={"original_forecast":proof,
                         "number_original_years":10,"native_cell_count":cells}
    out.mkdir(parents=True)
    for filename,rows in (
        ("v592_1970s_three_GCM_paired_year_24_contrasts.csv",results),
        ("v592_original_1970s_yearwise_frozen_forecast_contingency.csv",annual),
    ):
        with (out/filename).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(rows[0]))
            writer.writeheader();writer.writerows(rows)
    manifest={
        "status":STATUS,"GCM_count":3,"original_years":list(range(1970,1980)),
        "fit_only_decade":[1960,1969],"original_training_years":[1980,2004],
        "original_checkpoint_selection_years":[2005,2014],
        "bootstrap_iterations":iterations,
        "resampling_unit":"paired year within each GCM (not pixels, seeds, or GCM)",
        "bootstrap_inference_scope":"exploratory conditional on three selected GCMs, fixed original seed set, backward Historical 1970s",
        "future_SSP_targets_read":False,"independent_future_generalization_claimed":False,
        "posthoc_population_statistical_significance_claimed":False,
        "original_archived_aggregate_replayed_for_all_three_GCMs":True,
        "source_SHA256":provenance,
    }
    (out/"v592_three_GCM_paired_year_exploratory_manifest.json").write_text(
        json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--source-root",required=True)
    a.add_argument("--forecast-root",required=True)
    a.add_argument("--output-dir",required=True)
    a.add_argument("--bootstrap-iterations",type=int,default=2000)
    x=a.parse_args()
    print(json.dumps(run(x.source_root,x.forecast_root,x.output_dir,x.bootstrap_iterations),indent=2))
