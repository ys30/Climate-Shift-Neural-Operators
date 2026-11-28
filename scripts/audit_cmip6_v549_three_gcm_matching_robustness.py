"""E1 v5.49 source-locked three-GCM episode matching-policy robustness audit.

No interpolation, training, reweighting, or climate-model pooling.
Original v5.46 / v5.47 / v5.48 source archives are required, including
within-GCM exact reproduction of original v5.40 / v5.41 / v5.42 episodes.
Only 3 independent GCM members; 12 GCM-year-SSP cells are correlated.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean

STATUS="v549_three_GCM_matching_robustness_original_frozen"
POLICIES=("greedy_0","optimal_0","optimal_shift1")
YEARS=(2040,2050)
SCENARIOS=("ssp245","ssp585")
SEEDS=(11,22,33)
SOURCES={
 "AWI":("AWI-CM-1-1-MR","v546_AWI_frozen_2040_2050_episode_matching_robustness",46176510328,
        "original_v540_zero_tolerance_episode_metrics_reproduced"),
 "BCC":("BCC-CSM2-MR","v547_BCC_frozen_2040_2050_native_noleap_matching_robustness",46179190363,
        "original_v541_zero_tolerance_episode_metrics_reproduced"),
 "CAMS":("CAMS-CSM1-0","v548_CAMS_frozen_2040_2050_native_matching_robustness",46189482368,
         "original_v542_zero_tolerance_episode_metrics_reproduced"),
}
FIELDS=("episode_recall","episode_precision","fragmentation_rate",
        "mean_matched_interior_duration_bias_days","mean_matched_interior_duration_absolute_error_days",
        "mean_matched_interior_onset_lag_days")
RATES={"episode_recall","episode_precision","fragmentation_rate"}

def validated(name,d):
    gcm,status,run,gate=SOURCES[name]
    if (d.get("status")!=status or d.get("source_model")!=gcm
        or d.get("independent_GCM_count")!=1
        or d.get("years")!=list(YEARS) or d.get("scenarios")!=list(SCENARIOS)
        or d.get("original_frozen_checkpoint_count")!=18
        or len(d.get("original_frozen_checkpoint_sha",{}))!=18
        or d.get("original_three_day_event_day_metrics_reproduced") is not True
        or d.get(gate) is not True or d.get("ssp_fitted") is not False
        or d.get("policies")!=list(POLICIES)):
        raise ValueError("Original independent GCM source or zero-tolerance SHA gate changed: "+name)
    rows=d.get("records",[])
    expected={(y,s,"persistence",None,None) for y in YEARS for s in SCENARIOS}
    expected|={(y,s,"fno",multiplier,seed) for y in YEARS for s in SCENARIOS
               for multiplier in (1,4) for seed in SEEDS}
    identities={(r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"]) for r in rows}
    if len(rows)!=28 or identities!=expected:
        raise ValueError("Missing, duplicate or changed original GCM-year-SSP and seed entries")
    for r in rows:
        if set(r.get("policies",{}))!=set(POLICIES):
            raise ValueError("Incomplete three-policy original source")
        for p in POLICIES:
            metrics=r["policies"][p]
            for field in FIELDS:
                v=metrics.get(field)
                if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v)):
                    raise ValueError("Nonfinite episode metric "+name+"/"+field)
                if v is not None and field in RATES and not 0<=v<=1:
                    raise ValueError("Episode Recall, Precision or fragmentation outside [0,1]")
            matched=metrics.get("area_weighted_matched_episodes")
            obs=metrics.get("area_weighted_observed_episodes")
            pred=metrics.get("area_weighted_forecast_episodes")
            interior=metrics.get("area_weighted_matched_interior_episodes")
            if (any(v is None or isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v) for v in
                    (matched,obs,pred,interior))
                or min(matched,obs,pred,interior)<0 or matched>min(obs,pred)+1e-5 or interior>matched+1e-5):
                raise ValueError("Original episode counts inconsistent")
            if obs and metrics["episode_recall"] is not None and not math.isclose(
                  matched/obs,metrics["episode_recall"],abs_tol=1e-6):
                raise ValueError("Episode source recall changed")
            if pred and metrics["episode_precision"] is not None and not math.isclose(
                  matched/pred,metrics["episode_precision"],abs_tol=1e-6):
                raise ValueError("Episode source precision changed")
        # Maximum cardinality cannot match fewer episodes than original greedy,
        # and ±1 day matching cannot remove eligible strict overlap edges.
        for p in ("optimal_0","optimal_shift1"):
            if (r["policies"][p]["area_weighted_matched_episodes"]+1e-5 <
                r["policies"]["greedy_0"]["area_weighted_matched_episodes"]):
                raise ValueError("Optimal match coverage lower than greedy")
        if (r["policies"]["optimal_shift1"]["area_weighted_matched_episodes"]+1e-5 <
            r["policies"]["optimal_0"]["area_weighted_matched_episodes"]):
            raise ValueError("One-day tolerance unexpectedly reduces matched episode count")
    return rows

def seed_mean(rows,p,field):
    if len(rows)!=3:raise ValueError("Each FNO arm must retain three original seeds")
    values=[r["policies"][p][field] for r in rows]
    if any(v is None for v in values):return None
    return float(mean(values))

def compare(a,b,scale=1):
    return None if a is None or b is None else scale*(a-b)

def summarize_sign(rows,field):
    values=[r[field] for r in rows]
    return {"positive":sum(v is not None and v>1e-9 for v in values),
        "negative":sum(v is not None and v< -1e-9 for v in values),
        "equal":sum(v is not None and abs(v)<=1e-9 for v in values),
        "undefined":sum(v is None for v in values)}

def audit(inputs):
    if set(inputs)!=set(SOURCES):
        raise ValueError("Exactly three independent original source GCM archives required")
    archives={name:validated(name,inputs[name]) for name in SOURCES}
    pairs=[]
    for name in SOURCES:
        for year in YEARS:
            for scenario in SCENARIOS:
                data=[r for r in archives[name] if r["year"]==year and r["scenario"]==scenario]
                persist=next(r for r in data if r["model"]=="persistence")
                standard=[r for r in data if r["model"]=="fno" and r["historical_multiplier"]==1]
                weighted=[r for r in data if r["model"]=="fno" and r["historical_multiplier"]==4]
                for p in POLICIES:
                    pr=persist["policies"][p]
                    one={k:seed_mean(standard,p,k) for k in FIELDS}
                    four={k:seed_mean(weighted,p,k) for k in FIELDS}
                    pairs.append({"gcm":name,"year":year,"scenario":scenario,"policy":p,
                        "persistence_episode_recall":pr["episode_recall"],
                        "fno_1x_episode_recall":one["episode_recall"],
                        "fno_4x_episode_recall":four["episode_recall"],
                        "persistence_minus_fno_1x_recall_pp":compare(pr["episode_recall"],one["episode_recall"],100),
                        "fno_4x_minus_1x_recall_pp":compare(four["episode_recall"],one["episode_recall"],100),
                        "fno_1x_minus_persistence_fragmentation_pp":compare(
                           one["fragmentation_rate"],pr["fragmentation_rate"],100),
                        "fno_1x_minus_persistence_duration_bias_days":compare(
                           one["mean_matched_interior_duration_bias_days"],
                           pr["mean_matched_interior_duration_bias_days"]),
                        "fno_4x_minus_1x_duration_bias_days":compare(
                           four["mean_matched_interior_duration_bias_days"],
                           one["mean_matched_interior_duration_bias_days"]),
                        "fno_1x_interior_matched_seeds_defined":sum(
                           r["policies"][p]["mean_matched_interior_duration_bias_days"] is not None for r in standard),
                        "fno_4x_interior_matched_seeds_defined":sum(
                           r["policies"][p]["mean_matched_interior_duration_bias_days"] is not None for r in weighted)})
    if len(pairs)!=36:raise ValueError("Missing expected 3 GCM x 4 correlated scenarios x 3 matching policies")
    findings={}
    for policy in POLICIES:
        r=[v for v in pairs if v["policy"]==policy]
        findings[policy]={field:summarize_sign(r,field) for field in (
            "persistence_minus_fno_1x_recall_pp",
            "fno_4x_minus_1x_recall_pp",
            "fno_1x_minus_persistence_fragmentation_pp",
            "fno_1x_minus_persistence_duration_bias_days",
            "fno_4x_minus_1x_duration_bias_days")}
    gcm=[]
    for name in SOURCES:
        for policy in POLICIES:
            r=[v for v in pairs if v["gcm"]==name and v["policy"]==policy]
            gcm.append({"gcm":name,"policy":policy,"correlated_year_SSP_cells":4,
               "mean_persistence_recall_advantage_pp":float(mean([
                   v["persistence_minus_fno_1x_recall_pp"] for v in r
                   if v["persistence_minus_fno_1x_recall_pp"] is not None]))
                if any(v["persistence_minus_fno_1x_recall_pp"] is not None for v in r) else None})
    return {"status":STATUS,"independent_GCM_members":3,
        "correlated_GCM_year_SSP_cells":12,"paired_policy_comparisons":36,
        "original_seed_and_persistence_source_rows":84,"original_Historical_frozen_checkpoints":54,
        "original_episode_greedy_reference_reproduced_for_all_GCMs":True,
        "no_SSP_refitting":True,"source_runs":{k:SOURCES[k][2] for k in SOURCES},
        "policies":list(POLICIES),"original_84_source_rows":[{"gcm":g,**r} for g in SOURCES for r in archives[g]],
        "paired_36_policy_cells":pairs,"GCM_policy_summaries":gcm,"policy_direction_counts":findings,
        "limitations":[
          "Three independent climate models, not 36 independent policies, 12 scenarios or 84 model seeds",
          "One-day tolerance shifts candidate episode overlaps only; raw forecasts remain unchanged",
          "The greedy and optimal matching conventions are operational matching rules, not causal mechanisms",
          "Episode fragmentation may change when relaxed candidate matching changes the definition",
          "Duration bias is conditional on matched, uncensored interior events only",
          "Simulated daily mean TAS single-pixel runs are not spatial heatwave objects or observed tasmax",
          "This post hoc sensitivity is exploratory; no inferential p-values"]}

def write(result,output):
    out=Path(output)
    if out.exists():raise FileExistsError("Refuse to replace source-verified matching comparison")
    out.mkdir(parents=True)
    (out/"v549_three_GCM_matching_robustness.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for name,key in (("v549_36_matching_policy_cases.csv","paired_36_policy_cells"),
                     ("v549_9_GCM_policy_summary.csv","GCM_policy_summaries")):
        rows=result[key]
        with (out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    md=["# E1 v5.49 — Three independent GCM matching-robustness audit","",
        "Paired outcome direction counts by identical per-GCM matching policy. Source: original v5.46 AWI, v5.47 BCC, v5.48 CAMS frozen forecast archives. Only 3 GCMs are independent.","",
        "| Matching policy | Recall gap Persistence > FNO 1× | FNO 4× Recall gain | Standard FNO higher fragmentation | Standard FNO more positive duration bias |",
        "|---|---|---|---|---|"]
    for p in POLICIES:
        counts=result["policy_direction_counts"][p]
        def cell(k):
            r=counts[k]
            return f"{r['positive']} positive / {r['negative']} negative / {r['undefined']} undefined"
        md.append(f"| {p} | {cell('persistence_minus_fno_1x_recall_pp')} | {cell('fno_4x_minus_1x_recall_pp')} | {cell('fno_1x_minus_persistence_fragmentation_pp')} | {cell('fno_1x_minus_persistence_duration_bias_days')} |")
    md+=["","The conditional duration metric applies only to interior, successfully matched episodes, not undetected events; sign and magnitudes may differ under different matching policy. Native daily mean TAS episodes are single-pixel temporal runs and do not imply observed heatwave duration.", ""]
    (out/"E1_v549_matching_robustness_paper_evidence.md").write_text("\n".join(md))

def main():
    p=argparse.ArgumentParser()
    for name in SOURCES:p.add_argument("--"+name.lower(),required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    out=audit({name:json.loads(Path(getattr(a,name.lower())).read_text()) for name in SOURCES})
    write(out,a.output_dir)
    print(json.dumps({"status":STATUS,"independent_GCM_members":3,"paired_policy_comparisons":36,
                      "policy_direction_counts":out["policy_direction_counts"]},indent=2))
if __name__=="__main__":main()
