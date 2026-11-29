"""E1 v5.48 — CAMS original-frozen native same-pixel episode matching sensitivity.

Three policies, fixed before first real evaluation:
(1) original zero-tolerance maximum-overlap greedy;
(2) exact maximum-cardinality one-to-one (then maximize overlap), zero tolerance;
(3) same optimal matching but allow a forecast run to be shifted up to ONE
target day to establish a candidate link; duration and onset use original
(unshifted) event intervals. The tolerance is for matching, not event scoring.
"""
from __future__ import annotations
import argparse,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
from scripts.evaluate_cmip6_v540_awi_episode_objects import (
    segments,match_one_pixel,diagnostic,audit_3day)
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen,manifest_for_CAMS
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import real_future_91,fixed_prediction
from scripts.audit_cmip6_catalog import read_catalog,select_pairs
from scripts.evaluate_cmip6_v534_awi_duration_sensitivity import (
    event,check_match,summarize,YEARS,SSPS,SEEDS,WEIGHTS)

STATUS="v548_CAMS_frozen_2040_2050_native_matching_robustness"
POLICIES=("greedy_0","optimal_0","optimal_shift1")

def match_one_pixel_robust(truth,pred,policy,n_days=91):
    if policy not in POLICIES:raise ValueError("Unknown prespecified episode matching policy")
    if policy=="greedy_0":
        return match_one_pixel(truth,pred,n_days=n_days)
    if any(a<0 or b>n_days or a>=b for a,b in truth+pred):
        raise ValueError("Episode intervals outside native bounded window")
    nt=len(truth);npred=len(pred)
    if not nt or not npred:
        return {"pairs":[],"fragmented_truth":0,"matched_truth":0,
                "matched_pred":0,"overlapping_candidate_edges":0}
    tol=1 if policy=="optimal_shift1" else 0
    edges={}
    for i,(a,b) in enumerate(truth):
        for j,(c,d) in enumerate(pred):
            overlap=max([max(0,min(b,d)-max(a,c))]+
                        ([max(0,min(b,d+shift)-max(a,c+shift)) for shift in (-1,1)] if tol else []))
            if overlap>0:edges[(i,j)]=overlap
    per_truth={i:set() for i in range(nt)}
    for i,j in edges:per_truth[i].add(j)
    fragmented=sum(len(z)>=2 for z in per_truth.values())
    # Square padded assignment includes unmatched vertices. Each feasible edge
    # earns a cardinality bonus that dominates TOTAL possible overlap scores.
    n=nt+npred
    costs=np.zeros((n,n),dtype=float)
    costs[:nt,:npred]=1.e7  # forbidden links are worse than dummy/unmatched assignments.
    big=(n_days+1)*(min(nt,npred)+1)*100.
    for (i,j),days in edges.items():
        onset=abs(truth[i][0]-pred[j][0])
        costs[i,j]=-(big+100*days-0.001*onset-1e-6*(i*npred+j))
    ri,ci=linear_sum_assignment(costs)
    pairs=[(int(i),int(j),int(edges[(i,j)])) for i,j in zip(ri,ci)
           if i<nt and j<npred and (i,j) in edges]
    return {"pairs":pairs,"fragmented_truth":fragmented,
            "matched_truth":len(pairs),"matched_pred":len(pairs),
            "overlapping_candidate_edges":len(edges)}

def diagnostic_robust(pred,target,months,p95,latitude,policy):
    if (pred.shape!=target.shape or pred.ndim!=4 or pred.shape[0]!=91
        or pred.shape[1]!=1 or p95.shape!=(12,*pred.shape[2:])
        or np.asarray(months).shape!=(91,) or np.asarray(latitude).shape!=(pred.shape[2],)):
        raise ValueError("Original 91 target-day native geometry required for episode analysis")
    if not np.isfinite(pred).all() or not np.isfinite(target).all():
        raise ValueError("Missing native daily mean TAS values")
    threshold=p95[np.asarray(months)-1]
    truth=(target[:,0]>threshold)
    forecast=(pred[:,0]>threshold)
    latw=np.cos(np.deg2rad(latitude))
    if not np.all(latw>0):raise ValueError("Invalid native latitude weights")
    totals={k:0. for k in (
        "observed","predicted","matched","fragmented_truth","boundary_truth",
        "boundary_forecast","matched_interior","duration_signed_error_weighted",
        "duration_absolute_error_weighted","onset_signed_error_weighted")}
    max_overlap=0
    for iy in range(truth.shape[1]):
        w=float(latw[iy])
        for ix in range(truth.shape[2]):
            t=segments(truth[:,iy,ix]);p=segments(forecast[:,iy,ix])
            m=match_one_pixel_robust(t,p,policy)
            totals["observed"]+=w*len(t)
            totals["predicted"]+=w*len(p)
            totals["matched"]+=w*m["matched_truth"]
            totals["fragmented_truth"]+=w*m["fragmented_truth"]
            totals["boundary_truth"]+=w*sum(a==0 or b==91 for a,b in t)
            totals["boundary_forecast"]+=w*sum(a==0 or b==91 for a,b in p)
            max_overlap+=m["overlapping_candidate_edges"]
            for i,j,_days in m["pairs"]:
                a,b=t[i];c,d=p[j]
                # Any boundary-contacting matched event is duration censored.
                if a==0 or b==91 or c==0 or d==91:continue
                totals["matched_interior"]+=w
                totals["duration_signed_error_weighted"]+=w*((d-c)-(b-a))
                totals["duration_absolute_error_weighted"]+=w*abs((d-c)-(b-a))
                totals["onset_signed_error_weighted"]+=w*(c-a)
    obs=totals["observed"];prd=totals["predicted"];matched=totals["matched"]
    interior=totals["matched_interior"]
    return {
      "episode_recall":matched/obs if obs else None,
      "episode_precision":matched/prd if prd else None,
      "area_weighted_observed_episodes":obs,
      "area_weighted_forecast_episodes":prd,
      "area_weighted_matched_episodes":matched,
      "area_weighted_fragmented_true_episodes":totals["fragmented_truth"],
      "fragmentation_rate":totals["fragmented_truth"]/obs if obs else None,
      "area_weighted_boundary_censored_true_episodes":totals["boundary_truth"],
      "area_weighted_boundary_censored_predicted_episodes":totals["boundary_forecast"],
      "area_weighted_matched_interior_episodes":interior,
      "mean_matched_interior_duration_bias_days":totals["duration_signed_error_weighted"]/interior if interior else None,
      "mean_matched_interior_duration_absolute_error_days":totals["duration_absolute_error_weighted"]/interior if interior else None,
      "mean_matched_interior_onset_lag_days":totals["onset_signed_error_weighted"]/interior if interior else None,
      "candidate_overlap_edges":max_overlap,
      "matching_rule":policy,
      "boundary_policy":"Count edge-contacting episodes for detection; exclude any matched pair touching day 1 or day 91 from duration/onset estimates"}


def analyze(frozen,manifest,reference_2040,reference_2050,original_v540,observer=None):
    if len(frozen.get("checkpoints",{}))!=18:
        raise ValueError("18 original CAMS Historical-only SHA-verified checkpoints required")
    sha={f"{m}_weight{w}_seed{seed}":v["sha256"] for (m,w,seed),v in frozen["checkpoints"].items()}
    for year,ref in ((2040,reference_2040),(2050,reference_2050)):
        if (ref.get("year")!=year or ref.get("source_model")!="CAMS-CSM1-0"
            or ref.get("ssp_fitted") is not False or ref.get("checkpoint_sha")!=sha
            or set(ref.get("scenarios",{}))!=set(SSPS)):
            raise ValueError("Original CAMS three-day event-day historical-frozen reference changed")
    if (original_v540.get("status")!="v542_CAMS_2040_2050_frozen_native_same_pixel_episode_matching"
        or original_v540.get("original_frozen_checkpoint_sha")!=sha
        or original_v540.get("three_day_reference_reproduced") is not True
        or original_v540.get("ssp_fitted") is not False
        or len(original_v540.get("records",[]))!=28):
        raise ValueError("Missing original source-verified v5.42 zero-tolerance episode baseline")
    baselines={(r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"]):r
        for r in original_v540["records"]}
    if len(baselines)!=28:raise ValueError("Duplicated original baseline episodes")
    row=manifest_for_CAMS(manifest,frozen)
    import torch
    torch.set_num_threads(1)
    records=[]
    for year,ref in ((2040,reference_2040),(2050,reference_2050)):
        for scenario in SSPS:
            X,Y,months,meta=real_future_91(row[scenario]["store"],scenario,frozen,year=year)
            if X.shape!=Y.shape or X.shape!=(91,1,*frozen["shape"]):raise ValueError("Changed original CAMS native grid")
            p95=frozen["p95"];lat=frozen["lat"]
            reference=ref["scenarios"][scenario]
            # Reconstruct each forecast directly before its metrics, matching
            # the verified v5.42 order (rather than batching all predictions).
            all_fields=[("persistence",None,None,None)]
            for weight in WEIGHTS:
                for seed in SEEDS:
                    all_fields.append(("fno",1+weight,seed,weight))
            mean_ref={(weight,field):[] for weight in WEIGHTS
                for field in ("event_day_recall","event_day_precision")}
            for model,multiplier,seed,weight in all_fields:
                pred=X if model=="persistence" else fixed_prediction(frozen,"fno",weight,seed,X)
                # v5.42 computes its original greedy diagnostic before event-day
                # metrics; require this exact independent source repro first.
                original_greedy=diagnostic_robust(pred,Y,months,p95,lat,"greedy_0")
                day=event(pred,Y,months,p95,lat,3)
                if model=="persistence":
                    for field in ("event_day_recall","event_day_precision"):
                        check_match(day[field],reference["persistence"][field],
                                    f"CAMS/{year}/{scenario}/persistence/{field}")
                else:
                    for field in ("event_day_recall","event_day_precision"):
                        mean_ref[(multiplier-1,field)].append({"v":day[field]})
                policies={"greedy_0":original_greedy}
                policies["optimal_0"]=diagnostic_robust(pred,Y,months,p95,lat,"optimal_0")
                policies["optimal_shift1"]=diagnostic_robust(pred,Y,months,p95,lat,"optimal_shift1")
                key=(year,scenario,model,multiplier,seed)
                if key not in baselines:raise ValueError("Original v5.40 arm/seed missing")
                original=baselines[key]
                for field in ("episode_recall","episode_precision","fragmentation_rate",
                    "mean_matched_interior_duration_bias_days",
                    "mean_matched_interior_duration_absolute_error_days",
                    "mean_matched_interior_onset_lag_days",
                    "area_weighted_observed_episodes","area_weighted_forecast_episodes",
                    "area_weighted_matched_episodes","area_weighted_fragmented_true_episodes",
                    "area_weighted_boundary_censored_true_episodes",
                    "area_weighted_boundary_censored_predicted_episodes",
                    "area_weighted_matched_interior_episodes","candidate_overlap_edges"):
                    check_match(policies["greedy_0"][field],original[field],
                                f"v5.42/{key}/{field}",tolerance=2e-5)
                records.append({"year":year,"scenario":scenario,"model":model,
                    "historical_multiplier":multiplier,"seed":seed,
                    "three_day_event_day_recall":day["event_day_recall"],
                    "three_day_event_day_precision":day["event_day_precision"],
                    "policies":policies})
                if observer is not None:
                    observer(year,scenario,model,multiplier,seed,pred,Y,months,p95,lat,policies,day)
            for weight in WEIGHTS:
                old=reference["models"]["fno"][str(weight)]
                for field in ("event_day_recall","event_day_precision"):
                    check_match(summarize(mean_ref[(weight,field)],"v"),old[field]["mean"],
                        f"CAMS/{year}/{scenario}/FNO/{weight}/{field}")
    if len(records)!=28:raise ValueError("Missing original AWI 28 matched episode/seed rows")
    return {"status":STATUS,"source_model":"CAMS-CSM1-0",
       "independent_GCM_count":1,"years":[2040,2050],"scenarios":list(SSPS),
       "original_frozen_checkpoint_sha":sha,"original_frozen_checkpoint_count":18,
       "original_three_day_event_day_metrics_reproduced":True,
       "original_v542_zero_tolerance_episode_metrics_reproduced":True,
       "ssp_fitted":False,"policies":list(POLICIES),"records":records,
       "limitations":[
         "Matching sensitivity is exploratory and assessed only on ONE AWI independent GCM member",
         "Optimal assignment maximizes matched episode count first, then overlap, not causal model quality",
         "Shift-one-day policy changes candidate matching only; it does not shift temperature forecasts",
         "Fragmentation under relaxed tolerance is a different operational matching definition",
         "Conditional interior episode duration errors cannot score completely missed events",
         "No source SSP fitting, no new checkpoint selection or historical P95 recalibration",
         "Daily-mean native TAS same-pixel episodes are not spatial heatwave objects",
         "2040/2050 and two SSP pathways are repeated correlated measurements within the same GCM"]}

def main():
    p=argparse.ArgumentParser()
    for key in ("historical","metadata","arm-dir","reference-2040","reference-2050","original-v542","output"):
        p.add_argument("--"+key,required=True)
    a=vars(p.parse_args());out=Path(a["output"])
    if out.exists():raise FileExistsError("Original episode robustness archive is immutable")
    frozen=inspect_frozen(a["historical"],a["metadata"],a["arm_dir"])
    catalog,source_sha=read_catalog()
    report=analyze(frozen,select_pairs(catalog,source_sha,max_models=12),
        json.loads(Path(a["reference_2040"]).read_text()),
        json.loads(Path(a["reference_2050"]).read_text()),
        json.loads(Path(a["original_v542"]).read_text()))
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    comparisons=[]
    for year in YEARS:
        for scenario in SSPS:
            cell=[r for r in report["records"] if r["year"]==year and r["scenario"]==scenario]
            persistence=next(r for r in cell if r["model"]=="persistence")
            f1=[r for r in cell if r["model"]=="fno" and r["historical_multiplier"]==1]
            for policy in POLICIES:
                p_rec=persistence["policies"][policy]["episode_recall"]
                f_rec=summarize([{"v":r["policies"][policy]["episode_recall"]} for r in f1],"v")
                comparisons.append({"year":year,"scenario":scenario,"policy":policy,
                    "persistence_minus_fno_1x_episode_recall_pp":None if p_rec is None or f_rec is None else 100*(p_rec-f_rec)})
    print(json.dumps({"status":STATUS,"records":len(report["records"]),
        "original_v542_reproduced":True,"scenario_policy_Recall_gaps":comparisons},indent=2))
if __name__=="__main__":main()
