"""v5.74 AWI original-frozen lead-5 daily TAS error mechanism DIAGNOSTICS.

Four AWI 2040/2050×SSP245/585 conditions, all three seeds for 1x,4x,
and matched Persistence on a shared 87-day target window. Historical-only
frozen model and source-sha gates; no teacher forcing. Hypotheses, not
causal attribution. Other GCMs NOT covered by this single-source pilot.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v529_awi_2040_contiguous_holdout import verified_frozen
from scripts.run_cmip6_v569_awi_recursive_fno_pilot import recursive_predict,hash_file
from scripts.analyze_cmip6_v569_multilead_persistence_reference import metrics,qualified

STATUS="v574_AWI_LEAD5_DAILY_TAS_ERROR_DECOMPOSITION_EXPLORATORY_ONE_GCM"
CASES={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
SEEDS=(11,22,33)
WEIGHTS=(0,3)
LEAD=5

def diagnostics(pred,true,p95,months,latitude):
    """Summaries of *daily temperatures*, alongside retrospective event masks."""
    if pred.shape!=true.shape or pred.ndim!=3 or len(pred)!=87:
        raise ValueError("Expected common native [87, latitude, longitude] TAS")
    threshold=p95[months.astype(int)-1]
    if not (np.isfinite(pred).all() and np.isfinite(true).all() and
            np.isfinite(threshold).all()):
        raise ValueError("Nonfinite native source TAS")
    err=pred.astype(np.float64)-true.astype(np.float64)
    hot=true>threshold
    near=np.abs(true-threshold)<=1.
    missed=hot & (pred<=threshold)
    falsehot=(~hot) & (pred>threshold)
    truth_event=qualified(hot)
    pred_event=qualified(pred>threshold)
    weights=np.cos(np.deg2rad(np.asarray(latitude,dtype=np.float64)))[None,:,None]
    def weighted_fraction(mask,domain=None):
        if domain is None:domain=np.ones_like(mask,dtype=bool)
        denominator=float(np.sum(weights*domain))
        if denominator<=0:return None
        return float(np.sum(weights*(mask & domain))/denominator)
    def weighted_error(domain):
        if not np.any(domain):return None
        # area weights account for same-pixel latitude in target climate grid
        return float(np.sum(weights*err*domain)/np.sum(weights*domain))
    # Temperature temporal variability, averaged across pixels, distinct
    # from spatial dispersion or the probability of detecting heat events.
    temporal_ref_std=float(np.mean(np.std(true.astype(float),axis=0)))
    temporal_pred_std=float(np.mean(np.std(pred.astype(float),axis=0)))
    return {
        "mean_temperature_bias_K":weighted_error(np.ones_like(hot,dtype=bool)),
        "mean_bias_when_reference_daily_above_P95_K":weighted_error(hot),
        "mean_bias_when_reference_daily_below_P95_K":weighted_error(~hot),
        "mean_bias_within_1K_of_reference_P95_K":weighted_error(near),
        "reference_daily_exceedance_area_fraction":weighted_fraction(hot),
        "forecast_daily_exceedance_area_fraction":weighted_fraction(pred>threshold),
        "reference_near_P95_1K_fraction":weighted_fraction(near),
        "daily_P95_missed_fraction_of_true_hot_area":weighted_fraction(missed,hot),
        "daily_P95_false_hot_fraction_of_true_not_hot_area":weighted_fraction(falsehot,~hot),
        "qualified_event_Recall":weighted_fraction(pred_event,truth_event),
        "qualified_event_FPR":weighted_fraction(pred_event,~truth_event),
        "mean_native_pixel_temporal_std_reference_K":temporal_ref_std,
        "mean_native_pixel_temporal_std_forecast_K":temporal_pred_std,
        "forecast_to_reference_temporal_std_ratio":
            temporal_pred_std/temporal_ref_std if temporal_ref_std>0 else None,
    }

def run(historical,arm_dir,source_dir,outdir):
    frozen=verified_frozen(historical,arm_dir)
    if len(frozen["models"])!=18 or len(frozen["checkpoint_sha256_by_arm"])!=18:
        raise ValueError("Original AWI checkpoint inventory incomplete")
    import torch
    torch.set_num_threads(1)
    files=sorted(Path(source_dir).glob("AWI_*_original_native_daily_TAS.npz"))
    if len(files)!=4:raise ValueError("Require all four original AWI conditions")
    rows=[];sha_by_case={};one_step_differences=[]
    output=Path(outdir)
    if output.exists():raise FileExistsError("Cannot overwrite an audited source output")
    # Compute all four cases completely BEFORE creating any output.
    for path in files:
        parts=path.stem.split("_")
        year,ssp=int(parts[1]),parts[2]
        if (year,ssp) not in CASES or (year,ssp) in sha_by_case:
            raise ValueError("Unregistered future case identity")
        sha_by_case[(year,ssp)]=hash_file(path)
        with np.load(path,allow_pickle=False) as z:
            x=np.asarray(z["persistence_TAS_K"])
            y=np.asarray(z["reference_TAS_K"])
            months=np.asarray(z["target_month"])
            p95=np.asarray(z["historical_monthly_p95_K"])
            lat=np.asarray(z["native_latitude_degrees"])
            saved={(w,seed):np.asarray(z[f"fno_weight_{w}_seed_{seed}_TAS_K"]).copy()
                   for w in WEIGHTS for seed in SEEDS}
        if x.shape!=y.shape or x.shape!=(91,26,27) or p95.shape!=(12,26,27):
            raise ValueError("Source geometry or number of native days wrong")
        if not np.array_equal(x[1:],y[:-1]):
            raise ValueError("One-native-day source lag broken")
        if not np.array_equal(months,np.array([6]*29+[7]*31+[8]*31)):
            raise ValueError("Source original month labels invalid")
        series=np.concatenate((x[:1],y),axis=0)
        truth=series[5:]
        origin=series[0:87,None]  # target June 6 -> source June 1 (h=5)
        one_day_origin=series[4:91,None] # targets June 6..Aug31
        target_months=months[4:]
        if not np.array_equal(truth,y[4:]) or len(origin)!=87:
            raise ValueError("Forecast source/target day alignment invalid")
        def record(model,weight,seed,pred):
            m=metrics(pred,truth,p95,target_months,lat)
            d=diagnostics(pred,truth,p95,target_months,lat)
            return {"gcm":"AWI","year":year,"scenario":ssp,
                    "lead_days":LEAD,"common_target_days":87,
                    "model":model,"original_weight_id":weight if seed else "",
                    "seed":seed if seed else "",
                    "teacher_forcing_after_origin":False,
                    "source_sha256":sha_by_case[(year,ssp)],**m,**d}
        rows.append(record("Persistence",None,None,origin[:,0]))
        for w in WEIGHTS:
            for seed in SEEDS:
                # One-step replay is explicitly independently checked even
                # though this experiment reports only genuine 5-day rollout.
                one=recursive_predict(frozen,w,seed,one_day_origin,1)
                delta=float(np.max(np.abs(one.astype(float)-saved[(w,seed)][4:].astype(float))))
                one_step_differences.append(delta)
                if delta>0.001:
                    raise ValueError("Frozen one-day original source replay >0.001 K")
                pred=recursive_predict(frozen,w,seed,origin,LEAD)
                rows.append(record("FNO 1x" if w==0 else "FNO 4x",w,seed,pred))
    if len(rows)!=28 or set(sha_by_case)!=CASES or len(one_step_differences)!=24:
        raise ValueError("Missing lead5 AWI source case or seed")
    summary=[]
    for model in ("Persistence","FNO 1x","FNO 4x"):
        cases=[]
        for y,ssp in sorted(CASES):
            rs=[z for z in rows if z["year"]==y and z["scenario"]==ssp and z["model"]==model]
            if len(rs)!=(1 if model=="Persistence" else 3):
                raise ValueError("Incomplete seed cohort")
            fields=[k for k in rows[0] if k.endswith("_K") or
                    k in ("qualified_event_Recall","qualified_event_FPR",
                           "daily_P95_missed_fraction_of_true_hot_area",
                           "daily_P95_false_hot_fraction_of_true_not_hot_area",
                           "forecast_to_reference_temporal_std_ratio",
                           "reference_daily_exceedance_area_fraction",
                           "forecast_daily_exceedance_area_fraction")]
            cases.append({k:float(np.mean([z[k] for z in rs])) for k in fields})
        summary.append({"gcm":"AWI","lead_days":5,"model":model,
                        "correlated_cases":4,"independent_GCM_count":1,
                        **{k:float(np.mean([z[k] for z in cases])) for k in fields}})
    output.mkdir(parents=True)
    def emit(path,data):
        with (output/path).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]))
            writer.writeheader();writer.writerows(data)
    emit("AWI_lead5_original_native_daily_mechanism_28rows.csv",rows)
    emit("AWI_lead5_mechanism_3model_descriptive_means.csv",summary)
    manifest={
        "status":STATUS,"independent_GCM_count":1,"cases":4,
        "FNO_original_frozen_weight_seed_arms":6,
        "one_step_archive_replay_checks":24,
        "maximum_one_step_archive_replay_difference_K":max(one_step_differences),
        "lead_days":5,"native_target_days":87,
        "source_npz_sha_by_case":{f"{y}_{s}":v for (y,s),v in sorted(sha_by_case.items())},
        "historical_npz_sha256":hash_file(historical),
        "frozen_checkpoint_shas":{str(k):v for k,v in frozen["checkpoint_sha256_by_arm"].items()},
        "source_exporter_run":46744129282,
        "no_teacher_forcing":True,"retraining_or_future_calibration":False,
        "causal_mechanism_established":False,
        "three_GCM_mechanism_completed":False,
        "historical_cross_version_exact_84_equivalence":False,
        "historical_cross_version_matches":81,
        "daily_original_multistep_forecast_tensors_exported":False,
        "note":"One GCM AWI descriptive daily heat-event threshold and bias diagnostics. No causal attribution."
    }
    (output/"AWI_lead5_native_daily_mechanism_provenance.json").write_text(json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    return manifest

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    for n in ("historical","arm-dir","source-dir","output-dir"):
        ap.add_argument("--"+n,required=True)
    a=ap.parse_args()
    print(json.dumps(run(a.historical,a.arm_dir,a.source_dir,a.output_dir),indent=2))
