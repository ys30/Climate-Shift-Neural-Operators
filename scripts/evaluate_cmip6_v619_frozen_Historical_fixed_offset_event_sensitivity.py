"""E1 v6.17: frozen v6.13 FNO, train-only monthly P95, Historical JJA event runs.

Historical 1980-2004 only fits the monthly *coarse-grid* P95 Kelvin
threshold, independently per GCM and spatial grid cell (June/July/August).
It is a descriptive forecast operating point, NEVER tuned to 2005-2014 or SSP.
Reopens original v6.11 SHA-verified native-source Historical daily TAS only.
Frozen v6.13 FNO checkpoint with immutable SHA is the only forecast model.

Each of 87 JJA initializations per Historical 2005-2014 year is treated as
a SEPARATE 5-day forecast horizon; qualifying event days are >=3 consecutive
strict >P95 days WITHIN that horizon. No linking adjacent forecast origins,
across years or across GCMs; no exposure to day 6+ or future SSP.
Compare FNO/Persistence event days to same actual target at matching cells,
time and month-specific training-only threshold; avoid faux native resolution
or area-weighting claims (this is *unweighted coarse-grid*).
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    get_verified_summer,downsample_fields,GRID_TARGETS,BATCH_SIZE
)
from scripts.evaluate_cmip6_v615_frozen_historical_recursive_leads import (
    check_sources,build_frozen_model,YEARS,LAUNCHES,MAX_LEAD
)
from scripts.cmip6_v568_threshold_kernel import qualifying_event_days
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS

STATUS="v619_FIXED_OFFSETS_FROZEN_HISTORICAL_P95_EVENT_SENSITIVITY_NOT_CALIBRATED"
OFFSETS_K=(-1.0,-0.5,0.0,0.5,1.0)
TRAIN_YEARS=tuple(range(1980,2005))
MONTHS=(6,7,8)
MIN_RUN=3
QUANTILE=.95
MONTH_DAY_LABEL=np.asarray([6]*30+[7]*31+[8]*31,dtype=np.int8)

def training_monthly_p95(train_by_year):
    """25 fixed source Historical summers, grid-specific 95th percentiles."""
    if len(train_by_year)!=25 or set(train_by_year)!=set(TRAIN_YEARS):
        raise ValueError("Only complete original 1980-2004 Historical may define P95")
    train=np.stack([train_by_year[yr] for yr in TRAIN_YEARS])
    if train.ndim!=4 or train.shape[1]!=92 or not np.isfinite(train).all():
        raise ValueError("Training-only monthly P95 requires 25 complete 92-day fields")
    p95={}
    for month in MONTHS:
        data=train[:,MONTH_DAY_LABEL==month,:,:].reshape(-1,*train.shape[-2:])
        th=np.quantile(data,QUANTILE,axis=0)
        if th.shape!=train.shape[-2:] or not np.isfinite(th).all():
            raise ValueError("Incomplete original training monthly P95")
        p95[month]=th.astype(np.float64)
    return p95

def build_five_day_trajectories(model,coarse93,center,scale):
    """[87 launches,5 true future days,H,W] each; no teacher forcing."""
    import torch
    if (coarse93.ndim!=4 or coarse93.shape[0]!=93
        or coarse93.shape[1]!=1 or not torch.isfinite(coarse93).all()):
        raise ValueError("Expected complete original 93 Historical JJA days")
    with torch.no_grad():
        start=coarse93[:LAUNCHES]
        x=(start-center)/scale
        fno=[]
        for lead in range(1,MAX_LEAD+1):
            x=torch.cat([piece+model(piece)
                         for piece in x.split(BATCH_SIZE,dim=0)],dim=0)
            prediction=x*scale+center
            fno.append(prediction[:,0].numpy().copy())
        predicted=np.stack(fno,axis=1)
        persistence=start[:,0].numpy().copy()
        persistence=np.repeat(persistence[:,None],MAX_LEAD,axis=1)
        observed=np.stack([coarse93[k:k+LAUNCHES,0].numpy().copy()
                           for k in range(1,MAX_LEAD+1)],axis=1)
    if not (np.isfinite(predicted).all() and np.isfinite(observed).all()):
        raise ValueError("Nonfinite original frozen forecast trajectory")
    return predicted,persistence,observed

def within_horizon_qualifying_days(exceed):
    """Exceedance [launch, lead, H, W], independent runs per forecast launch."""
    a=np.asarray(exceed,dtype=bool)
    if a.ndim!=4 or a.shape[1]!=MAX_LEAD:
        raise ValueError("Need 5-day per-origin event horizon")
    # The kernel walks axis 0 and independently manages the other axes.
    return qualifying_event_days(np.moveaxis(a,1,0),min_days=MIN_RUN).swapaxes(0,1)

def confusion_for_hotdays(observed,prediction):
    if observed.shape!=prediction.shape or observed.ndim!=4:
        raise ValueError("Hot event forecast/target shape mismatch")
    tp=int(np.count_nonzero(observed & prediction))
    fp=int(np.count_nonzero(~observed & prediction))
    fn=int(np.count_nonzero(observed & ~prediction))
    tn=int(np.count_nonzero(~observed & ~prediction))
    if tp+fp+fn+tn!=observed.size:
        raise ValueError("Incomplete per-forecast-run event-day confusion")
    return {"TP":tp,"FP":fp,"FN":fn,"TN":tn,
            "precision":(tp/(tp+fp) if tp+fp else None),
            "recall":(tp/(tp+fn) if tp+fn else None),
            "false_positive_rate":(fp/(fp+tn) if fp+tn else None)}

def per_year_event_scores(p95,pred,persist,actual,offset=0.0):
    if (set(p95)!=set(MONTHS) or pred.shape!=persist.shape or
        pred.shape!=actual.shape or pred.ndim!=4 or
        pred.shape[0]!=LAUNCHES or pred.shape[1]!=MAX_LEAD):
        raise ValueError("Event sample origins/leads or train-only P95 invalid")
    month_by_launch_lead=MONTH_DAY_LABEL[
        np.arange(LAUNCHES)[:,None]+np.arange(1,MAX_LEAD+1)[None,:]]
    threshold=np.empty_like(actual,dtype=np.float64)
    for month in MONTHS:
        th=np.asarray(p95[month],dtype=np.float64)
        if th.shape!=actual.shape[-2:] or not np.isfinite(th).all():
            raise ValueError("Original P95 monthly coarse source shape mismatch")
        threshold[month_by_launch_lead==month]=th
    truth=within_horizon_qualifying_days(actual>threshold)
    if offset not in OFFSETS_K:
        raise ValueError('Only predeclared fixed offset allowed')
    fno=within_horizon_qualifying_days(pred.astype(np.float64)+offset>threshold)
    base=within_horizon_qualifying_days(persist>threshold)
    return {
        "original_five_day_windows":LAUNCHES,
        "forecast_lead_horizon_days":MAX_LEAD,
        "min_strict_above_p95_run_days":MIN_RUN,
        "observed_qualified_event_days":int(np.count_nonzero(truth)),
        "FNO_qualified_event_days":int(np.count_nonzero(fno)),
        "Persistence_qualified_event_days":int(np.count_nonzero(base)),
        "FNO":confusion_for_hotdays(truth,fno),
        "Persistence":confusion_for_hotdays(truth,base),
        "event_run_between_launches_allowed":False,
        "area_weighted":False,
        "validation_selected_threshold":False
    }

def assert_replayed_rmse(g,year,pred,persist,actual,v615):
    references={(r["GCM"],r["Historical_year"],r["lead_days"]):r
                for r in v615["all_rows"]}
    for lead in range(1,MAX_LEAD+1):
        row=references[(g,year,lead)]
        f=float(np.sqrt(np.mean((pred[:,lead-1].astype(float)-actual[:,lead-1])**2)))
        p=float(np.sqrt(np.mean((persist[:,lead-1].astype(float)-actual[:,lead-1])**2)))
        # Torch original RMSE and NumPy recomputation have small float32 rounding
        if (abs(f-row["fno_RMSE_K"])>2e-5
            or abs(p-row["Persistence_RMSE_K"])>2e-5):
            raise ValueError("Original frozen v6.15 forecast metrics failed to replay")

def run(paths,checkpoint_dir,outdir):
    keys=("v603","v604","v611","v613","v614","v615","v616","v617","v618")
    ps={k:Path(paths[k]) for k in keys}
    src={k:json.loads(ps[k].read_text()) for k in keys}
    if (src["v615"].get("source_v613_results_SHA256")!=hashlib.sha256(ps["v613"].read_bytes()).hexdigest()
        or src["v615"].get("source_v614_stats_SHA256")!=hashlib.sha256(ps["v614"].read_bytes()).hexdigest()
        or src["v616"].get("original_source_sha256",{}).get("v615")!=hashlib.sha256(ps["v615"].read_bytes()).hexdigest()
        or src["v616"].get("SSP_future_tas_chunks_read")!=0
        or src["v616"].get("new_FNO_training") is not False
        or src["v616"].get("status")!="v616_SOURCE_LOCKED_V615_HISTORICAL_MULTILEAD_YEAR_BOOTSTRAP_HOLM_NOT_BLIND"):
        raise ValueError("Original frozen multi-lead source SHA chain broken")
    if (src['v617'].get('status')!='v617_TWO_GCM_FROZEN_HISTORICAL_JJA_MONTHLY_TRAIN_P95_FIVEDAY_EVENT_RUNS_NOT_BLIND'
        or src['v617'].get('original_future_SSP_tas_chunks_read')!=0
        or src['v618'].get('status')!='v618_FROZEN_V617_HISTORICAL_EVENT_TRADEOFF_YEAR_BOOTSTRAP_NOT_BLIND'
        or src['v618'].get('original_v617_JSON_SHA256')!=hashlib.sha256(ps['v617'].read_bytes()).hexdigest()
        or src['v618'].get('SSP_future_tas_chunks_read')!=0):
        raise ValueError('Original v617/v618 event provenance invalid')
    prior={r['GCM']:r for r in src['v617']['GCM_results']}
    if set(prior)!=set(GCMS):
        raise ValueError('Original two-GCM event source mismatch')
    model_src,times,known,rec,checkpoints=check_sources(
        src["v603"],src["v604"],src["v611"],src["v613"],
        src["v614"],checkpoint_dir)
    import torch
    torch.set_num_threads(2)
    results=[]
    for g in GCMS:
        model,center,scale=build_frozen_model(g,checkpoints[g],rec[g])
        train={}
        train_sha={}
        for yr in TRAIN_YEARS:
            native,sha=get_verified_summer(g,yr,model_src[g],
                times[g]["experiments"]["historical"],known[(g,yr)])
            coarse=downsample_fields(native,GRID_TARGETS[g])
            train[yr]=coarse[:92,0].numpy().copy()
            train_sha[str(yr)]=sha
            del native,coarse
        monthly=training_monthly_p95(train)
        del train
        for month in MONTHS:
            sha=hashlib.sha256(np.ascontiguousarray(monthly[month]).tobytes()).hexdigest()
            if sha!=prior[g]['monthly_train_only_P95_sha256'][str(month)]:
                raise ValueError('Original train-only P95 SHA mismatch')
        previous={x['Historical_year']:x for x in prior[g]['per_year_event_rows']}
        if set(previous)!=set(YEARS):
            raise ValueError('Original zero-offset event years missing')
        rows=[]
        val_sha={}
        for yr in YEARS:
            native,sha=get_verified_summer(g,yr,model_src[g],
                times[g]["experiments"]["historical"],known[(g,yr)])
            coarse=downsample_fields(native,GRID_TARGETS[g])
            del native
            fno,persistence,observed=build_five_day_trajectories(model,coarse,center,scale)
            assert_replayed_rmse(g,yr,fno,persistence,observed,src["v615"])
            variants=[{'offset_K':offset,'scores':per_year_event_scores(monthly,fno,persistence,observed,offset=offset)} for offset in OFFSETS_K]
            zero=next(x['scores'] for x in variants if x['offset_K']==0.)
            old=previous[yr]
            for m in ('FNO','Persistence'):
                if any(zero[m][c]!=old[m][c] for c in ('TP','FP','FN','TN')):
                    raise ValueError('Original v617 zero-offset confusion changed')
            event={'fixed_offset_scores':variants,'zero_offset_exact_v617_source_replay':True}
            rows.append({"Historical_year":yr,**event})
            val_sha[str(yr)]=sha
            del coarse,fno,persistence,observed
        if len(rows)!=10:raise ValueError("Must validate precisely ten Historical summers")
        results.append({
            "GCM":g,"original_native_grid":rec[g]["native_grid"],
            "coarse_grid":rec[g]["coarse_grid"],
            "monthly_train_only_p95_quantile":QUANTILE,
            "original_train_1980_2004_years":list(TRAIN_YEARS),
            "original_validation_years":list(YEARS),
            "monthly_train_only_P95_K_by_coarse_cell":{
               str(month):monthly[month].tolist() for month in MONTHS},
            "monthly_train_only_P95_sha256":{
               str(month):hashlib.sha256(np.ascontiguousarray(monthly[month]).tobytes()).hexdigest()
               for month in MONTHS},
            "source_train_original_raw_chunk_SHA256_by_year":train_sha,
            "source_validation_original_raw_chunk_SHA256_by_year":val_sha,
            "per_year_fixed_offset_rows":rows,
            "original_v617_zero_offset_confusions_replayed":True,
            "checkpoint_SHA256":rec[g]["checkpoint_SHA256"],
            "source_v615_recursive_RMSE_replayed_all_5leads_10years":True
        })
    report={
      "status":STATUS,"GCMs":list(GCMS),
      "offsets_K":list(OFFSETS_K),
      "original_v617_JSON_SHA256":hashlib.sha256(ps["v617"].read_bytes()).hexdigest(),
      "original_v618_JSON_SHA256":hashlib.sha256(ps["v618"].read_bytes()).hexdigest(),
      "offset_selection_or_tuning_performed":False,
      "forecast_only_offset_additive_K":True,
      "zero_offset_exact_source_replayed_all_years":True,
      "retrospective_sensitivity_not_blind":True,
      "source_v616_SHA256":hashlib.sha256(ps["v616"].read_bytes()).hexdigest(),
      "source_v615_SHA256":hashlib.sha256(ps["v615"].read_bytes()).hexdigest(),
      "source_v613_SHA256":hashlib.sha256(ps["v613"].read_bytes()).hexdigest(),
      "training_period":"1980-2004 Historical JJA only",
      "validation_period":"2005-2014 Historical JJA; prior inspection, not blind",
      "P95_definition":"per GCM, per 8x8-mean-pooled cell, per calendar month JJA, historical train-only quantile 0.95, strictly greater",
      "event_definition":"three or more strictly exceeding consecutive forecast target days within each separate 5-day forecast horizon; qualifying event DAYS counted",
      "comparison":"frozen v6.13 FNO recursively forecast versus fixed-origin Persistence, each against same target",
      "model_trained":False,"threshold_fitted_on_validation":False,
      "threshold_fitted_on_future_SSP":False,
      "original_future_SSP_tas_chunks_read":0,
      "native_resolution_event_skill_established":False,
      "future_climate_shift_event_skill_established":False,
      "independent_blind_validation_claim":False,
      "coarse_grid_unweighted_event_scores":True,
      "GCM_results":results
    }
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite original event audit")
    out.mkdir(parents=True)
    (out/"v619_two_GCM_Historical_JJA_frozen_P95_fixed_offset_sensitivity_ONLY.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v611","v613","v614","v615","v616","v617","v618"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--v613-checkpoint-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    result=run({k:getattr(a,k+"_source") for k in
        ("v603","v604","v611","v613","v614","v615","v616","v617","v618")},
        a.v613_checkpoint_dir,a.output_dir)
    print(json.dumps({k:v for k,v in result.items() if k!="GCM_results"},indent=2))
