"""v5.71 BCC/CAMS frozen-original autoregressive FNO, 1/3/5-day leads.

One GCM per invocation; four year×SSP conditions, 87 common target days.
Original Historical checkpoint SHA and one-step source-replay checks required.
Produces exploratory results only; 3-GCM joint conclusion requires BOTH jobs
and an independent AWI+original Persistence numerical integration.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.analyze_cmip6_v569_multilead_persistence_reference import metrics,digest
from scripts.evaluate_cmip6_bcc_v54_frozen_ssp import inspect_frozen_sources
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen
from scripts.evaluate_cmip6_v523_bcc_contiguous_summer import predict as bcc_predict
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import fixed_prediction as cams_predict

RUNS={"BCC":46737630758,"CAMS":46744129159}
CASES={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
LEADS=(1,3,5)
SEEDS=(11,22,33)
WEIGHTS=(0,3)
STATUS="v571_ORIGINAL_FROZEN_BCC_OR_CAMS_4CASE_1_3_5_EXPLORATORY_NOT_FULL_3GCM"

def run(gcm,historical,metadata,arm_dir,source_dir,output_dir):
    if gcm not in RUNS:raise ValueError("Source GCM must be BCC or CAMS")
    frozen=(inspect_frozen_sources(historical,arm_dir) if gcm=="BCC"
            else inspect_frozen(historical,metadata,arm_dir))
    if len(frozen["checkpoints"])!=18:
        raise ValueError("Missing original 18 model checkpoints")
    import torch
    torch.set_num_threads(1)
    original_predict=bcc_predict if gcm=="BCC" else cams_predict
    expected_shape=(23,23) if gcm=="BCC" else tuple(frozen["shape"])
    if len(expected_shape)!=2:raise ValueError("Invalid source native geometry")
    archived_sha=(frozen["checkpoint_sha_by_model"] if gcm=="BCC" else
                  {f"{k[0]}_weight{k[1]}_seed{k[2]}":v["sha256"]
                   for k,v in frozen["checkpoints"].items()})
    source_dir=Path(source_dir)
    glob=(f"BCC_*_original_daily_TAS.npz" if gcm=="BCC"
          else "CAMS_*_original_native_daily_TAS.npz")
    files=sorted(source_dir.glob(glob))
    if len(files)!=4:raise ValueError("Four original year/scenario archives required")
    rows=[];source_sha={};replay_max=0.
    for path in files:
        split=path.stem.split("_")
        y,ssp=int(split[1]),split[2]
        if (y,ssp) not in CASES or (y,ssp) in source_sha:
            raise ValueError("Unexpected or duplicated future condition")
        source_sha[(y,ssp)]=digest(path)
        with np.load(path,allow_pickle=False) as z:
            x=np.asarray(z["persistence_TAS_K"])
            ref=np.asarray(z["reference_TAS_K"])
            months=np.asarray(z["target_month"])
            p95=np.asarray(z["historical_monthly_p95_K"])
            lat=np.asarray(z["native_latitude_degrees"])
            if (x.shape!=(91,*expected_shape) or ref.shape!=x.shape or
                p95.shape!=(12,*expected_shape) or lat.shape!=(expected_shape[0],)):
                raise ValueError("Original native TAS geometry mismatch")
            if not np.array_equal(x[1:],ref[:-1]):
                raise ValueError("Original daily TAS source-target lag broken")
            if not np.array_equal(months,np.array([6]*29+[7]*31+[8]*31)):
                raise ValueError("Original source calendar target sequence changed")
            original={(w,s):np.asarray(z[f"fno_weight_{w}_seed_{s}_TAS_K"]).copy()
                      for w in WEIGHTS for s in SEEDS}
        seq=np.concatenate((x[:1],ref),axis=0)
        target=seq[5:];target_months=months[4:]
        if len(target)!=87 or not np.array_equal(target,ref[4:]):
            raise ValueError("87 target days source index mismatch")
        for h in LEADS:
            origin=seq[5-h:92-h,None]
            if origin.shape!=(87,1,*expected_shape):
                raise ValueError("Horizon source origin not aligned")
            base=metrics(origin[:,0],target,p95,target_months,lat)
            rows.append({"gcm":gcm,"year":y,"scenario":ssp,"lead_days":h,
                         "model":"Persistence","weight_id":"","seed":"",
                         "common_target_days":87,"teacher_forcing_after_origin":False,
                         "one_step_replay_max_diff_K":"",
                         "source_exporter_run":RUNS[gcm],
                         "source_npz_sha256":source_sha[(y,ssp)],**base})
            for w in WEIGHTS:
                for seed in SEEDS:
                    state=np.asarray(origin,dtype=np.float32).copy()
                    for _ in range(h):
                        state=original_predict(frozen,"fno",w,seed,state)
                        if state.shape!=(87,1,*expected_shape) or not np.isfinite(state).all():
                            raise ValueError("NaN or incorrect frozen multi-step forecast geometry")
                    forecast=state[:,0]
                    replay=""
                    if h==1:
                        diff=float(np.max(np.abs(
                            forecast.astype(np.float64)-original[(w,seed)][4:].astype(np.float64))))
                        replay_max=max(replay_max,diff)
                        if diff>1e-3:
                            raise ValueError("One-step original source forecasts differ by >0.001 K")
                        replay=diff
                    q=metrics(forecast,target,p95,target_months,lat)
                    rows.append({"gcm":gcm,"year":y,"scenario":ssp,"lead_days":h,
                                 "model":"FNO 1x" if w==0 else "FNO 4x",
                                 "weight_id":w,"seed":seed,
                                 "common_target_days":87,"teacher_forcing_after_origin":False,
                                 "one_step_replay_max_diff_K":replay,
                                 "source_exporter_run":RUNS[gcm],
                                 "source_npz_sha256":source_sha[(y,ssp)],**q})
    if len(rows)!=84 or set(source_sha)!=CASES:
        raise ValueError("Full 4case×3h×7arm grid required")
    means=[]
    measure=("recall","fpr","rmse_K","mae_K","bias_K")
    for h in LEADS:
        for model in ("Persistence","FNO 1x","FNO 4x"):
            blocks=[]
            for y,ssp in sorted(CASES):
                group=[a for a in rows if a["year"]==y and a["scenario"]==ssp
                       and a["lead_days"]==h and a["model"]==model]
                if len(group)!=(1 if model=="Persistence" else 3):
                    raise ValueError("Missing condition or seed")
                blocks.append({m:float(np.mean([z[m] for z in group])) for m in measure})
            means.append({"gcm":gcm,"independent_GCM_count":1,
                          "lead_days":h,"model":model,
                          "correlated_conditions":4,
                          **{"mean_"+m:float(np.mean([d[m] for d in blocks])) for m in measure}})
    out=Path(output_dir)
    if out.exists():raise FileExistsError("Refuse to overwrite source evidence")
    out.mkdir(parents=True)
    def export(name,data):
        with (out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]))
            w.writeheader();w.writerows(data)
    export("four_case_87day_autoregressive_fno_and_persistence_84rows.csv",rows)
    export("four_case_87day_descriptive_means.csv",means)
    doc={"status":STATUS,"gcm":gcm,"source_exporter_run_id":RUNS[gcm],
         "source_sha256_by_case":{f"{y}_{ssp}":v for (y,ssp),v in sorted(source_sha.items())},
         "historical_file_sha256":digest(historical),
         "frozen_checkpoint_sha256":archived_sha,
         "full_four_cases":True,"lead_days":list(LEADS),"common_target_days":87,
         "total_rows":84,"FNO_rows":72,"Persistence_rows":12,
         "one_step_replay_checks":24,"max_one_step_K_difference":replay_max,
         "teacher_forcing_after_origin":False,"future_training_or_calibration":False,
         "three_GCM_multilead_FNO_joint_audit_completed":False,
         "independent_GCM_count":1,"original_84row_exact_source_equivalence":False,
         "original_84row_matched_records":81,"uncertainty_CI_claimed":False}
    (out/"source_locked_recursive_fno_manifest.json").write_text(json.dumps(doc,indent=2)+"\n")
    return doc

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--gcm",choices=tuple(RUNS),required=True)
    for k in ("historical","arm-dir","source-dir","output-dir"):
        p.add_argument("--"+k,required=True)
    p.add_argument("--metadata")
    a=p.parse_args()
    if a.gcm=="CAMS" and not a.metadata:raise ValueError("CAMS Historical metadata required")
    print(json.dumps(run(a.gcm,a.historical,a.metadata,a.arm_dir,a.source_dir,a.output_dir),indent=2))
