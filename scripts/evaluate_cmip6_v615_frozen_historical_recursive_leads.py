"""E1 v6.15 original source-pinned frozen Historical FNO recursive lead1–5.

Loads ONLY immutable v6.13 GCM checkpoints (original SHA checked) trained on
Historical JJA 1980–2004. Re-reads source-authenticated ORIGINAL Historical
2005–2014 JJA and makes recursive forecasts from each June1–Aug26
initialization, exactly 87 launches per year and each lead 1–5.
Persistence and FNO share exact same origin and target for each lead.
Never train, select, calibrate, open SSP TAS or claim blind validation.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    refuse_future_and_verify,get_verified_summer,downsample_fields,GRID_TARGETS,
    WIDTH,MODES,DEPTH,BATCH_SIZE,SEED
)
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS
from scripts.analyze_cmip6_v614_v613_paired_year_uncertainty import PARENT_STATUS
STATUS="v615_SOURCE_LOCKED_FROZEN_HISTORICAL_JJA_RECURSIVE_LEAD1_TO_5_NOT_BLIND"
YEARS=tuple(range(2005,2015))
MAX_LEAD=5
LAUNCHES=87
PARENT_CI=47878039126
STAT_CI=47887213697

def check_sources(v603,v604,v611,v613,v614,ckpt_dir):
    src,times,known=refuse_future_and_verify(v603,v604,v611)
    if (v613.get("status")!=PARENT_STATUS
        or v613.get("all_70_original_full_Historical_JJA_years_used") is not True
        or v613.get("SSP_future_TAS_chunks_read")!=0
        or v613.get("blind_Historical_validation_claim") is not False
        or v614.get("status")!="v614_SOURCE_LOCKED_V613_HISTORICAL_PAIRED_YEAR_BOOTSTRAP_NOT_BLIND"
        or v614.get("original_CI_run_ID")!=PARENT_CI
        or v614.get("read_any_future_SSP_TAS") is not False
        or v614.get("trained_any_new_FNO") is not False):
        raise ValueError("Frozen source-only Historical results and checkpoints not verified")
    rec={r["GCM"]:r for r in v613["GCM_results"]}
    original_ckpt={}
    for g in GCMS:
        x=rec[g]
        if (x["train_daily_pairs"]!=2300 or x["validation_daily_pairs"]!=920
            or x["fixed_epochs"]!=2 or x["seed"]!=11 or
            x["future_SSP_target_read"] is not False):
            raise ValueError("Original model training/split differs from frozen contract")
        p=Path(ckpt_dir)/x["checkpoint_file"]
        if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=x["checkpoint_SHA256"]:
            raise ValueError("Immutable v6.13 original model checkpoint SHA changed")
        original_ckpt[g]=p
    return src,times,known,rec,original_ckpt

def build_frozen_model(g,path,original_record):
    import torch
    from climate_shift.models import FNO2d
    checkpoint=torch.load(path,map_location="cpu",weights_only=True)
    if (checkpoint["GCM"]!=g or checkpoint["seed"]!=SEED
        or checkpoint["train_years"]!=list(range(1980,2005))
        or checkpoint["validation_years"]!=list(YEARS)
        or checkpoint["coarse_shape"]!=list(GRID_TARGETS[g])
        or checkpoint["architecture"]!={"width":WIDTH,"modes":MODES,"depth":DEPTH}
        or checkpoint["fixed_epochs"]!=2
        or checkpoint["future_SSP_target_read"] is not False
        or checkpoint["normalization_1980_2004_input_train_only_mean_K"]!=original_record["train_only_mean_K"]
        or checkpoint["normalization_1980_2004_input_train_only_sd_K"]!=original_record["train_only_std_K"]):
        raise ValueError("Original saved FNO checkpoint provenance or frozen architecture mismatch")
    model=FNO2d(in_channels=1,out_channels=1,width=WIDTH,
                modes_y=MODES,modes_x=MODES,depth=DEPTH)
    model.load_state_dict(checkpoint["state_dict"],strict=True)
    model.eval()
    return model,float(original_record["train_only_mean_K"]),float(original_record["train_only_std_K"])

def predict_year(model,coarse93,center,scale,batch_size=BATCH_SIZE):
    """Return one annual score per lead, with 87 identical launch days at each lead.

    Only day indices 0..91 (June1..Aug31) belong in target.
    Never allow September1 or another year's June1 as a next-day target.
    """
    import torch
    if coarse93.ndim!=4 or coarse93.shape[0]!=93 or coarse93.shape[1]!=1:
        raise ValueError("Expected one original complete 93-day Historical JJA cohort")
    if batch_size<1:raise ValueError("Bad forecast batch size")
    with torch.no_grad():
        launch=coarse93[:LAUNCHES]
        x=(launch-center)/scale
        metric=[]
        for lead in range(1,MAX_LEAD+1):
            next_fields=[]
            for block in x.split(batch_size,dim=0):
                next_fields.append(block+model(block))
            x=torch.cat(next_fields,dim=0)
            prediction=x*scale+center
            target=coarse93[lead:lead+LAUNCHES]
            if target.shape!=prediction.shape or not torch.isfinite(prediction).all():
                raise ValueError("Frozen recursive FNO target/forecast mismatch")
            error=prediction-target
            baseline=launch-target
            metric.append({
                "lead_days":lead,"same_initial_day_count":LAUNCHES,
                "same_original_target_calendar_days":LAUNCHES,
                "recursive_no_teacher_forcing":True,
                "fno_RMSE_K":float(torch.sqrt(error.square().mean()).item()),
                "Persistence_RMSE_K":float(torch.sqrt(baseline.square().mean()).item()),
                "fno_MAE_K":float(error.abs().mean().item()),
                "Persistence_MAE_K":float(baseline.abs().mean().item())
            })
        return metric

def run(v603_path,v604_path,v611_path,v613_path,v614_path,checkpoint_dir,outdir):
    paths=[Path(p) for p in (v603_path,v604_path,v611_path,v613_path,v614_path)]
    v603,v604,v611,v613,v614=[json.loads(p.read_text()) for p in paths]
    if (v614.get("original_v613_results_SHA256")!=hashlib.sha256(paths[3].read_bytes()).hexdigest()
        or v613.get("source_v611_SHA256")!=hashlib.sha256(paths[2].read_bytes()).hexdigest()):
        raise ValueError("Immutable v6.11/v6.13/v6.14 source SHA chain changed")
    src,times,known,rec,ckpt=check_sources(v603,v604,v611,v613,v614,checkpoint_dir)
    if set(v614.get("original_v613_checkpoint_SHA256",{}))!=set(GCMS):
        raise ValueError("Original v6.14 frozen checkpoint evidence incomplete")
    for g in GCMS:
        if v614["original_v613_checkpoint_SHA256"][g]["original_SHA256"]!=rec[g]["checkpoint_SHA256"]:
            raise ValueError("Original v6.14 audit SHA differs from frozen checkpoint")
    import torch
    torch.set_num_threads(2)
    rows=[]
    source_identity={}
    for g in GCMS:
        model,center,scale=build_frozen_model(g,ckpt[g],rec[g])
        source_identity[g]={}
        for yr in YEARS:
            native,sha=get_verified_summer(g,yr,src[g],times[g]["experiments"]["historical"],known[(g,yr)])
            coarse=downsample_fields(native,GRID_TARGETS[g])
            del native
            per_lead=predict_year(model,coarse,center,scale)
            source_identity[g][str(yr)]=sha
            for score in per_lead:
                rows.append({
                    "GCM":g,"Historical_year":yr,
                    "original_native_grid":known[(g,yr)]["native_grid"],
                    "coarse_training_grid":list(GRID_TARGETS[g]),
                    "checkpoints_frozen":True,"SSP_target_values_opened":False,
                    **score})
            del coarse
    if len(rows)!=100:
        raise ValueError("Expected exactly two new GCMs x ten Historical years x five lead days")
    out=Path(outdir)
    if out.exists():raise FileExistsError("Never overwrite original frozen forecasts")
    out.mkdir(parents=True)
    result={
        "status":STATUS,"original_frozen_model_CI":PARENT_CI,
        "original_source_Historical_statistics_CI":STAT_CI,
        "models_trained_in_this_run":False,
        "checkpoints_locked_to_v613_SHA256":{
            g:rec[g]["checkpoint_SHA256"] for g in GCMS
        },
        "Historical_years":list(YEARS),"lead_days":[1,2,3,4,5],
        "same_launches_per_GCM_year_per_lead":LAUNCHES,
        "common_same_year_initialization_dates":"June 01-Aug 26 (87 starts)",
        "target_dates":"June 02-Aug 31 for lead5; never September 1",
        "original_raw_Historical_chunks_SHA_by_GCM_year":source_identity,
        "source_v613_results_SHA256":hashlib.sha256(paths[3].read_bytes()).hexdigest(),
        "source_v614_stats_SHA256":hashlib.sha256(paths[4].read_bytes()).hexdigest(),
        "source_v611_QC_SHA256":hashlib.sha256(paths[2].read_bytes()).hexdigest(),
        "fixed_frozen_recursive_no_teacher_forcing":True,
        "same_grid_same_target_FNO_vs_Persistence":True,
        "prior_Historical_validation_data_inspected":True,
        "independent_blind_Historical_validation":False,
        "SSP_future_TAS_chunks_read":0,
        "future_SSP_skill_claim":False,
        "all_rows":rows
    }
    (out/"v615_two_GCM_Historical_frozen_recursive_lead1_5_100_yearlead_metrics.json").write_text(
        json.dumps(result,indent=2,allow_nan=False)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603-source","v604-source","v611-source","v613-source","v614-source",
              "v613-checkpoint-dir","output-dir"):
        p.add_argument("--"+k,required=True)
    a=p.parse_args()
    print(json.dumps({k:v for k,v in run(
        a.v603_source,a.v604_source,a.v611_source,a.v613_source,a.v614_source,
        a.v613_checkpoint_dir,a.output_dir).items() if k!="all_rows"},indent=2))
