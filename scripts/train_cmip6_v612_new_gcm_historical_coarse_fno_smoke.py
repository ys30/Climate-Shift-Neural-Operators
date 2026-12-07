"""E1 v6.12: small real-Historical JJA-only native-GCM FNO TRAINING SMOKE.

Predeclared 1980 JJA TRAIN and 2005 JJA VALIDATION only; two new CMIP6 GCM
members. The original source chunk hashes are replayed against the immutable
v6.11 full-Historical source audit. No SSP TAS, future target, checkpoint
selection using SSP, or full 1980-2014 FNO fit.

Fixed resource-limited research smoke: area-average pooling to coarse grids,
two epochs, one fixed seed, train-only scalar normalization and fixed
architecture. Native GCM grid is source verified BEFORE downsampling; this
is NOT a native-resolution or full-period trained model.
"""
from __future__ import annotations
import argparse,hashlib,json,random
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v609_full_historical_jja_persistence import (
    get_calendar_day_count,original_chunk,tas_url,fetch_tas_chunk,
    read_zmetadata,parse_metadata,MAX_CHUNK_BYTES
)
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS

STATUS="v612_REAL_HISTORICAL_TWO_GCM_COARSE_FNO_FIXED_TWO_EPOCH_SMOKE_ONLY"
TRAIN_YEAR=1980
VALIDATION_YEAR=2005
SEED=11
EPOCHS=2
WIDTH=8
MODES=4
DEPTH=2
BATCH_SIZE=12
LEARNING_RATE=0.002
GRID_TARGETS={"CESM2":(24,36),"CNRM-CM6-1":(16,32)}

def refuse_future_and_verify(v603,v604,v611):
    if (v603.get("status")!="v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY"
        or v604.get("status")!="v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS"
        or v611.get("status")!="v611_TWO_GCM_ALL_70_HISTORICAL_JJA_COHORTS_NO_FNO"
        or v611.get("original_full_Historical_JJA_cohorts")!=70
        or v611.get("full_Historical_35_year_JJA_temperature_validated") is not True
        or v611.get("future_SSP_temperature_values_opened") is not False
        or v611.get("new_FNO_trained") is not False
        or v604.get("future_tas_values_read") is not False
        or v603.get("future_target_values_read") is not False):
        raise ValueError("Required source-only 70 Historical JJA QC proof unavailable")
    sr={r["source_id"]:r for r in v603["candidates"]}
    tm={r["source_id"]:r for r in v604["candidates"]}
    provenance={(r["GCM"],r["Historical_year"]):r for r in v611["rows"]}
    if len(provenance)!=70:
        raise ValueError("Original 70 source cohort IDs changed")
    return sr,tm,provenance

def get_verified_summer(g,year,source,time,original_cohort,loader=fetch_tas_chunk,
                        metadata_loader=read_zmetadata):
    h=source["experiment_metadata"]["historical"]
    meta_bytes=metadata_loader(h["metadata_url"])
    if hashlib.sha256(meta_bytes).hexdigest()!=h["metadata_sha256"]:
        raise ValueError("Original Historical source Zarr SHA changed")
    parse_metadata(meta_bytes)
    z=json.loads(meta_bytes)["metadata"]["tas/.zarray"]
    if (z["shape"][1:]!=source["experiment_metadata"]["historical"]["variables"]["tas"]["shape"][1:]
        or z["shape"][0]!=time["time_values"]
        or time["zmetadata_SHA256"]!=h["metadata_sha256"]
        or original_cohort["Historical_year"]!=year
        or original_cohort["GCM"]!=g):
        raise ValueError("Original v6.11 cohort identity/grid/date mismatch")
    start,stop=get_calendar_day_count(time["first_date"],time["native_calendar"],year)
    store=h["metadata_url"].removesuffix("/.zmetadata").replace(
       "https://storage.googleapis.com/cmip6/","gs://cmip6/",1)
    pieces=[];identity=[]
    for ci in range(start//z["chunks"][0],stop//z["chunks"][0]+1):
        url=tas_url(store,ci)  # Historical-only binary URL
        raw=loader(url)
        if not isinstance(raw,bytes) or len(raw)>MAX_CHUNK_BYTES:
            raise ValueError("Original compressed Historical chunk invalid")
        sha=hashlib.sha256(raw).hexdigest()
        identity.append({"chunk_index":ci,"original_SHA256":sha})
        grid=original_chunk(raw,z)
        beg=max(start,ci*z["chunks"][0])-ci*z["chunks"][0]
        end=min(stop+1,(ci+1)*z["chunks"][0])-ci*z["chunks"][0]
        pieces.append(np.array(grid[beg:end],copy=True))
        del grid,raw
    if identity!=original_cohort["original_Historical_tas_source_chunks"]:
        raise ValueError("Original v6.11 source chunk SHA256 for this GCM year changed")
    days=np.concatenate(pieces,axis=0)
    if days.shape!=(93,*z["shape"][1:]) or not np.isfinite(days).all():
        raise ValueError("Missing native complete daily Historical source")
    if not (np.min(days)>=150 and np.max(days)<=350):
        raise ValueError("Native Historical temperature outside source preflight")
    return days,identity

def downsample_fields(raw,target):
    import torch
    from torch.nn import functional as F
    if raw.ndim!=3 or raw.shape[0]!=93 or len(target)!=2:
        raise ValueError("Expected original complete 93-day native Historical fields")
    if raw.shape[1]%target[0] or raw.shape[2]%target[1]:
        raise ValueError("Target coarse grid cannot exactly pool original native cells")
    with torch.no_grad():
        z=F.avg_pool2d(torch.from_numpy(raw.copy()).float().unsqueeze(1),
                       kernel_size=(raw.shape[1]//target[0],raw.shape[2]//target[1]))
    if z.shape!=(93,1,*target):
        raise ValueError("Coarse original native grid shape mismatch")
    return z

def train_one(g,raw_train,raw_val,output_dir):
    import torch
    from torch.utils.data import DataLoader,TensorDataset
    from climate_shift.models import FNO2d
    torch.set_num_threads(2)
    random.seed(SEED);np.random.seed(SEED);torch.manual_seed(SEED)
    target=GRID_TARGETS[g]
    train=downsample_fields(raw_train,target)
    valid=downsample_fields(raw_val,target)
    # TRAIN-only scalars, never fit on validation era or future SSP
    center=float(train[:-1].mean().item())
    scale=float(train[:-1].std(unbiased=False).item())
    if not np.isfinite(center) or not 1<scale<100:
        raise ValueError("Training-only Historical normalization invalid")
    tx=(train[:-1]-center)/scale
    ty=(train[1:]-center)/scale
    vx=(valid[:-1]-center)/scale
    vy=valid[1:]
    dataset=TensorDataset(tx,ty)
    generator=torch.Generator().manual_seed(SEED)
    loader=DataLoader(dataset,batch_size=BATCH_SIZE,shuffle=True,generator=generator)
    model=FNO2d(in_channels=1,out_channels=1,width=WIDTH,
                modes_y=MODES,modes_x=MODES,depth=DEPTH)
    opt=torch.optim.Adam(model.parameters(),lr=LEARNING_RATE)
    losses=[]
    model.train()
    for epoch in range(EPOCHS):
        summed=0.;count=0
        for inputs,target_y in loader:
            opt.zero_grad(set_to_none=True)
            pred=inputs+model(inputs)  # fixed residual one-day forecasting policy
            loss=torch.mean((pred-target_y)**2)
            if not torch.isfinite(loss):raise ValueError("Nonfinite Historical train loss")
            loss.backward();opt.step()
            summed+=float(loss.item())*len(inputs);count+=len(inputs)
        losses.append(summed/count)
    model.eval()
    pred=[]
    with torch.no_grad():
        for sub in vx.split(BATCH_SIZE,dim=0):
            pred.append((sub+model(sub))*scale+center)
    prediction=torch.cat(pred,dim=0)
    if not torch.isfinite(prediction).all():
        raise ValueError("FNO Historical validation prediction nonfinite")
    fno_rmse=float(torch.sqrt(torch.mean((prediction-vy)**2)).item())
    persistence_rmse=float(torch.sqrt(torch.mean((valid[:-1]-vy)**2)).item())
    if not np.isfinite(fno_rmse) or not np.isfinite(persistence_rmse):
        raise ValueError("Bad Historical validation score")
    out=Path(output_dir)
    out.mkdir(parents=True,exist_ok=True)
    checkpoint=out/(g+"_v612_Historical_ONLY_coarse_FNO_seed11.pt")
    torch.save({
        "state_dict":model.state_dict(),"GCM":g,"source_native_shape":list(raw_train.shape[1:]),
        "coarse_shape":list(target),"train_Historical_year":TRAIN_YEAR,
        "validation_Historical_year":VALIDATION_YEAR,"training_only_mean_K":center,
        "training_only_sd_K":scale,"seed":SEED,"width":WIDTH,"modes":MODES,
        "depth":DEPTH,"epochs":EPOCHS,"training_model":"fixed_residual_FNO",
        "SSP_targets_ever_opened":False
    },checkpoint)
    sha=hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    return {
        "GCM":g,"original_native_grid":list(raw_train.shape[1:]),
        "coarse_area_pooled_grid":list(target),
        "original_train_Historical_year":TRAIN_YEAR,
        "original_validation_Historical_year":VALIDATION_YEAR,
        "train_only_scalar_K":center,"train_only_std_K":scale,
        "epochs":EPOCHS,"fixed_seed":SEED,
        "epochs_train_normalized_MSE":losses,
        "validation_2005_coarse_JJA_nextday_Persistence_RMSE_K":persistence_rmse,
        "validation_2005_coarse_JJA_nextday_FNO_RMSE_K":fno_rmse,
        "checkpoint_file":checkpoint.name,
        "checkpoint_SHA256":sha,
        "model_selection_on_future_SSP":False,
        "model_selection_on_Historical_validation":False,
        "year_2005_gradient_updates":0,
        "future_SSP_temperature_read":False
    }

def run(v603_path,v604_path,v611_path,dest):
    inputs=[Path(v603_path),Path(v604_path),Path(v611_path)]
    source=[json.loads(p.read_text()) for p in inputs]
    src,times,known=refuse_future_and_verify(*source)
    original_chain=source[2].get("immutable_source_manifest_SHA256",{})
    if len(original_chain)!=8:
        raise ValueError("Missing original v6.03-v6.10 immutable source chain")
    out=Path(dest)
    if out.exists():raise FileExistsError("Do not overwrite original fixed training smoke")
    out.mkdir(parents=True)
    result=[]
    for g in GCMS:
        samples={}
        source_sha={}
        for year in (TRAIN_YEAR,VALIDATION_YEAR):
            a,sha=get_verified_summer(g,year,src[g],
                times[g]["experiments"]["historical"],known[(g,year)])
            samples[year]=a;source_sha[year]=sha
        rec=train_one(g,samples[TRAIN_YEAR],samples[VALIDATION_YEAR],out)
        rec["original_v611_source_chunks_by_year"]={str(k):v for k,v in source_sha.items()}
        result.append(rec)
        del samples
    report={
        "status":STATUS,"original_v611_SHA256":hashlib.sha256(inputs[2].read_bytes()).hexdigest(),
        "original_v603_SHA256":hashlib.sha256(inputs[0].read_bytes()).hexdigest(),
        "original_v604_SHA256":hashlib.sha256(inputs[1].read_bytes()).hexdigest(),
        "train_year":[TRAIN_YEAR],"validation_year":[VALIDATION_YEAR],
        "coarse_pooled_not_native_grid_FNO":True,
        "not_full_1980_2004_Historical_training":True,
        "not_full_2005_2014_Historical_validation":True,
        "fixed_two_epoch_no_checkpoint_selection":True,
        "actual_Historical_FNO_gradient_updates_performed":True,
        "future_SSP_TAS_chunk_reads":0,
        "future_SSP_forecast_evaluated":False,
        "prospective_2060s_skill_established":False,
        "GCM_results":result
    }
    (out/"v612_two_GCM_Historical_1980train_2005val_FIXED_COARSE_FNO_SMOKE.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--v603-source",required=True)
    p.add_argument("--v604-source",required=True)
    p.add_argument("--v611-source",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run(a.v603_source,a.v604_source,a.v611_source,a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="GCM_results"},indent=2))
