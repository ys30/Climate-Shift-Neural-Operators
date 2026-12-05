"""Source-frozen, training-UNTOUCHED FNO4x fixed-transform sensitivity.

This is a *diagnostic intervention*, not calibrated forecast improvement or
causal mediation analysis. The three fixed changes are specified in Kelvin
before reading any SSP outcomes: +0.5 K; 1.1x anomalies from the fixed
HISTORICAL training-mean; both. The transformed FNO inputs/outputs are NEVER
fed back into recursive rollout. Exactly one postprocessing operation is
applied AFTER the five original frozen steps. No target data is used for
transformation, threshold selection or parameter fit.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.analyze_cmip6_v569_multilead_persistence_reference import metrics,digest
from scripts.analyze_cmip6_v577_event_run_threshold_distance import event_duration_diagnostics
from scripts.evaluate_cmip6_v529_awi_2040_contiguous_holdout import verified_frozen
from scripts.run_cmip6_v569_awi_recursive_fno_pilot import recursive_predict
from scripts.evaluate_cmip6_bcc_v54_frozen_ssp import inspect_frozen_sources
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen
from scripts.evaluate_cmip6_v523_bcc_contiguous_summer import predict as bcc_predict
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import fixed_prediction as cams_predict

RUNS={"AWI":46744129282,"BCC":46737630758,"CAMS":46744129159}
CASES={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
SEEDS=(11,22,33)
# PRE-DECLARED fixed intervention, no fitted/tuned degrees of freedom.
TRANSFORMS={"untouched":(0.,1.),"fixed_plus_0p5K":(0.5,1.),
            "fixed_historical_amp_1p1x":(0.,1.1),
            "fixed_plus_0p5K_and_amp_1p1x":(0.5,1.1)}
STATUS="v579_FNO4X_FIXED_POSTPROCESS_ONLY_NO_SSP_FITTING_NOT_CAUSAL"

def apply_fixed(x,historical_mean,shift,amplitude):
    """Only FNO output is transformed; no dependence on future target truth."""
    if shift not in (0.,0.5) or amplitude not in (1.,1.1):
        raise ValueError("Only four predeclared interventions allowed")
    if not np.isfinite(historical_mean) or not np.isfinite(x).all():
        raise ValueError("Invalid source prediction or frozen Historical centering")
    return ((x.astype(np.float64)-float(historical_mean))*amplitude+
            float(historical_mean)+shift).astype(np.float32)

def run(gcm,historical,metadata,arm_dir,source_dir,output_dir):
    if gcm not in RUNS:raise ValueError("Only original AWI/BCC/CAMS GCM sources")
    if gcm=="AWI":
        frozen=verified_frozen(historical,arm_dir)
        if len(frozen["models"])!=18:raise ValueError("Incomplete AWI checkpoints")
        mean=float(frozen["train_mean"]);shape=(26,27)
    elif gcm=="BCC":
        frozen=inspect_frozen_sources(historical,arm_dir)
        if len(frozen["checkpoints"])!=18:raise ValueError("Incomplete BCC checkpoints")
        mean=float(frozen["mean"]);shape=(23,23)
    else:
        if not metadata:raise ValueError("Original CAMS metadata required")
        frozen=inspect_frozen(historical,metadata,arm_dir)
        if len(frozen["checkpoints"])!=18:raise ValueError("Incomplete CAMS checkpoints")
        mean=float(frozen["mu"]);shape=tuple(frozen["shape"])
    if not 150.<mean<350.:
        raise ValueError("Original Historical mean in Kelvin invalid")
    import torch
    torch.set_num_threads(1)
    pattern=("BCC_*_original_daily_TAS.npz" if gcm=="BCC"
             else f"{gcm}_*_original_native_daily_TAS.npz")
    files=sorted(Path(source_dir).glob(pattern))
    if len(files)!=4:raise ValueError("Four frozen native source cases required")
    rows=[];source_hash={};replay=[]
    for path in files:
        name=path.stem.split("_")
        year,ssp=int(name[1]),name[2]
        if (year,ssp) not in CASES or (year,ssp) in source_hash:
            raise ValueError("Source case missing/repeated")
        source_hash[(year,ssp)]=digest(path)
        with np.load(path,allow_pickle=False) as z:
            x=np.asarray(z["persistence_TAS_K"])
            y=np.asarray(z["reference_TAS_K"])
            month=np.asarray(z["target_month"])
            threshold=np.asarray(z["historical_monthly_p95_K"])
            lat=np.asarray(z["native_latitude_degrees"])
            saved={s:np.asarray(z[f"fno_weight_3_seed_{s}_TAS_K"]) for s in SEEDS}
        if (x.shape!=(91,*shape) or y.shape!=x.shape or
            threshold.shape!=(12,*shape) or lat.shape!=(shape[0],)):
            raise ValueError("Wrong original GCM native geometry")
        if not np.array_equal(x[1:],y[:-1]):
            raise ValueError("Original native daily source parity broke")
        if not np.array_equal(month,np.array([6]*29+[7]*31+[8]*31)):
            raise ValueError("Original target months changed")
        seq=np.concatenate((x[:1],y),axis=0)
        truth=seq[5:]
        origin=seq[:87,None]
        replay_origin=seq[4:91,None]
        m=month[4:]
        actual_threshold=threshold[m.astype(int)-1]
        if len(truth)!=87 or not np.array_equal(truth,y[4:]):
            raise ValueError("87 common target days changed")
        def collect(model,seed,transform,prediction):
            score=metrics(prediction,truth,threshold,m,lat)
            runmetrics=event_duration_diagnostics(prediction,truth,actual_threshold,lat)
            rows.append({
              "gcm":gcm,"year":year,"scenario":ssp,"lead_days":5,
              "common_target_days":87,"model":model,"seed":seed if seed is not None else "",
              "fixed_transform":transform,"historical_training_mean_K":mean,
              "teacher_forcing_after_origin":False,
              "source_exporter_run":RUNS[gcm],
              "source_npz_sha256":source_hash[(year,ssp)],
              **score,**runmetrics})
        collect("Persistence",None,"untouched",origin[:,0])
        for seed in SEEDS:
            if gcm=="AWI":
                check=recursive_predict(frozen,3,seed,replay_origin,1)
                fno=recursive_predict(frozen,3,seed,origin,5)
            else:
                predict=bcc_predict if gcm=="BCC" else cams_predict
                check=predict(frozen,"fno",3,seed,replay_origin)[:,0]
                state=origin.astype(np.float32).copy()
                for _ in range(5):
                    state=predict(frozen,"fno",3,seed,state)
                    if state.shape!=(87,1,*shape) or not np.isfinite(state).all():
                        raise ValueError("Original frozen autoregression diverged")
                fno=state[:,0]
            if check.shape!=saved[seed][4:].shape:
                raise ValueError("Original one-step model archive geometry invalid")
            err=float(np.max(np.abs(check.astype(float)-saved[seed][4:].astype(float))))
            replay.append(err)
            if err>0.001:raise ValueError("Original frozen one-day output replay >1mK")
            for key,(shift,scale) in TRANSFORMS.items():
                pred=apply_fixed(fno,mean,shift,scale)
                collect("FNO 4x",seed,key,pred)
    if len(rows)!=52 or len(replay)!=12 or set(source_hash)!=CASES:
        raise ValueError("Original 4 source cases × [Persistence+3seeds×4 fixed interventions] missing")
    measure=("recall","fpr","rmse_K",
        "true_event_runs_entirely_missed_fraction",
        "true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction",
        "true_event_runs_with_any_forecast_gap_fraction",
        "true_event_runs_entirely_hot_in_forecast_fraction")
    summary=[]
    for model,transform in [("Persistence","untouched")]+[("FNO 4x",t) for t in TRANSFORMS]:
        means=[]
        for yr,ssp in sorted(CASES):
            group=[r for r in rows if r["year"]==yr and r["scenario"]==ssp and
                   r["model"]==model and r["fixed_transform"]==transform]
            if len(group)!=(1 if model=="Persistence" else 3):
                raise ValueError("Incomplete seed/case intervention block")
            means.append({metric:float(np.mean([r[metric] for r in group])) for metric in measure})
        summary.append({"gcm":gcm,"model":model,"fixed_transform":transform,
                        "independent_GCM_count":1,"correlated_conditions":4,
                        **{"mean_"+k:float(np.mean([m[k] for m in means])) for k in measure}})
    out=Path(output_dir)
    if out.exists():raise FileExistsError("Do not overwrite original source outputs")
    out.mkdir(parents=True)
    def emit(name,table):
        with (out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(table[0]))
            w.writeheader();w.writerows(table)
    emit("GCM_lead5_FNO4x_original_fixed_postprocess_52rows.csv",rows)
    emit("GCM_lead5_5arm_fixed_sensitivity_means.csv",summary)
    manifest={
      "status":STATUS,"gcm":gcm,"independent_GCM_count":1,
      "original_source_exporter_run":RUNS[gcm],
      "native_source_case_sha256":{f"{y}_{s}":v for (y,s),v in sorted(source_hash.items())},
      "historical_source_sha256":digest(historical),
      "fixed_historical_train_mean_K":mean,
      "lead_days":5,"common_target_days":87,"source_case_count":4,
      "original_fno4x_seeds":[11,22,33],"original_one_day_replay_checks":12,
      "maximum_one_day_replay_difference_K":max(replay),
      "record_count":52,"summary_rows":5,
      "fixed_shift_K":0.5,"fixed_scale":1.1,
      "postprocess_only_after_original_five_recursive_steps":True,
      "future_truth_used_for_calibration":False,
      "future_predictions_used_to_fit_adjustment":False,
      "future_truth_used_for_postprocess_selection":False,
      "no_future_retraining":True,"teacher_forcing":False,
      "causal_mediation_proven":False,"generalized_improvement_proven":False,
      "old_original_strict_84row_source_equivalence_pass":False,
      "old_original_strict_84row_matches":81,
      "note":"Predeclared fixed perturbation sensitivity, NOT independently calibrated or causally identified improvement."
    }
    (out/"GCM_lead5_fixed_intervention_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--gcm",choices=tuple(RUNS),required=True)
    for key in ("historical","arm-dir","source-dir","output-dir"):
        p.add_argument("--"+key,required=True)
    p.add_argument("--metadata")
    a=p.parse_args()
    print(json.dumps(run(a.gcm,a.historical,a.metadata,a.arm_dir,a.source_dir,a.output_dir),indent=2))
