"""v6.39 original Historical only multi-seed and epoch budget sensitivity.

Re-train separate NEW checkpoints, never modify frozen v6.13, inspect 1970s
assessment labels, or read future SSP TAS. The 2005-2014 descriptive one-step
RMSE is ALREADY exposed and is not a blind holdout or model selection source.
"""
from __future__ import annotations
import argparse,hashlib,json,random
from pathlib import Path
import numpy as np
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    refuse_future_and_verify,get_verified_summer,downsample_fields,
    WIDTH,MODES,DEPTH,BATCH_SIZE,LEARNING_RATE,GRID_TARGETS
)
from scripts.train_cmip6_v613_full_historical_jja_fixed_coarse_fno import TRAIN_YEARS,VALID_YEARS
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS

STATUS="v639_NEW_HISTORICAL_ONLY_MULTISEED_TRAINING_BUDGETS_NOT_EVENT_FORECAST"
SEEDS=(11,23,37)
EPOCHS=(2,6)

def fixed_plan(seeds=SEEDS,epochs=EPOCHS):
    if tuple(seeds)!=SEEDS or tuple(epochs)!=EPOCHS:
        raise ValueError("Predeclared seeds/budgets changed")
    return [(int(seed),int(ep)) for seed in seeds for ep in epochs]

def fit(g,train,validation,seed,epochs,out):
    import torch
    from torch.utils.data import DataLoader,TensorDataset
    from climate_shift.models import FNO2d
    torch.set_num_threads(2)
    if (g not in GRID_TARGETS or (seed,epochs) not in fixed_plan()
        or tuple(train.shape)!=(25,93,1,*GRID_TARGETS[g])
        or tuple(validation.shape)!=(10,93,1,*GRID_TARGETS[g])):
        raise ValueError("Unexpected original source split, grid or predeclared training arm")
    torch.manual_seed(seed);np.random.seed(seed);random.seed(seed)
    target=GRID_TARGETS[g]
    tx0=train[:,:-1].reshape(-1,1,*target)
    ty0=train[:,1:].reshape(-1,1,*target)
    vx0=validation[:,:-1].reshape(-1,1,*target)
    vy0=validation[:,1:].reshape(-1,1,*target)
    center=float(tx0.mean().item());scale=float(tx0.std(unbiased=False).item())
    if not np.isfinite(center) or not 1<scale<100:raise ValueError("Invalid training-only scalar")
    loader=DataLoader(TensorDataset((tx0-center)/scale,(ty0-center)/scale),
          batch_size=BATCH_SIZE,shuffle=True,generator=torch.Generator().manual_seed(seed))
    model=FNO2d(in_channels=1,out_channels=1,width=WIDTH,
          modes_y=MODES,modes_x=MODES,depth=DEPTH)
    opt=torch.optim.Adam(model.parameters(),lr=LEARNING_RATE)
    losses=[]
    for epoch in range(epochs):
        model.train();total=0.;n=0
        for x,y in loader:
            opt.zero_grad(set_to_none=True)
            err=(x+model(x)-y).square().mean()
            if not torch.isfinite(err):raise ValueError("Nonfinite Historical training loss")
            err.backward();opt.step()
            total+=float(err.item())*len(x);n+=len(x)
        losses.append(total/n)
    model.eval()
    with torch.no_grad():
        predicted=torch.cat([(x+model(x))*scale+center for x in ((vx0-center)/scale).split(BATCH_SIZE)],dim=0)
    if not torch.isfinite(predicted).all():raise ValueError("Nonfinite validation prediction")
    per_year=torch.sqrt((predicted-vy0).reshape(10,92,-1).square().mean(dim=(1,2))).tolist()
    baseline_per_year=torch.sqrt((vx0-vy0).reshape(10,92,-1).square().mean(dim=(1,2))).tolist()
    filename=f"{g}_v639_Historical_ONLY_seed{seed}_epochs{epochs}.pt"
    p=out/filename
    torch.save({"state_dict":model.state_dict(),"GCM":g,"seed":seed,
       "epochs":epochs,"architecture":{"width":WIDTH,"modes":MODES,"depth":DEPTH},
       "learning_rate":LEARNING_RATE,"coarse_shape":list(target),
       "train_years":list(TRAIN_YEARS),"validation_years":list(VALID_YEARS),
       "train_only_mean_K":center,"train_only_std_K":scale,
       "original_Historical_only":True,"1970s_assessment_used_for_selection":False,
       "future_SSP_targets_used":False,"separate_from_original_v613":True},p)
    return {"GCM":g,"seed":seed,"epochs":epochs,
       "train_loss_by_epoch":losses,
       "validation_one_step_FNO_RMSE_K":float(torch.sqrt((predicted-vy0).square().mean())),
       "validation_one_step_Persistence_RMSE_K":float(torch.sqrt((vx0-vy0).square().mean())),
       "validation_per_year":[{"year":year,"FNO_RMSE_K":float(f),
             "Persistence_RMSE_K":float(b)} for year,f,b in zip(VALID_YEARS,per_year,baseline_per_year)],
       "checkpoint":filename,"checkpoint_sha256":hashlib.sha256(p.read_bytes()).hexdigest(),
       "1970s_event_recall_computed":False,"SSP_event_recall_computed":False}

def run(v603_path,v604_path,v611_path,output_dir):
    files=[Path(x) for x in (v603_path,v604_path,v611_path)]
    docs=[json.loads(f.read_text()) for f in files]
    source,times,cohorts=refuse_future_and_verify(*docs)
    if len(docs[2].get("immutable_source_manifest_SHA256",{}))!=8:
        raise ValueError("No original v6.11 provenance manifest")
    if set(cohorts)!={(g,y) for g in GCMS for y in (*TRAIN_YEARS,*VALID_YEARS)}:
        raise ValueError("Original 70 Historical source years changed")
    out=Path(output_dir)
    if out.exists():raise FileExistsError("Cannot overwrite training results")
    out.mkdir(parents=True)
    all_arms=[];hash_manifest={}
    for g in GCMS:
        sampled={};identities={}
        for year in (*TRAIN_YEARS,*VALID_YEARS):
            native,ids=get_verified_summer(g,year,source[g],
                  times[g]["experiments"]["historical"],cohorts[(g,year)])
            sampled[year]=downsample_fields(native,GRID_TARGETS[g])
            identities[str(year)]=ids
            del native
        import torch
        train=torch.stack([sampled[y] for y in TRAIN_YEARS])
        val=torch.stack([sampled[y] for y in VALID_YEARS])
        del sampled
        hash_manifest[g]=identities
        for seed,epochs in fixed_plan():
            all_arms.append(fit(g,train,val,seed,epochs,out))
        del train,val
    report={"status":STATUS,"GCMs":list(GCMS),
       "seeds":list(SEEDS),"epoch_budgets":list(EPOCHS),
       "original_Historical_train_years":list(TRAIN_YEARS),
       "original_Historical_validation_years":list(VALID_YEARS),
       "source_v603_SHA256":hashlib.sha256(files[0].read_bytes()).hexdigest(),
       "source_v604_SHA256":hashlib.sha256(files[1].read_bytes()).hexdigest(),
       "source_v611_SHA256":hashlib.sha256(files[2].read_bytes()).hexdigest(),
       "native_Historical_chunk_provenance_by_GCM_year":hash_manifest,
       "new_training_arms":len(all_arms),"results":all_arms,
       "2005_2014_validation_previously_exposed":True,
       "1970s_assessment_read":False,"new_1970s_FNO_event_results":False,
       "future_SSP_temperature_chunks_read":0,"prospective_SSP_skill_established":False,
       "checkpoint_selection_based_on_validation":False,
       "epoch_budget_selected_using_1970s_or_SSP":False,
       "study_scope":"new_multiseed_one_step_Historical_training_sensitivity_NOT_Historical_event_result"}
    (out/"v639_new_Historical_multiseed_epoch_budget_one_step_diagnostics_NO_SSP.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

def main():
    p=argparse.ArgumentParser()
    for k in ("v603-source","v604-source","v611-source","output-dir"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    z=run(a.v603_source,a.v604_source,a.v611_source,a.output_dir)
    print(z["status"],"arms",z["new_training_arms"])
if __name__=="__main__":main()
