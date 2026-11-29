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
    if len(frozen.get("checkpoints",{}))!=18:
        raise ValueError("Require 18 original CAMS Historical-only frozen checkpoint SHA")
    sha={f"{m}_weight{w}_seed{seed}":v["sha256"] for (m,w,seed),v in frozen["checkpoints"].items()}
    if (original.get("status")!="v548_CAMS_frozen_2040_2050_native_matching_robustness"
        or original.get("source_model")!="CAMS-CSM1-0"
        or original.get("original_frozen_checkpoint_sha")!=sha
        or original.get("original_v542_zero_tolerance_episode_metrics_reproduced") is not True
        or original.get("original_three_day_event_day_metrics_reproduced") is not True
        or original.get("ssp_fitted") is not False
        or len(original.get("records",[]))!=28):
        raise ValueError("Original source-locked v5.48 archive changed")
    original_rows={(r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"]):r
                   for r in original["records"]}
    if len(original_rows)!=28:raise ValueError("Duplicate archived original CAMS seed rows")
    for year in YEARS:
        ref=refs[year]
        if (ref.get("year")!=year or ref.get("source_model")!="CAMS-CSM1-0"
            or ref.get("ssp_fitted") is not False or ref.get("checkpoint_sha")!=sha):
            raise ValueError("Original CAMS three-day event-day SHA gate failed")
    row=manifest_for_CAMS(manifest,frozen)
    import torch
    torch.set_num_threads(1)
    records=[]
    for year in YEARS:
        for scenario in SSPS:
            X,Y,months,metadata=real_future_91(row[scenario]["store"],scenario,frozen,year=year)
            if X.shape!=Y.shape or X.shape!=(91,1,*frozen["shape"]):
                raise ValueError("Original CAMS native 91-day field changed")
            p95=frozen["p95"];latitude=frozen["lat"]
            reference=refs[year]["scenarios"][scenario]
            # Preserve the CAMS verified original per-seed prediction order;
            # do not batch model forwards before evaluating the preceding seed.
            arms=[("persistence",None,None,None)]
            for weight in WEIGHTS:
                for seed in SEEDS:
                    arms.append(("fno",weight+1,seed,weight))
            seed_event={(weight,k):[] for weight in WEIGHTS
                        for k in ("event_day_recall","event_day_precision")}
            for model,multiplier,seed,weight in arms:
                pred=X if model=="persistence" else fixed_prediction(frozen,"fno",weight,seed,X)
                key=(year,scenario,model,multiplier,seed)
                if key not in original_rows:raise ValueError("Missing original v5.48 seeded arm")
                archived=original_rows[key]
                # Reproduce the exact successful v5.48 per-seed metric ordering:
                # greedy diagnostic -> original event-day scores -> optimal
                # diagnostics. New physical gap measures are evaluated only AFTER
                # the three archived policy metrics have been checked.
                greedy=diagnostic_robust(pred,Y,months,p95,latitude,"greedy_0")
                day=event(pred,Y,months,p95,latitude,3)
                checks={"greedy_0":greedy}
                checks["optimal_0"]=diagnostic_robust(pred,Y,months,p95,latitude,"optimal_0")
                checks["optimal_shift1"]=diagnostic_robust(pred,Y,months,p95,latitude,"optimal_shift1")
                for p in POLICIES:
                    old=archived["policies"][p]
                    check=checks[p]
                    for m in ("episode_recall","episode_precision",
                              "mean_matched_interior_duration_bias_days"):
                        require_close(check[m],old[m],f"{key}/{p}/{m}")
                require_close(day["event_day_recall"],archived["three_day_event_day_recall"],f"{key}/event_day_recall")
                require_close(day["event_day_precision"],archived["three_day_event_day_precision"],f"{key}/event_day_precision")
                measured=diagnostic(pred,Y,months,p95,latitude)
                # Strict physical splits must remain unchanged under assignment
                # policy, while relaxed extra links are matching-only.
                for policy in ("greedy_0","optimal_0"):
                    prior=archived["policies"][policy]
                    require_close(measured["physical_strict_split_fraction"],
                                  prior["fragmentation_rate"],f"{key}/{policy}/strict")
                prior=archived["policies"]["optimal_shift1"]
                require_close(measured["relaxed_candidate_multi_link_fraction"],
                              prior["fragmentation_rate"],f"{key}/relaxed")
                require_close(measured["area_weighted_observed_episodes"],
                              prior["area_weighted_observed_episodes"],f"{key}/observed")
                if model=="persistence":
                    for m in ("event_day_recall","event_day_precision"):
                        require_close(day[m],reference["persistence"][m],f"{key}/reference/{m}")
                else:
                    for m in ("event_day_recall","event_day_precision"):
                        seed_event[(multiplier-1,m)].append({"v":day[m]})
                records.append({"year":year,"scenario":scenario,"model":model,
                                "historical_multiplier":multiplier,"seed":seed,**measured})
            for weight in WEIGHTS:
                for m in ("event_day_recall","event_day_precision"):
                    x=summarize(seed_event[(weight,m)],"v")
                    require_close(x,reference["models"]["fno"][str(weight)][m]["mean"],
                                  f"{year}/{scenario}/{weight}/{m}")
    if len(records)!=28:raise ValueError("Missing source-verified 28 original CAMS forecast/seed rows")
    return {"status":STATUS,"source_model":"CAMS-CSM1-0",
        "original_source_run":46208969647,"original_historical_checkpoint_sha":sha,
        "original_historical_checkpoint_count":18,
        "original_v548_policies_and_event_day_metrics_reproduced":True,
        "independent_GCM_count":1,"ssp_fitted":False,"years":list(YEARS),
        "scenarios":list(SSPS),"records":records,
        "metric_definitions":{
          "physical_strict_split_fraction":"Area-weighted proportion of >=3-day same-pixel true episodes intersecting >=2 distinct qualifying >=3-day predicted episodes at identical time indices; independent of matching assignment",
          "physical_internal_gap_fraction":"Area-weighted proportion of >=3-day true episodes with at least one forecast-cold day between first and last forecast-hot day within true episode; does not require qualifying predicted >=3-day runs",
          "physical_internal_gap_days_per_observed_episode":"Area-weighted internal forecast-cold days between first and last forecast-hot days within each true episode, divided by total true episodes",
          "physical_forecast_hot_coverage_on_reference_episode_days":"Forecast-hot native target day share within all true episode days, weighted by cos(latitude)",
          "relaxed_candidate_multi_link_fraction":"Proportion of true episodes connected to >=2 qualifying predicted episodes under +/-1-day shifted candidate edges; this is NOT physical run fragmentation",
          "relaxed_new_candidate_multi_link_fraction":"Proportion of true episodes acquiring >=2 relaxed candidate edges but having <2 strict overlap edges; this isolates relaxation-induced multiple links"},
        "limitations":[
          "Only one CAMS independent GCM; repeated years and SSPs correlated",
          "Physical internal cold gaps measure interruptions within a true hot episode, not necessarily complete forecast hot episode splits",
          "Strict split counts qualifying >=3-day forecast runs; internal gap counts also shorter gaps and partial runs",
          "No changed frozen model predictions, no future SSP fitting or changed historical P95",
          "Daily-mean TAS same-grid-cell events are NOT spatially connected heatwave objects"]}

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
