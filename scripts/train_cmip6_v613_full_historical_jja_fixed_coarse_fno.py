"""E1 v6.13: fixed full Historical JJA FNO follow-up, NO SSP targets.

Two original new GCM members; all native Historical summers 1980–2004 are
training, all 2005–2014 summers fixed validation. Preserved v6.12 fixed
architecture, seed, epochs and optimizer without tuning to observed v6.12
Historical validation. Coarse-grid (8x8 mean pooling), one-day lead ONLY.
Historical validation (especially 2005) has already been viewed in previous
technical pilots and is NOT an untouched blinded final test.

Every original Historical raw chunk must SHA-match immutable v6.11 cohort.
No original SSP245/SSP585 TAS bytes are requested.
"""
from __future__ import annotations
import argparse,hashlib,json,random
from pathlib import Path
import numpy as np
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
  refuse_future_and_verify,get_verified_summer,downsample_fields,
  SEED,EPOCHS,WIDTH,MODES,DEPTH,BATCH_SIZE,LEARNING_RATE,GRID_TARGETS
)
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS

STATUS="v613_TWO_GCM_FULL_1980_2004_JJA_TRAIN_2005_2014_HISTORICAL_VALIDATION_FIXED_COARSE_FNO"
TRAIN_YEARS=tuple(range(1980,2005))
VALID_YEARS=tuple(range(2005,2015))

def fit_from_coarse(g,train,validation,output_dir):
    import torch
    from torch.utils.data import DataLoader,TensorDataset
    from climate_shift.models import FNO2d
    torch.set_num_threads(2)
    random.seed(SEED);np.random.seed(SEED);torch.manual_seed(SEED)
    target=GRID_TARGETS[g]
    if (train.shape!=(25,93,1,*target) or
        validation.shape!=(10,93,1,*target)):
        raise ValueError("Expected exactly 25 training and 10 validation independent summers")
    # All daily pairs are within a single original summer; never bridge years.
    tx_original=train[:,:-1].reshape(-1,1,*target)
    ty_original=train[:,1:].reshape(-1,1,*target)
    vx_original=validation[:,:-1].reshape(-1,1,*target)
    vy_original=validation[:,1:].reshape(-1,1,*target)
    assert tx_original.shape[0]==25*92 and vx_original.shape[0]==10*92
    center=float(tx_original.mean().item())
    scale=float(tx_original.std(unbiased=False).item())
    if not np.isfinite(center) or not 1<scale<100:
        raise ValueError("Train-only Historical normalization outside gate")
    tx=(tx_original-center)/scale
    ty=(ty_original-center)/scale
    loader=DataLoader(TensorDataset(tx,ty),batch_size=BATCH_SIZE,
        shuffle=True,generator=torch.Generator().manual_seed(SEED))
    model=FNO2d(in_channels=1,out_channels=1,width=WIDTH,
                modes_y=MODES,modes_x=MODES,depth=DEPTH)
    optimizer=torch.optim.Adam(model.parameters(),lr=LEARNING_RATE)
    epoch_losses=[]
    for _ in range(EPOCHS):
        model.train();total=0.;count=0
        for x,y in loader:
            optimizer.zero_grad(set_to_none=True)
            prediction=x+model(x)
            loss=(prediction-y).square().mean()
            if not torch.isfinite(loss):raise ValueError("Nonfinite Historical training loss")
            loss.backward();optimizer.step()
            total+=float(loss.item())*len(x);count+=len(x)
        epoch_losses.append(total/count)
    model.eval();fno_predictions=[]
    with torch.no_grad():
        for x in ((vx_original-center)/scale).split(BATCH_SIZE,dim=0):
            fno_predictions.append((x+model(x))*scale+center)
    pred=torch.cat(fno_predictions,dim=0)
    if not torch.isfinite(pred).all():raise ValueError("Nonfinite Historical validation FNO")
    residual=(pred-vy_original).reshape(10,92,-1)
    baseline=(vx_original-vy_original).reshape(10,92,-1)
    fno_year=torch.sqrt(residual.square().mean(dim=(1,2))).tolist()
    persistence_year=torch.sqrt(baseline.square().mean(dim=(1,2))).tolist()
    score_fno=float(torch.sqrt(residual.square().mean()).item())
    score_baseline=float(torch.sqrt(baseline.square().mean()).item())
    # Do not select model/epoch based on Historical validation or modify frozen configuration.
    checkpoint=Path(output_dir)/(g+"_v613_fullHistorical_1980_2004_JJA_fixed_coarseFNO.pt")
    torch.save({
      "state_dict":model.state_dict(),"GCM":g,"seed":SEED,
      "train_years":list(TRAIN_YEARS),"validation_years":list(VALID_YEARS),
      "original_native_shape":list({"CESM2":(192,288),
                                    "CNRM-CM6-1":(128,256)}[g]),
      "coarse_shape":list(target),
      "normalization_1980_2004_input_train_only_mean_K":center,
      "normalization_1980_2004_input_train_only_sd_K":scale,
      "architecture":{"width":WIDTH,"modes":MODES,"depth":DEPTH},
      "fixed_epochs":EPOCHS,"learning_rate":LEARNING_RATE,
      "future_SSP_target_read":False,
      "not_native_resolution":True,
    },checkpoint)
    return {
      "GCM":g,"native_grid":list({"CESM2":(192,288),"CNRM-CM6-1":(128,256)}[g]),
      "coarse_grid":list(target),"train_years":25,"validation_years":10,
      "train_daily_pairs":25*92,"validation_daily_pairs":10*92,
      "fixed_epochs":EPOCHS,"seed":SEED,
      "train_only_mean_K":center,"train_only_std_K":scale,
      "train_epoch_normalized_MSE":epoch_losses,
      "validation_per_year":[
        {"Historical_year":year,
         "same_grid_same_dates_Persistence_RMSE_K":float(b),
         "same_grid_same_dates_FNO_RMSE_K":float(a)}
        for year,a,b in zip(VALID_YEARS,fno_year,persistence_year)
      ],
      "validation_all_2005_2014_Persistence_RMSE_K":score_baseline,
      "validation_all_2005_2014_FNO_RMSE_K":score_fno,
      "validation_ever_used_for_checkpoint_selection":False,
      "validation_2005_previously_seen_in_v612_pilot":True,
      "future_SSP_target_read":False,
      "checkpoint_file":checkpoint.name,
      "checkpoint_SHA256":hashlib.sha256(checkpoint.read_bytes()).hexdigest()
    }

def run(v603_path,v604_path,v611_path,output_dir):
    source_paths=[Path(v603_path),Path(v604_path),Path(v611_path)]
    v603,v604,v611=(json.loads(p.read_text()) for p in source_paths)
    src,times,originals=refuse_future_and_verify(v603,v604,v611)
    if len(v611.get("immutable_source_manifest_SHA256",{}))!=8:
        raise ValueError("Full Historical v6.11 provenance chain incomplete")
    out=Path(output_dir)
    if out.exists():raise FileExistsError("Refuse overwriting previously trained FNO")
    out.mkdir(parents=True)
    results=[]
    for g in GCMS:
        by_year={}
        hashes={}
        for yr in TRAIN_YEARS+VALID_YEARS:
            raw,chunk_hashes=get_verified_summer(g,yr,src[g],
                times[g]["experiments"]["historical"],originals[(g,yr)])
            # Downsample immediately: do not retain 35 original high-res native summer cubes.
            by_year[yr]=downsample_fields(raw,GRID_TARGETS[g])
            hashes[str(yr)]=chunk_hashes
            del raw
        import torch
        training=torch.stack([by_year[y] for y in TRAIN_YEARS])
        validation=torch.stack([by_year[y] for y in VALID_YEARS])
        del by_year
        result=fit_from_coarse(g,training,validation,out)
        result["source_original_Historical_chunk_SHA256_by_year"]=hashes
        results.append(result)
        del training,validation
    report={
        "status":STATUS,
        "train_window":"Historical 1980-2004 JJA only",
        "validation_window":"Historical 2005-2014 JJA only, already partly inspected in prior pilots",
        "GCM_results":results,
        "all_70_original_full_Historical_JJA_years_used":True,
        "no_interannual_day_pair_concatenation":True,
        "source_verified_against_v611_all_70_years":True,
        "source_v611_SHA256":hashlib.sha256(source_paths[2].read_bytes()).hexdigest(),
        "fixed_v612_architecture_optimizer_epochs_seed":True,
        "same_grid_same_target_Persistence_compared":True,
        "coarse_pooled_not_native_grid":True,
        "train_only_normalization":True,
        "validation_2005_already_seen_in_earlier_pilots":True,
        "blind_Historical_validation_claim":False,
        "SSP_future_TAS_chunks_read":0,
        "SSP_forecast_evaluated":False,
        "independent_2060s_prospective_skill_claimed":False
    }
    (out/"v613_full_1980_2004_Historical_JJA_FNO_twoGCM_2005_2014_validation.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603-source","v604-source","v611-source","output-dir"):
        p.add_argument("--"+k,required=True)
    a=p.parse_args()
    m=run(a.v603_source,a.v604_source,a.v611_source,a.output_dir)
    print(json.dumps({k:v for k,v in m.items() if k!="GCM_results"},indent=2))
