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
CALIBRATION_YEARS=tuple(range(1960,1970))
ASSESSMENT_SEALED=tuple(range(1970,1980))

STATUS="v624_PRE1980_1960S_ONLY_FROZEN_FNO_P95_FIXED_OFFSET_CALIBRATION_EXPLORATION_NO_1970S"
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
    names=("v603","v604","v611","v613","v614","v617","v622","v623")
    ps={k:Path(paths[k]) for k in names}
    src={k:json.loads(ps[k].read_text()) for k in names}
    sha=lambda k:hashlib.sha256(ps[k].read_bytes()).hexdigest()
    if (src["v622"].get("status")!="v622_TWO_GCM_PRE1980_40_ORIGINAL_HISTORICAL_JJA_SOURCE_QC_ONLY"
        or src["v622"].get("original_full_pre1980_Historical_JJA_cohorts")!=40
        or src["v622"].get("SSP_future_TAS_chunks_read")!=0
        or src["v622"].get("candidate_calibration_parameters_fitted") is not False
        or src["v623"].get("status")!="v623_FROZEN_PRE1980_HISTORICAL_CALIBRATION_1960S_ASSESSMENT_1970S_COHORT_MANIFEST_NO_FIT"
        or src["v623"].get("calibration_candidate_years")!=list(CALIBRATION_YEARS)
        or src["v623"].get("internal_assessment_reserved_years")!=list(ASSESSMENT_SEALED)
        or src["v623"].get("original_source_JSON_SHA256",{}).get("v622")!=sha("v622")
        or src["v623"].get("calibration_fitted") is not False
        or src["v623"].get("offset_selected") is not False
        or src["v617"].get("status")!="v617_TWO_GCM_FROZEN_HISTORICAL_JJA_MONTHLY_TRAIN_P95_FIVEDAY_EVENT_RUNS_NOT_BLIND"
        or src["v617"].get("source_v613_SHA256")!=sha("v613")
        or src["v617"].get("model_trained") is not False
        or src["v617"].get("threshold_fitted_on_validation") is not False
        or src["v617"].get("original_future_SSP_tas_chunks_read")!=0):
        raise ValueError("Original 1960s-only source/archived P95/frozen partition SHA evidence mismatch")
    model_src,times,_,rec,checkpoints=check_sources(
        src["v603"],src["v604"],src["v611"],src["v613"],src["v614"],checkpoint_dir)
    # The later 1970s source rows are listed for manifest cross-check only:
    # NEVER pass them to get_verified_summer or evaluate forecast arrays.
    verified={(r["GCM"],r["Historical_year"]):r for r in src["v622"]["rows"]}
    if len(verified)!=40:
        raise ValueError("Pre1980 native QC incomplete")
    old_p95={r["GCM"]:r for r in src["v617"]["GCM_results"]}
    if set(old_p95)!=set(GCMS):
        raise ValueError("Historical train-only source P95 inventory incomplete")
    import torch
    torch.set_num_threads(2)
    results=[]
    for g in GCMS:
        model,center,scale=build_frozen_model(g,checkpoints[g],rec[g])
        monthly={month:np.array(old_p95[g]["monthly_train_only_P95_K_by_coarse_cell"][str(month)],
                                dtype=np.float64) for month in MONTHS}
        for month in MONTHS:
            digest=hashlib.sha256(np.ascontiguousarray(monthly[month]).tobytes()).hexdigest()
            if digest!=old_p95[g]["monthly_train_only_P95_sha256"][str(month)]:
                raise ValueError("Frozen original 1980-2004 monthly P95 SHA invalid")
            if monthly[month].shape!=GRID_TARGETS[g]:
                raise ValueError("P95 source grid mismatch")
        yearly=[]
        for yr in CALIBRATION_YEARS:
            source_cohort=verified[(g,yr)]
            if (source_cohort["predeclared_cohort"]!="pre1980_calibration_CANDIDATE_source_only"
                or source_cohort["full_native_grid_finite"] is not True
                or source_cohort["daily_next_day_Persistence_pairs"]!=92):
                raise ValueError("Original pre1980 native GCM summer evidence invalid")
            native,hashes=get_verified_summer(g,yr,model_src[g],
                times[g]["experiments"]["historical"],source_cohort)
            coarse=downsample_fields(native,GRID_TARGETS[g])
            del native
            pred,persist,observed=build_five_day_trajectories(model,coarse,center,scale)
            fixed=[{
                "offset_K":offset,
                "scores":per_year_event_scores(monthly,pred,persist,observed,offset=offset)
            } for offset in OFFSETS_K]
            original_diagnostic={
                "same_frozen_model_coarse_FNO_5day_RMSE_K":[
                    float(np.sqrt(np.mean((pred[:,lead]-observed[:,lead])**2,
                                          dtype=np.float64))) for lead in range(MAX_LEAD)],
                "same_origin_coarse_Persistence_5day_RMSE_K":[
                    float(np.sqrt(np.mean((persist[:,lead]-observed[:,lead])**2,
                                          dtype=np.float64))) for lead in range(MAX_LEAD)]
            }
            yearly.append({
                "Historical_year":yr,
                "source_original_tas_chunks_SHA256":hashes,
                "frozen_FNO_1960s_only":True,
                "fixed_offset_scores":fixed,
                "no_1970s_TAS_or_forecast_used":True,
                **original_diagnostic
            })
            del coarse,pred,persist,observed
        if len(yearly)!=10:
            raise ValueError("Expected exactly ten independent 1960s summer cohorts")
        results.append({
            "GCM":g,
            "frozen_v613_checkpoint_SHA256":rec[g]["checkpoint_SHA256"],
            "1980_2004_train_only_monthly_P95_SHA256":old_p95[g]["monthly_train_only_P95_sha256"],
            "1960s_calibration_years":list(CALIBRATION_YEARS),
            "1970s_assessment_years_not_opened":list(ASSESSMENT_SEALED),
            "source_original_1960s_calibration_years":yearly
        })
    report={
        "status":STATUS,
        "GCMs":list(GCMS),"fixed_offsets_K":list(OFFSETS_K),
        "early_Historical_calibration_years":list(CALIBRATION_YEARS),
        "reserved_assessment_years_not_used":list(ASSESSMENT_SEALED),
        "fixed_frozen_FNO_training_years":list(TRAIN_YEARS),
        "original_P95_train_only_1980_2004_reused":True,
        "original_sources_SHA256":{k:sha(k) for k in names},
        "fno_model_fitted":False,
        "P95_refitted":False,
        "offset_tuned_or_selected":False,
        "reserved_1970s_tas_chunks_opened":0,
        "reserved_1970s_fno_forecasts_evaluated":False,
        "SSP_future_tas_chunks_read":0,
        "independent_blind_generalization_established":False,
        "source_original_pre1980_1960s_new_temperature_read":True,
        "retrospective_early_Historical_sensitivity_only":True,
        "GCM_results":results
    }
    dest=Path(outdir)
    if dest.exists():
        raise FileExistsError("Original early-Historical calibration-source result cannot be overwritten")
    dest.mkdir(parents=True)
    (dest/"v624_two_GCM_1960s_only_frozen_FNO_fixed_offset_event_sensitivity_NO_1970S.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v611","v613","v614","v617","v622","v623"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--v613-checkpoint-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=run({k:getattr(a,k+"_source") for k in
        ("v603","v604","v611","v613","v614","v617","v622","v623")},
        a.v613_checkpoint_dir,a.output_dir)
    print(json.dumps({k:v for k,v in r.items() if k!="GCM_results"},indent=2))
