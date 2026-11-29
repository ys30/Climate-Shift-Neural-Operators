"""E1 v5.55: source-locked CAMS physical temporal breaks vs matching-graph links.

The physical split statistic is computed only from the unchanged daily predicted
temperature-mask and true run intervals. Strict overlap segments are identical
to v5.46 greedy fragmentation; ±1-day candidates are separately labeled and
must not be interpreted as physical breaks or a new physical prediction.
"""
from __future__ import annotations
import argparse,json,math
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v540_awi_episode_objects import segments
from scripts.evaluate_cmip6_v546_awi_matching_robustness import (
    match_one_pixel_robust,diagnostic_robust,POLICIES)
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen,manifest_for_CAMS
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import real_future_91,fixed_prediction
from scripts.audit_cmip6_catalog import read_catalog,select_pairs
from scripts.evaluate_cmip6_v548_cams_matching_robustness import analyze as verify_original_v548
from scripts.evaluate_cmip6_v534_awi_duration_sensitivity import (
    event,check_match,summarize,YEARS,SSPS,SEEDS,WEIGHTS)

STATUS="v555_CAMS_frozen_physical_run_splits_vs_candidate_links"
METRICS=("area_weighted_observed_episodes",
         "physical_strict_split_fraction",
         "physical_internal_gap_fraction",
         "physical_internal_gap_days_per_observed_episode",
         "physical_forecast_hot_coverage_on_reference_episode_days",
         "strict_candidate_multi_link_fraction",
         "relaxed_candidate_multi_link_fraction",
         "relaxed_new_candidate_multi_link_fraction",
         "strict_candidate_links_per_observed_episode",
         "relaxed_candidate_links_per_observed_episode")

def run_stats(truth,pred):
    """For one pixel, no matching-pair assignment affects physical statistics."""
    truth=np.asarray(truth,dtype=bool);pred=np.asarray(pred,dtype=bool)
    if truth.ndim!=1 or pred.shape!=truth.shape or truth.size!=91:
        raise ValueError("Native same-pixel 91-day masks required")
    t=segments(truth);p=segments(pred)
    strict=match_one_pixel_robust(t,p,"optimal_0")
    relaxed=match_one_pixel_robust(t,p,"optimal_shift1")
    sums=dict(observed=len(t),strict_split=0,internal_gap_events=0,
        internal_gap_days=0,observed_episode_days=0,pred_hot_episode_days=0,
        strict_multilink=0,relaxed_multilink=0,relaxed_new_multilink=0,
        strict_link_edges=0,relaxed_link_edges=0)
    for a,b in t:
        strict_edges=[j for j,(c,d) in enumerate(p) if min(b,d)>max(a,c)]
        relaxed_edges=[]
        for j,(c,d) in enumerate(p):
            if any(min(b,d+delta)>max(a,c+delta) for delta in (-1,0,1)):
                relaxed_edges.append(j)
        # A physical reference episode can be interrupted by forecast mask gaps
        # despite having only one qualifying predicted >=3d episode.
        local=pred[a:b]
        internal=np.flatnonzero(local)
        gap_days=int(np.count_nonzero(~local[internal[0]:internal[-1]+1])) if len(internal)>=2 else 0
        sums["internal_gap_days"]+=gap_days
        sums["internal_gap_events"]+=int(gap_days>0)
        sums["observed_episode_days"]+=b-a
        sums["pred_hot_episode_days"]+=int(np.count_nonzero(local))
        sums["strict_split"]+=int(len(strict_edges)>=2)
        sums["strict_multilink"]+=int(len(strict_edges)>=2)
        sums["relaxed_multilink"]+=int(len(relaxed_edges)>=2)
        sums["relaxed_new_multilink"]+=int(len(relaxed_edges)>=2 and len(strict_edges)<2)
        sums["strict_link_edges"]+=len(strict_edges)
        sums["relaxed_link_edges"]+=len(relaxed_edges)
    assert sums["strict_split"]==strict["fragmented_truth"]
    assert sums["relaxed_multilink"]==relaxed["fragmented_truth"]
    assert sums["strict_link_edges"]==strict["overlapping_candidate_edges"]
    assert sums["relaxed_link_edges"]==relaxed["overlapping_candidate_edges"]
    return sums

def diagnostic(pred,target,months,p95,lat):
    if (pred.shape!=target.shape or pred.ndim!=4 or pred.shape[0]!=91
        or pred.shape[1]!=1 or p95.shape!=(12,*pred.shape[2:])
        or np.asarray(months).shape!=(91,)
        or np.asarray(lat).shape!=(pred.shape[2],)):
        raise ValueError("Original native 91-day four-dimensional TAS shape changed")
    if not np.isfinite(pred).all() or not np.isfinite(target).all():
        raise ValueError("Source daily mean TAS missing")
    threshold=p95[np.asarray(months)-1]
    truth=target[:,0]>threshold
    forecast=pred[:,0]>threshold
    latitude_weights=np.cos(np.deg2rad(lat))
    if np.any(latitude_weights<=0):raise ValueError("Invalid latitude weighting")
    totals={k:0.0 for k in (
        "observed","strict_split","internal_gap_events","internal_gap_days",
        "observed_episode_days","pred_hot_episode_days","strict_multilink",
        "relaxed_multilink","relaxed_new_multilink",
        "strict_link_edges","relaxed_link_edges")}
    for iy in range(truth.shape[1]):
        w=float(latitude_weights[iy])
        for ix in range(truth.shape[2]):
            stats=run_stats(truth[:,iy,ix],forecast[:,iy,ix])
            for k in totals:totals[k]+=w*stats[k]
    n=totals["observed"]
    days=totals["observed_episode_days"]
    return {
        "area_weighted_observed_episodes":n,
        "physical_strict_split_fraction":totals["strict_split"]/n if n else None,
        "physical_internal_gap_fraction":totals["internal_gap_events"]/n if n else None,
        "physical_internal_gap_days_per_observed_episode":totals["internal_gap_days"]/n if n else None,
        "physical_forecast_hot_coverage_on_reference_episode_days":totals["pred_hot_episode_days"]/days if days else None,
        "strict_candidate_multi_link_fraction":totals["strict_multilink"]/n if n else None,
        "relaxed_candidate_multi_link_fraction":totals["relaxed_multilink"]/n if n else None,
        "relaxed_new_candidate_multi_link_fraction":totals["relaxed_new_multilink"]/n if n else None,
        "strict_candidate_links_per_observed_episode":totals["strict_link_edges"]/n if n else None,
        "relaxed_candidate_links_per_observed_episode":totals["relaxed_link_edges"]/n if n else None,
    }

def require_close(a,b,label):
    if a is None or b is None:
        if a is b:return
        raise ValueError("Changed original undefined statistic: "+label)
    if not math.isclose(float(a),float(b),rel_tol=0,abs_tol=2e-5):
        raise ValueError(f"Changed original strict episode reference {label}: {a} vs {b}")

def analyze(frozen,manifest,refs,original):
    """Re-run exactly v5.48's strictly audited source loop; observer adds metrics."""
    if len(frozen.get("checkpoints",{}))!=18:
        raise ValueError("Require 18 original CAMS Historical-only frozen checkpoint SHA")
    if (original.get("status")!="v548_CAMS_frozen_2040_2050_native_matching_robustness"
        or original.get("original_v542_zero_tolerance_episode_metrics_reproduced") is not True
        or original.get("original_three_day_event_day_metrics_reproduced") is not True
        or original.get("ssp_fitted") is not False):
        raise ValueError("Original source-locked v5.48 archive changed")
    source={(r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"]):r
            for r in original.get("records",[])}
    if len(source)!=28:raise ValueError("Original CAMS source must contain 28 unique frozen rows")
    seen=[]
    def observer(year,scenario,model,multiplier,seed,pred,Y,months,p95,lat,policies,day):
        key=(year,scenario,model,multiplier,seed)
        if key not in source:raise ValueError("Changed original CAMS original per-seed identity")
        original_row=source[key]
        for policy in POLICIES:
            for k in ("episode_recall","episode_precision",
                      "mean_matched_interior_duration_bias_days",
                      "fragmentation_rate","area_weighted_observed_episodes"):
                require_close(policies[policy][k],original_row["policies"][policy][k],
                              f"{key}/{policy}/{k}")
        for k in ("event_day_recall","event_day_precision"):
            require_close(day[k],original_row["three_day_"+k],f"{key}/3day/{k}")
        physical=diagnostic(pred,Y,months,p95,lat)
        for policy in ("greedy_0","optimal_0"):
            require_close(physical["physical_strict_split_fraction"],
                          policies[policy]["fragmentation_rate"],f"{key}/{policy}/strict")
        require_close(physical["relaxed_candidate_multi_link_fraction"],
                      policies["optimal_shift1"]["fragmentation_rate"],f"{key}/shift1")
        seen.append({"year":year,"scenario":scenario,"model":model,
                     "historical_multiplier":multiplier,"seed":seed,**physical})
    # The source evaluator keeps its original order and independently compares
    # frozen outputs to v5.42 and historical 3-day source. Fail closed.
    reproduced=verify_original_v548(frozen,manifest,refs[2040],refs[2050],
                                   {
                                     "status":"v542_CAMS_2040_2050_frozen_native_same_pixel_episode_matching",
                                     "original_frozen_checkpoint_sha":original["original_frozen_checkpoint_sha"],
                                     "three_day_reference_reproduced":True,
                                     "ssp_fitted":False,
                                     "records":[{**{k:v for k,v in row.items() if k!="policies"},
                                                 **row["policies"]["greedy_0"]}
                                                for row in original["records"]]
                                   },observer=observer)
    if len(seen)!=28 or len(reproduced["records"])!=28:
        raise ValueError("Incomplete CAMS source verified physical observation")
    return {"status":STATUS,"source_model":"CAMS-CSM1-0",
        "original_source_run":46208969647,
        "original_historical_checkpoint_sha":reproduced["original_frozen_checkpoint_sha"],
        "original_historical_checkpoint_count":18,
        "original_v548_policies_and_event_day_metrics_reproduced":True,
        "independent_GCM_count":1,"ssp_fitted":False,"years":list(YEARS),
        "scenarios":list(SSPS),"records":seen,
        "metric_definitions":{
          "physical_strict_split_fraction":"Fixed daily-threshold forecast episode segments overlapping >=2 qualifying predicted runs on real same-pixel days",
          "physical_internal_gap_fraction":"Forecast-cold interruption inside a true hot episode, including nonqualifying short predicted runs",
          "relaxed_candidate_multi_link_fraction":"More than one forecast candidate under matching-only +/-1 day tolerance; not a physical split"},
        "limitations":["One CAMS independent GCM; year-SSP repeats are correlated",
                       "Never change original frozen checkpoint data or allow SSP future fitting",
                       "Hot episodes are native daily mean TAS single-pixel runs, not spatially tracked heatwaves"]}

def main():
    a=argparse.ArgumentParser()
    for k in ("historical","metadata","arm-dir","reference-2040","reference-2050","original-v548","output"):
        a.add_argument("--"+k,required=True)
    opts=vars(a.parse_args());out=Path(opts["output"])
    if out.exists():raise FileExistsError("Do not overwrite source-frozen temporal split audit")
    frozen=inspect_frozen(opts["historical"],opts["metadata"],opts["arm_dir"])
    refs={y:json.loads(Path(opts[f"reference_{y}"]).read_text()) for y in YEARS}
    original=json.loads(Path(opts["original_v548"]).read_text())
    catalog,source_sha=read_catalog()
    result=analyze(frozen,select_pairs(catalog,source_sha,max_models=12),refs,original)
    out.parent.mkdir(parents=True,exist_ok=True)
    out.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    groups=[]
    for year in YEARS:
        for scenario in SSPS:
            cell=[r for r in result["records"] if r["year"]==year and r["scenario"]==scenario]
            base=next(r for r in cell if r["model"]=="persistence")
            arm=[r for r in cell if r["model"]=="fno" and r["historical_multiplier"]==1]
            row={"year":year,"scenario":scenario}
            for m in ("physical_strict_split_fraction","physical_internal_gap_fraction",
                      "relaxed_candidate_multi_link_fraction","relaxed_new_candidate_multi_link_fraction"):
                one=summarize([{"v":r[m]} for r in arm],"v")
                row["fno_1x_minus_persistence_"+m+"_pp"]=None if one is None or base[m] is None else 100*(one-base[m])
            groups.append(row)
    print(json.dumps({"status":STATUS,"original_v548_reproduced":True,
        "original_source_rows":28,"four_correlated_conditions":groups},indent=2))
if __name__=="__main__":main()
