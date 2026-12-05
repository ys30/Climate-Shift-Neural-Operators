"""v5.85 source-separated Historical-only scalar bias correction, BCC frozen FNO4x.

Exactly one simple additive bias per original frozen seed, estimated as
cos-lat weighted mean(truth - forecast) on REAL BCC 1960-69 Historical
daily 5day source forecasts. Apply the frozen corrections ONCE to
UNTOUCHED 1970-79 Historical daily forecast source. Compare 5-day
Persistence, untouched FNO and adjusted FNO. Evaluate persistent events
SEPARATELY per summer; no June-to-next-August artificial run merging.

This is earlier-than-model-training backward Historical evaluation,
NOT future SSP generalization or causal decomposition.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.analyze_cmip6_v569_multilead_persistence_reference import qualified,digest
# Keep this postprocessing-only audit independent of frozen network/torch imports.
# Same half-open run convention as the original v5.77 native event diagnostics.
def runs(mask):
    mask=np.asarray(mask,dtype=bool)
    if mask.ndim!=1:
        raise ValueError("Expected one native-cell daily event sequence")
    starts=np.flatnonzero(mask & ~np.r_[False,mask[:-1]])
    ends=np.flatnonzero(mask & ~np.r_[mask[1:],False])+1
    return zip(starts,ends)

STATUS="v585_BCC_REAL_HISTORICAL_SEPARATE_1960S_BIAS_FIT_1970S_HOLDOUT_NOT_FUTURE"
SEEDS=(11,22,33)
FITTING_YEARS=tuple(range(1960,1970))
VALIDATION_YEARS=tuple(range(1970,1980))

def original_archive(path,role,years):
    with np.load(path,allow_pickle=False) as z:
        keys=set(z.files)
        expected={"reference_TAS_K","persistence_TAS_K","target_month",
                  "native_latitude_degrees","native_longitude_east_degrees",
                  "historical_train_only_monthly_P95_K","year_ids",
                  "original_Historical_training_mean_K","original_Historical_training_std_K"}
        expected|={f"fno4_seed_{seed}_TAS_K" for seed in SEEDS}
        if keys!=expected:raise ValueError("Original frozen source archive schema changed")
        data={key:np.asarray(z[key]) for key in keys}
    truth=data["reference_TAS_K"]
    if truth.shape!=(10,87,23,23) or data["persistence_TAS_K"].shape!=truth.shape:
        raise ValueError("Native Historical source temperature windows not 10 x 87")
    for seed in SEEDS:
        if data[f"fno4_seed_{seed}_TAS_K"].shape!=truth.shape:
            raise ValueError("Missing frozen FNO seed or incorrect prediction tensor")
    if not np.array_equal(data["year_ids"],np.array(years,dtype=int)):
        raise ValueError("Original Historical year identity or role changed")
    if not np.array_equal(data["target_month"],
        np.tile(np.array([6]*25+[7]*31+[8]*31),(10,1))):
        raise ValueError("Common Historical target dates invalid")
    if data["historical_train_only_monthly_P95_K"].shape!=(12,23,23):
        raise ValueError("Original 1980-2004 train-only P95 missing")
    if data["native_latitude_degrees"].shape!=(23,):
        raise ValueError("Historical grid latitude invalid")
    for k in expected:
        if data[k].dtype.kind in "fiu" and not np.isfinite(data[k]).all():
            raise ValueError("Nonfinite source "+k)
    return data

def bias_fit(pred,truth,lat):
    """Precisely one global additive Kelvin bias per frozen seed."""
    if pred.shape!=truth.shape or pred.shape!=(10,87,23,23):
        raise ValueError("Wrong calibration source geometry")
    w=np.cos(np.deg2rad(lat.astype(np.float64))).reshape(1,1,23,1)
    if not np.all(w>0):raise ValueError("Native latitude weights invalid")
    delta=truth.astype(np.float64)-pred.astype(np.float64)
    bias=float(np.sum(delta*w)/(float(np.sum(w))*10*87*23))
    if not np.isfinite(bias):raise ValueError("Failed fit-only bias estimate")
    return bias

def validation_metrics(pred,true,p95,months,lat):
    """10 yearly series, no artificial temporal links between summers."""
    if pred.shape!=true.shape or pred.shape!=(10,87,23,23):
        raise ValueError("Expected ten separate native years")
    weighted=np.cos(np.deg2rad(lat.astype(np.float64)))
    if min(weighted)<=0:raise ValueError("Invalid native latitudes")
    w=weighted.reshape(1,23,1)
    TP=FP=FN=TN=ref_runs=omitted_runs=retained_runs=0.
    rmse_year=[]
    for year in range(10):
        t=true[year].astype(np.float64)
        p=pred[year].astype(np.float64)
        thr=p95[months[year].astype(int)-1]
        te=qualified(t>thr)
        pe=qualified(p>thr)
        TP+=float(np.sum(w*(te&pe)))
        FP+=float(np.sum(w*(~te&pe)))
        FN+=float(np.sum(w*(te&~pe)))
        TN+=float(np.sum(w*(~te&~pe)))
        rmse_year.append(float(np.sqrt(np.mean((p-t)**2))))
        truehot=t>thr;predhot=p>thr
        for i in range(23):
            for j in range(23):
                for a,b in runs(truehot[:,i,j]):
                    if b-a<3:continue
                    weight=float(weighted[i])
                    ref_runs+=weight
                    overlap=predhot[a:b,i,j]
                    if not np.any(overlap):omitted_runs+=weight
                    if max((z-y for y,z in runs(overlap)),default=0)>=3:
                        retained_runs+=weight
    if TP+FN<=0 or FP+TN<=0 or ref_runs<=0:
        raise ValueError("Historical 1970s source has undefined qualified event denominator")
    return {
      "weighted_qualified_event_recall":TP/(TP+FN),
      "weighted_qualified_event_FPR":FP/(FP+TN),
      "weighted_qualified_event_CSI":TP/(TP+FP+FN),
      "weighted_true_run_fully_omitted_fraction":omitted_runs/ref_runs,
      "weighted_true_run_interior_3day_retention_fraction":retained_runs/ref_runs,
      "RMSE_across_all_10years_K":float(np.sqrt(np.mean((pred.astype(np.float64)-true.astype(np.float64))**2))),
      "mean_RMSE_across_10_years_K":float(np.mean(rmse_year)),
      "mean_bias_across_all_10years_K":float(np.mean(pred.astype(np.float64)-true.astype(np.float64))),
      "true_qualified_area_days":TP+FN,
      "true_weighted_event_runs":ref_runs,
    }

def evaluate(source_dir,outdir):
    base=Path(source_dir)
    manifest_path=base/"v584_BCC_real_Historical_frozen_forecast_manifest.json"
    manifest=json.loads(manifest_path.read_text())
    if (manifest.get("status")!="v584_REAL_BCC_ORIGINAL_FROZEN_FNO4X_PRE1980_HISTORICAL_LEAD5_NO_ADJUSTMENT"
        or manifest.get("historical_source_CI_run")!=47555089655
        or manifest.get("correction_parameters_fitted") is not False
        or manifest.get("SSP_test_targets_opened") is not False
        or manifest.get("original_checkpoint_model_count")!=18
        or manifest.get("original_fno_seed_set")!=list(SEEDS)
        or manifest.get("strict_older_original_cross_version_84row_equivalence_pass") is not False):
        raise ValueError("Original unaltered source manifest/Scientific scope invalid")
    files={role:base/f"v584_BCC_{role}_original_frozen_lead5_daily_predictions.npz"
           for role in ("correction_fit","untouched_validation")}
    for role,path in files.items():
        if digest(path)!=manifest["prediction_archive_SHA256_by_role"][role]:
            raise ValueError("Original frozen prediction source SHA mismatch")
    fit=original_archive(files["correction_fit"],"correction_fit",FITTING_YEARS)
    test=original_archive(files["untouched_validation"],"untouched_validation",VALIDATION_YEARS)
    for key in ("native_latitude_degrees","native_longitude_east_degrees",
                "historical_train_only_monthly_P95_K",
                "original_Historical_training_mean_K","original_Historical_training_std_K"):
        if not np.array_equal(fit[key],test[key]):
            raise ValueError("Training-only fixed source/threshold/coordinates changed")
    lat=fit["native_latitude_degrees"]
    true_fit=fit["reference_TAS_K"]
    fitted={}
    for seed in SEEDS:
        key=f"fno4_seed_{seed}_TAS_K"
        fitted[seed]=bias_fit(fit[key],true_fit,lat)
    results=[]
    truth=test["reference_TAS_K"]
    reference=test["historical_train_only_monthly_P95_K"]
    months=test["target_month"]
    def append(model,seed,pred,correction=None):
        results.append({"GCM":"BCC","holdout_year_start":1970,
           "holdout_year_end":1979,"lead_days":5,"target_days_per_year":87,
           "model":model,"seed":seed if seed is not None else "",
           "fixed_fit_only_additive_bias_K":correction if correction is not None else "",
           **validation_metrics(pred,truth,reference,months,lat)})
    append("Persistence",None,test["persistence_TAS_K"])
    for seed in SEEDS:
        raw=test[f"fno4_seed_{seed}_TAS_K"]
        append("FNO 4x original",seed,raw)
        append("FNO 4x fit-only scalar offset",seed,(raw.astype(np.float64)+fitted[seed]).astype(np.float32),fitted[seed])
    if len(results)!=7:raise ValueError("Expected one baseline and 6 seed/adjustment records")
    summary=[]
    for model in ("Persistence","FNO 4x original","FNO 4x fit-only scalar offset"):
        subset=[x for x in results if x["model"]==model]
        keys=[k for k in subset[0] if k.startswith("weighted_") or k.startswith("RMSE_") or
              k.startswith("mean_RMSE_") or k.startswith("mean_bias_")]
        summary.append({"GCM":"BCC","model":model,
            "independent_GCM_count":1,"heldout_Historical_years":10,
            "frozen_original_FNO_seed_count":len(subset) if model!="Persistence" else 0,
            **{k:float(np.mean([v[k] for v in subset])) for k in keys}})
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite fitted-only correction and validation evidence")
    out.mkdir(parents=True)
    def write(file,data):
        with (out/file).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]))
            writer.writeheader();writer.writerows(data)
    write("v585_BCC_1970s_real_Historical_7_heldout_records.csv",results)
    write("v585_BCC_1970s_real_Historical_3_model_means.csv",summary)
    config={
      "status":STATUS,"GCM":"BCC",
      "historical_fit_years":[1960,1969],
      "independent_Historical_holdout_years":[1970,1979],
      "original_frozen_model_training_years":[1980,2004],
      "original_checkpoint_selection_years":[2005,2014],
      "fitted_scalar_additive_bias_K_by_seed":{str(k):v for k,v in fitted.items()},
      "original_verified_v584_manifest_SHA256":digest(manifest_path),
      "original_verified_v584_predictions_SHA256":{
        role:digest(path) for role,path in files.items()},
      "calibration_parameters_selected_without_1970s_truth":True,
      "validation_set_used_for_parameter_selection":False,
      "holdout_evaluated_once":True,
      "all_event_runs_scored_separately_by_year":True,
      "one_GCM_only":True,
      "backward_Historical_validation_not_prospective":True,
      "all_existing_SSP_outcomes_already_explored":True,
      "future_SSP_test_data_opened":False,
      "causal_variance_mediation_claimed":False,
      "independent_future_SSP_generalization_established":False,
      "old_original_84row_cross_version_source_equivalence_pass":False,
      "old_original_84row_cross_version_matched":81,
      "limit":"Original model trained later than the newly fit+heldout Historical 1960-79 periods, no independent future SSP test."
    }
    (out/"v585_BCC_fit_only_bias_Historical_holdout_manifest.json").write_text(
        json.dumps(config,indent=2,allow_nan=False)+"\n")
    return config

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(evaluate(a.source_dir,a.output_dir),indent=2))
