"""Original native five-day recursive FNO run-length and threshold-distance audit.

Run-length truth and forecasts are evaluated on 87 identical TARGET days.
A 3-day event is a duration condition, not the lead time. Truth-event
interior matching is deliberately conservative and is NOT the prior
event-day Recall/FPR metric. Separate source CI required before reporting.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.analyze_cmip6_v569_multilead_persistence_reference import metrics,digest
from scripts.evaluate_cmip6_v529_awi_2040_contiguous_holdout import verified_frozen
from scripts.run_cmip6_v569_awi_recursive_fno_pilot import recursive_predict
from scripts.evaluate_cmip6_bcc_v54_frozen_ssp import inspect_frozen_sources
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen
from scripts.evaluate_cmip6_v523_bcc_contiguous_summer import predict as bcc_predict
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import fixed_prediction as cams_predict

RUNS={"AWI":46744129282,"BCC":46737630758,"CAMS":46744129159}
CASES={(year,scenario) for year in (2040,2050) for scenario in ("ssp245","ssp585")}
STATUS="v577_LEAD5_ORIGINAL_FROZEN_NATIVE_EVENT_DURATION_THRESHOLD_DISTANCE_NOT_CAUSAL"

def runs(x):
    x=np.asarray(x,dtype=bool)
    starts=np.flatnonzero(x & ~np.r_[False,x[:-1]])
    ends=np.flatnonzero(x & ~np.r_[x[1:],False])+1
    return zip(starts,ends)

def event_duration_diagnostics(pred,truth,threshold,lat):
    """All durations confined to common 87-day support, weighted by latitude."""
    if pred.shape!=truth.shape or pred.shape!=threshold.shape or pred.ndim!=3 or len(pred)!=87:
        raise ValueError("Wrong original 87-day target/source geometry")
    if np.any(~np.isfinite(pred)) or np.any(~np.isfinite(truth)) or np.any(~np.isfinite(threshold)):
        raise ValueError("Nonfinite native daily source")
    if lat.shape!=(truth.shape[1],):raise ValueError("Wrong native latitude")
    cosine=np.cos(np.deg2rad(lat.astype(float)))
    if np.any(cosine<=0):raise ValueError("Invalid cosine-weighted native latitudes")
    t_hot=truth>threshold
    p_hot=pred>threshold
    full=breaks=none=matched=total_days=ref_dur=pred_dur=ref_event_runs=pred_event_runs=0.
    for i in range(truth.shape[1]):
        w=float(cosine[i])
        for j in range(truth.shape[2]):
            pred_runs=list(runs(p_hot[:,i,j]))
            true_runs=list(runs(t_hot[:,i,j]))
            for a,b in pred_runs:
                if b-a>=3:
                    pred_event_runs+=w
                    pred_dur+=w*(b-a)
            for a,b in true_runs:
                if b-a<3:continue
                ref_event_runs+=w
                ref_dur+=w*(b-a)
                total_days+=w*(b-a)
                overlap=np.asarray(p_hot[a:b,i,j],dtype=bool)
                if not np.any(overlap):none+=w
                if not np.all(overlap):breaks+=w
                # A forecast run can start before/after this true event.
                # Count ONLY consecutive hot forecast days INSIDE the truth event.
                longest=max((end-start for start,end in runs(overlap)),default=0)
                if longest>=3:matched+=w
                if np.all(overlap):full+=w
    if ref_event_runs<=0 or pred_event_runs<=0:
        raise ValueError("Undefined source qualified event-run denominator")
    # Explicit, prespecified true-distance-to-threshold bins, all target pixels
    margin=(truth-threshold).astype(float)
    forecast_margin=(pred-threshold).astype(float)
    bins={
        "true_margin_0_to_1K":(margin>0)&(margin<=1),
        "true_margin_1_to_2K":(margin>1)&(margin<=2),
        "true_margin_above_2K":margin>2,
        "true_margin_minus_1_to_0K":(margin<=0)&(margin>=-1),
    }
    d={
        "true_weighted_event_runs":ref_event_runs,
        "forecast_weighted_event_runs":pred_event_runs,
        "true_event_run_mean_duration_days":ref_dur/ref_event_runs,
        "forecast_event_run_mean_duration_days":pred_dur/pred_event_runs,
        "true_event_runs_entirely_missed_fraction":none/ref_event_runs,
        "true_event_runs_with_any_forecast_gap_fraction":breaks/ref_event_runs,
        "true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction":matched/ref_event_runs,
        "true_event_runs_entirely_hot_in_forecast_fraction":full/ref_event_runs,
        "true_event_total_weighted_days":total_days,
    }
    weights=cosine[None,:,None]
    for name,domain in bins.items():
        denom=float(np.sum(domain*weights))
        if denom<=0:
            raise ValueError(f"No native source samples in prespecified {name} bin")
        missed=domain & ~p_hot if name!="true_margin_minus_1_to_0K" else domain & p_hot
        d[name+"_area_fraction"]=denom/float(np.sum(np.ones_like(domain)*weights))
        d[name+"_wrong_side_fraction"]=float(np.sum(missed*weights)/denom)
        d[name+"_mean_signed_error_K"]=float(np.sum(domain*(pred-truth)*weights)/denom)
    return d

def generate(gcm,historical,metadata,arm_dir,source_dir,output_dir):
    if gcm not in RUNS:raise ValueError("Only AWI/BCC/CAMS original GCMs")
    if gcm=="AWI":
        frozen=verified_frozen(historical,arm_dir)
        if len(frozen["models"])!=18:raise ValueError("Original AWI checkpoint set incomplete")
        shape=(26,27)
    elif gcm=="BCC":
        frozen=inspect_frozen_sources(historical,arm_dir)
        if len(frozen["checkpoints"])!=18:raise ValueError("Original BCC checkpoint set incomplete")
        shape=(23,23)
    else:
        if not metadata:raise ValueError("CAMS requires original Historical JSON")
        frozen=inspect_frozen(historical,metadata,arm_dir)
        if len(frozen["checkpoints"])!=18:raise ValueError("Original CAMS checkpoint set incomplete")
        shape=tuple(frozen["shape"])
    import torch
    torch.set_num_threads(1)
    pat=("BCC_*_original_daily_TAS.npz" if gcm=="BCC" else
         f"{gcm}_*_original_native_daily_TAS.npz")
    paths=sorted(Path(source_dir).glob(pat))
    if len(paths)!=4:raise ValueError("Require all four frozen future source cases")
    bycase={};one_step_diffs=[];rows=[]
    for path in paths:
        parts=path.stem.split("_")
        year,scenario=int(parts[1]),parts[2]
        if (year,scenario) not in CASES or (year,scenario) in bycase:
            raise ValueError("Repeated or unregistered future condition")
        bycase[(year,scenario)]=digest(path)
        with np.load(path,allow_pickle=False) as z:
            x=np.asarray(z["persistence_TAS_K"])
            y=np.asarray(z["reference_TAS_K"])
            m=np.asarray(z["target_month"])
            q=np.asarray(z["historical_monthly_p95_K"])
            lat=np.asarray(z["native_latitude_degrees"])
            archived={(w,seed):np.asarray(z[f"fno_weight_{w}_seed_{seed}_TAS_K"])
                      for w in (0,3) for seed in (11,22,33)}
        if x.shape!=(91,*shape) or y.shape!=x.shape or q.shape!=(12,*shape):
            raise ValueError("Wrong native grid size")
        if not np.array_equal(x[1:],y[:-1]):
            raise ValueError("Original source day-ahead parity failed")
        if not np.array_equal(m,np.array([6]*29+[7]*31+[8]*31)):
            raise ValueError("Source month targets changed")
        series=np.concatenate((x[:1],y),axis=0)
        targets=series[5:]
        threshold=q[m[4:].astype(int)-1]
        lead5_origin=series[:87,None]
        lead1_origin=series[4:91,None]
        if not np.array_equal(targets,y[4:]):raise ValueError("Forecast target dates changed")
        def save(model,w,seed,forecast):
            score=metrics(forecast,targets,q,m[4:],lat)
            duration=event_duration_diagnostics(forecast,targets,threshold,lat)
            rows.append({"gcm":gcm,"year":year,"scenario":scenario,
                         "lead_days":5,"common_target_days":87,
                         "model":model,"weight_id":w if seed is not None else "",
                         "seed":seed if seed is not None else "",
                         "teacher_forcing_after_origin":False,
                         "source_sha256":bycase[(year,scenario)],**score,**duration})
        save("Persistence",None,None,lead5_origin[:,0])
        for w in (0,3):
            for seed in (11,22,33):
                if gcm=="AWI":
                    check=recursive_predict(frozen,w,seed,lead1_origin,1)
                    forecast=recursive_predict(frozen,w,seed,lead5_origin,5)
                else:
                    predictor=bcc_predict if gcm=="BCC" else cams_predict
                    check=predictor(frozen,"fno",w,seed,lead1_origin)[:,0]
                    state=lead5_origin.astype(np.float32).copy()
                    for _ in range(5):
                        state=predictor(frozen,"fno",w,seed,state)
                        if state.shape!=(87,1,*shape) or not np.isfinite(state).all():
                            raise ValueError("Invalid original frozen FNO recursive output")
                    forecast=state[:,0]
                source=np.asarray(archived[(w,seed)])[4:]
                if check.shape!=source.shape:
                    raise ValueError("Frozen 1day source replay shape mismatch")
                diff=float(np.max(np.abs(check.astype(float)-source.astype(float))))
                one_step_diffs.append(diff)
                if diff>0.001:raise ValueError("One-day archived original source replay failed 1mK gate")
                save("FNO 1x" if w==0 else "FNO 4x",w,seed,forecast)
    if len(rows)!=28 or len(one_step_diffs)!=24 or set(bycase)!=CASES:
        raise ValueError("Full 28-row source GCM case/arm inventory required")
    summary=[]
    fields=[k for k in rows[0] if (k.startswith("true_") or k.startswith("forecast_")
           or k.startswith("true_margin_") or k in ("recall","fpr","rmse_K")) and k not in (
           "true_event_total_weighted_days","true_weighted_event_runs","forecast_weighted_event_runs")]
    for model in ("Persistence","FNO 1x","FNO 4x"):
        cases=[]
        for year,scenario in sorted(CASES):
            group=[v for v in rows if v["year"]==year and v["scenario"]==scenario and v["model"]==model]
            if len(group)!=(1 if model=="Persistence" else 3):
                raise ValueError("Original frozen seed set incomplete")
            cases.append({k:float(np.mean([r[k] for r in group])) for k in fields})
        summary.append({"gcm":gcm,"model":model,"lead_days":5,
                        "correlated_conditions":4,"independent_GCM_count":1,
                        **{k:float(np.mean([case[k] for case in cases])) for k in fields}})
    output=Path(output_dir)
    if output.exists():raise FileExistsError("Audit output must not overwrite")
    output.mkdir(parents=True)
    def emit(name,data):
        with (output/name).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]))
            writer.writeheader();writer.writerows(data)
    emit("lead5_28_original_condition_arm_event_runs.csv",rows)
    emit("lead5_three_model_event_duration_summary.csv",summary)
    result={
      "status":STATUS,"GCM":gcm,"independent_GCM_count":1,
      "four_correlated_future_conditions":4,"source_exporter_run_id":RUNS[gcm],
      "source_NPZ_SHA256":{f"{year}_{s}":v for (year,s),v in sorted(bycase.items())},
      "historical_source_SHA256":digest(historical),
      "full_28_rows":True,"one_step_original_archive_replay_checks":24,
      "maximum_one_step_replay_difference_K":max(one_step_diffs),
      "lead_days":5,"same_target_days":87,
      "event_minimum_consecutive_days":3,
      "run_window_censored_at_June6_and_August31":True,
      "truth_run_matching_uses_event_interior_only":True,
      "threshold_distance_bins_original_Historical_P95_K":["(0,1]","(1,2]","(2,infinity)","[-1,0]"],
      "future_training_or_recalibration":False,"teacher_forcing":False,
      "causal_mechanism_identified":False,"joint_3GCM_duration_mechanism_verified":False,
      "original_strict_source_equivalence_84row_pass":False,
      "original_strict_source_equivalence_matches":81
    }
    (output/"lead5_event_duration_provenance.json").write_text(json.dumps(result,indent=2)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--gcm",choices=list(RUNS),required=True)
    for k in ("historical","arm-dir","source-dir","output-dir"):
        p.add_argument("--"+k,required=True)
    p.add_argument("--metadata")
    a=p.parse_args()
    print(json.dumps(generate(a.gcm,a.historical,a.metadata,a.arm_dir,a.source_dir,a.output_dir),indent=2))
