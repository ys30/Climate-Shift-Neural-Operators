"""v5.75 BCC/CAMS original-frozen true lead-5 daily heat-error diagnostics.

Repeatedly applies each original 1-step FNO to its OWN intermediate
outputs, never later reference data. Source-gated single-GCM job per run.
Same measures and 87-target-day window as v574 AWI pilot.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.analyze_cmip6_v574_awi_daily_error_mechanisms import diagnostics
from scripts.analyze_cmip6_v569_multilead_persistence_reference import metrics,digest
from scripts.evaluate_cmip6_bcc_v54_frozen_ssp import inspect_frozen_sources
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen
from scripts.evaluate_cmip6_v523_bcc_contiguous_summer import predict as bcc_predict
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import fixed_prediction as cams_predict

RUNS={"BCC":46737630758,"CAMS":46744129159}
CASES={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
SEEDS=(11,22,33)
WEIGHTS=(0,3)
STATUS="v575_BCC_CAMS_SEPARATE_ORIGINAL_FROZEN_LEAD5_DAILY_ERROR_MECHANISM_NOT_CAUSAL"

def run(gcm,historical,metadata,arm_dir,source_dir,outdir):
    if gcm not in RUNS:raise ValueError("Require BCC or CAMS original source")
    if gcm=="CAMS" and not metadata:raise ValueError("Require CAMS native Historical metadata")
    frozen=(inspect_frozen_sources(historical,arm_dir) if gcm=="BCC"
            else inspect_frozen(historical,metadata,arm_dir))
    if len(frozen["checkpoints"])!=18:raise ValueError("Original training checkpoint set incomplete")
    import torch
    torch.set_num_threads(1)
    predict=bcc_predict if gcm=="BCC" else cams_predict
    shape=(23,23) if gcm=="BCC" else tuple(frozen["shape"])
    pattern=("BCC_*_original_daily_TAS.npz" if gcm=="BCC"
             else "CAMS_*_original_native_daily_TAS.npz")
    files=sorted(Path(source_dir).glob(pattern))
    if len(files)!=4:raise ValueError("Require exactly four native GCM source windows")
    rows=[];source_hashes={};replay_diffs=[]
    for path in files:
        parts=path.stem.split("_")
        year,ssp=int(parts[1]),parts[2]
        if (year,ssp) not in CASES or (year,ssp) in source_hashes:
            raise ValueError("Invalid source year/scenario identity")
        source_hashes[(year,ssp)]=digest(path)
        with np.load(path,allow_pickle=False) as z:
            x=np.asarray(z["persistence_TAS_K"])
            y=np.asarray(z["reference_TAS_K"])
            months=np.asarray(z["target_month"])
            p95=np.asarray(z["historical_monthly_p95_K"])
            lat=np.asarray(z["native_latitude_degrees"])
            archive={(w,seed):np.asarray(z[f"fno_weight_{w}_seed_{seed}_TAS_K"]).copy()
                     for w in WEIGHTS for seed in SEEDS}
        if x.shape!=(91,*shape) or y.shape!=x.shape or p95.shape!=(12,*shape) or lat.shape!=(shape[0],):
            raise ValueError("Changed original daily native shape")
        if not np.array_equal(x[1:],y[:-1]):
            raise ValueError("Original daily source-target lag mismatch")
        if not np.array_equal(months,np.array([6]*29+[7]*31+[8]*31)):
            raise ValueError("Source target dates misaligned")
        series=np.concatenate((x[:1],y),axis=0)
        truth=series[5:]
        origin=series[:87,None]       # June 1...Aug26, five-day lead
        one_origin=series[4:91,None]  # June 5...Aug30, one-day archive replay
        m=months[4:]
        if not np.array_equal(truth,y[4:]) or len(truth)!=87:
            raise ValueError("Common target dates wrong")
        def record(name,weight,seed,forecast):
            a=metrics(forecast,truth,p95,m,lat)
            d=diagnostics(forecast,truth,p95,m,lat)
            return {"gcm":gcm,"year":year,"scenario":ssp,
                    "lead_days":5,"common_target_days":87,
                    "model":name,"original_weight_id":weight if seed else "",
                    "seed":seed if seed else "","source_sha256":source_hashes[(year,ssp)],
                    "teacher_forcing_after_origin":False,
                    **a,**d}
        rows.append(record("Persistence",None,None,origin[:,0]))
        for weight in WEIGHTS:
            for seed in SEEDS:
                # Original one-step reproduction gate at identical 87 days
                one=predict(frozen,"fno",weight,seed,one_origin)
                if one.shape!=(87,1,*shape):
                    raise ValueError("Original FNO one-day source geometry changed")
                diff=float(np.max(np.abs(one[:,0].astype(float)-archive[(weight,seed)][4:].astype(float))))
                replay_diffs.append(diff)
                if diff>0.001:
                    raise ValueError("Original FNO one-step source replay exceeded 1mK gate")
                state=np.asarray(origin,dtype=np.float32).copy()
                for _ in range(5):
                    state=predict(frozen,"fno",weight,seed,state)
                    if state.shape!=(87,1,*shape) or not np.isfinite(state).all():
                        raise ValueError("Recursive source FNO became invalid")
                rows.append(record("FNO 1x" if weight==0 else "FNO 4x",weight,seed,state[:,0]))
    if len(rows)!=28 or len(replay_diffs)!=24 or set(source_hashes)!=CASES:
        raise ValueError("Incomplete original four case by 7 arm lead-5 grid")
    model_summary=[]
    for model in ("Persistence","FNO 1x","FNO 4x"):
        cases=[]
        for year,ssp in sorted(CASES):
            group=[r for r in rows if r["year"]==year and r["scenario"]==ssp and r["model"]==model]
            if len(group)!=(1 if model=="Persistence" else 3):
                raise ValueError("Missing original model seed")
            fields=[k for k in rows[0] if k.endswith("_K") or
                k in ("qualified_event_Recall","qualified_event_FPR",
                      "daily_P95_missed_fraction_of_true_hot_area",
                      "daily_P95_false_hot_fraction_of_true_not_hot_area",
                      "forecast_to_reference_temporal_std_ratio",
                      "reference_daily_exceedance_area_fraction",
                      "forecast_daily_exceedance_area_fraction")]
            cases.append({k:float(np.mean([z[k] for z in group])) for k in fields})
        model_summary.append({"gcm":gcm,"lead_days":5,"model":model,"correlated_conditions":4,
                              "independent_GCM_count":1,
                              **{k:float(np.mean([d[k] for d in cases])) for k in fields}})
    out=Path(outdir)
    if out.exists():raise FileExistsError("Refuse to overwrite source evidence")
    out.mkdir(parents=True)
    def write(name,data):
        with (out/name).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]))
            writer.writeheader();writer.writerows(data)
    write("four_case_lead5_native_daily_error_diagnostics_28rows.csv",rows)
    write("lead5_3_model_descriptive_means.csv",model_summary)
    sha=(frozen["checkpoint_sha_by_model"] if gcm=="BCC" else
         {f"{m}_weight{w}_seed{s}":x["sha256"]
          for (m,w,s),x in frozen["checkpoints"].items()})
    manifest={
        "status":STATUS,"gcm":gcm,"independent_GCM_count":1,
        "source_export_run":RUNS[gcm],"source_npz_sha_by_case":
            {f"{year}_{ssp}":v for (year,ssp),v in sorted(source_hashes.items())},
        "historical_file_sha256":digest(historical),"original_frozen_checkpoint_sha":sha,
        "cases":4,"lead_days":5,"common_target_days":87,
        "original_frozen_FNO_seed_arms":6,"original_one_step_replay_checks":24,
        "maximum_one_step_original_forecast_difference_K":max(replay_diffs),
        "rows":28,"summary_rows":3,"no_teacher_forcing":True,
        "future_training_or_calibration":False,
        "causal_mechanism_established":False,"full_three_GCM_mechanism_audit_completed":False,
        "original_84row_source_equivalence_pass":False,
        "original_84row_strict_matched":81
    }
    (out/"lead5_daily_mechanism_source_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--gcm",choices=("BCC","CAMS"),required=True)
    for n in ("historical","arm-dir","source-dir","output-dir"):p.add_argument("--"+n,required=True)
    p.add_argument("--metadata")
    a=p.parse_args()
    print(json.dumps(run(a.gcm,a.historical,a.metadata,a.arm_dir,a.source_dir,a.output_dir),indent=2))
