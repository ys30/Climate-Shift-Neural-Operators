"""v5.70 AWI all four source conditions: true 1/3/5-day frozen FNO rollout.

Evaluation covers AWI 2040/2050 x SSP245/SSP585, 1x/4x, three
original seeds, all same 87 forecast targets June 6-Aug 31. It
does NOT establish multi-GCM FNO results (independent GCM n=1).
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v529_awi_2040_contiguous_holdout import verified_frozen
from scripts.run_cmip6_v569_awi_recursive_fno_pilot import recursive_predict,hash_file
from scripts.analyze_cmip6_v569_multilead_persistence_reference import metrics

STATUS="v570_AWI_4_CONDITIONS_ORIGINAL_FROZEN_RECURSIVE_1_3_5_EXPLORATORY"
CONDITIONS={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
LEADS=(1,3,5)
ARM_IDS=(0,3)
SEEDS=(11,22,33)
SOURCE_EXPORT_RUN=46744129282
ORIGINAL_MATCHING_84=81

def evaluate(historical,arm_dir,source_dir,output_dir):
    frozen=verified_frozen(historical,arm_dir)
    if len(frozen["models"])!=18 or len(frozen["checkpoint_sha256_by_arm"])!=18:
        raise ValueError("All 18 original AWI frozen checkpoint SHAs required")
    import torch
    torch.set_num_threads(1)
    source_dir=Path(source_dir)
    paths=sorted(source_dir.glob("AWI_*_original_native_daily_TAS.npz"))
    if len(paths)!=4:raise ValueError("Four source cases required; no partial conclusions")
    rows=[];source_hashes={};max_replay_diff=0.
    for path in paths:
        parts=path.stem.split("_")
        if len(parts)<5 or parts[0]!="AWI":
            raise ValueError("Unexpected AWI source name")
        year,scenario=int(parts[1]),parts[2]
        if (year,scenario) not in CONDITIONS or (year,scenario) in source_hashes:
            raise ValueError("Unexpected or repeated AWI future condition")
        source_hashes[(year,scenario)]=hash_file(path)
        with np.load(path,allow_pickle=False) as z:
            x=np.asarray(z["persistence_TAS_K"])
            y=np.asarray(z["reference_TAS_K"])
            months=np.asarray(z["target_month"])
            lat=np.asarray(z["native_latitude_degrees"])
            p95=np.asarray(z["historical_monthly_p95_K"])
            if x.shape!=(91,26,27) or y.shape!=x.shape or p95.shape!=(12,26,27):
                raise ValueError("Expected original AWI native source 91x26x27")
            if not np.array_equal(x[1:],y[:-1]):
                raise ValueError("Original source TAS lag identity failed")
            if not np.array_equal(months,np.array([6]*29+[7]*31+[8]*31)):
                raise ValueError("Unexpected source/target month sequence")
            original={}
            for weight in ARM_IDS:
                for seed in SEEDS:
                    key=f"fno_weight_{weight}_seed_{seed}_TAS_K"
                    original[(weight,seed)]=np.asarray(z[key]).copy()
        sequence=np.concatenate((x[:1],y),axis=0)
        target=sequence[5:]
        target_months=months[4:]
        if len(target)!=87 or not np.array_equal(target,y[4:]):
            raise ValueError("Common target day alignment changed")
        for lead in LEADS:
            origin=sequence[5-lead:92-lead,None]
            if origin.shape!=(87,1,26,27):
                raise ValueError("Common lead origin unavailable")
            baseline=metrics(origin[:,0],target,p95,target_months,lat)
            rows.append({"gcm":"AWI","year":year,"scenario":scenario,
                         "lead_days":lead,"model":"Persistence","weight_id":"",
                         "seed":"","source_exporter_run":SOURCE_EXPORT_RUN,
                         "source_sha256":source_hashes[(year,scenario)],
                         "common_target_days":87,
                         "teacher_forcing_after_origin":False,
                         "one_step_replay_max_diff_K":"","one_step_replay_pixels_le_1e-5_K":"",
                         **baseline})
            for weight in ARM_IDS:
                for seed in SEEDS:
                    prediction=recursive_predict(frozen,weight,seed,origin,lead)
                    err="";close=""
                    if lead==1:
                        expected=original[(weight,seed)][4:]
                        if prediction.shape!=expected.shape:
                            raise ValueError("Original FNO one-day checkpoint output shape changed")
                        dif=np.abs(prediction.astype(np.float64)-expected.astype(np.float64))
                        err=float(np.max(dif));close=int(np.count_nonzero(dif<=1e-5))
                        max_replay_diff=max(max_replay_diff,err)
                        if err>1e-3:
                            raise ValueError("Original one-day prediction diverged beyond 0.001 K; stop")
                    q=metrics(prediction,target,p95,target_months,lat)
                    rows.append({"gcm":"AWI","year":year,"scenario":scenario,
                                 "lead_days":lead,"model":"FNO 1x" if weight==0 else "FNO 4x",
                                 "weight_id":weight,"seed":seed,
                                 "source_exporter_run":SOURCE_EXPORT_RUN,
                                 "source_sha256":source_hashes[(year,scenario)],
                                 "common_target_days":87,
                                 "teacher_forcing_after_origin":False,
                                 "one_step_replay_max_diff_K":err,
                                 "one_step_replay_pixels_le_1e-5_K":close,
                                 **q})
    if set(source_hashes)!=CONDITIONS or len(rows)!=84:
        raise ValueError("Missing original four cases or complete 84-row combined baseline/FNO grid")

    means=[];contrasts=[]
    metrics_names=("recall","fpr","rmse_K","mae_K","bias_K")
    for lead in LEADS:
        bymodel={}
        for model in ("Persistence","FNO 1x","FNO 4x"):
            cases=[]
            for year,scenario in sorted(CONDITIONS):
                vals=[r for r in rows if r["year"]==year and r["scenario"]==scenario
                      and r["lead_days"]==lead and r["model"]==model]
                if len(vals)!=(1 if model=="Persistence" else 3):
                    raise ValueError("Missing condition-matched source seed rates")
                cases.append({name:float(np.mean([v[name] for v in vals])) for name in metrics_names})
            bymodel[model]={name:float(np.mean([v[name] for v in cases])) for name in metrics_names}
            means.append({"gcm":"AWI","independent_GCMs":1,"lead_days":lead,
                          "model":model,"correlated_conditions":4,
                          "seeds_per_FNO_condition":3 if model!="Persistence" else 0,
                          **{"mean_"+k:bymodel[model][k] for k in metrics_names}})
        for model in ("FNO 1x","FNO 4x"):
            contrasts.append({"gcm":"AWI","lead_days":lead,"model":model,
                  **{"FNO_minus_Persistence_"+name+"_pp" if name in ("recall","fpr")
                     else "FNO_minus_Persistence_"+name:
                    (100. if name in ("recall","fpr") else 1.)*
                      (bymodel[model][name]-bymodel["Persistence"][name])
                    for name in metrics_names}})
    if len(means)!=9 or len(contrasts)!=6:
        raise ValueError("Source-level GCM summary missing")
    dest=Path(output_dir)
    if dest.exists():raise FileExistsError("Never overwrite audit results")
    dest.mkdir(parents=True)
    def write(file,records):
        with (dest/file).open("w",newline="") as fd:
            writer=csv.DictWriter(fd,fieldnames=list(records[0]))
            writer.writeheader();writer.writerows(records)
    write("awi_four_cases_1_3_5_recursive_fno_and_persistence_84rows.csv",rows)
    write("awi_four_cases_1_3_5_descriptive_GCM_means.csv",means)
    write("awi_four_cases_1_3_5_FNO_minus_Persistence.csv",contrasts)
    manifest={
        "status":STATUS,"independent_GCM_count":1,
        "source_conditions":4,"source_conditions_verified":
            [f"{year}_{s}" for year,s in sorted(CONDITIONS)],
        "source_exporter_run_id":SOURCE_EXPORT_RUN,
        "source_npz_sha256_by_case":
            {f"{year}_{s}":x for (year,s),x in sorted(source_hashes.items())},
        "rebuilt_historical_source_sha256":hash_file(historical),
        "historical_checkpoint_sha_by_arm":
            {str(k):v for k,v in frozen["checkpoint_sha256_by_arm"].items()},
        "lead_days":list(LEADS),"common_target_days":87,
        "combined_source_rows":84,"FNO_source_rows":72,"Persistence_source_rows":12,
        "original_fno_one_step_archive_comparisons":24,
        "maximum_one_step_archive_replay_difference_K":max_replay_diff,
        "teacher_forcing_after_origin":False,
        "future_SSP_training_or_calibration":False,
        "fully_verified_three_GCM_recursive_FNO":False,
        "original_cross_version_84row_equivalence_pass":False,
        "original_84row_strict_matched":ORIGINAL_MATCHING_84,
        "inferential_CIs_computed":False,
        "interpretation":"AWI-only four correlated future conditions, frozen original FNO and Persistence; three climate-model sources not yet completed."
    }
    (dest/"awi_four_conditions_multilead_manifest.json").write_text(json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    return manifest

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    for arg in ("historical","arm-dir","source-dir","output-dir"):
        ap.add_argument("--"+arg,required=True)
    a=ap.parse_args()
    print(json.dumps(evaluate(a.historical,a.arm_dir,a.source_dir,a.output_dir),indent=2))
