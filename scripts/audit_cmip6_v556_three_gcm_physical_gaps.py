"""E1 v5.56 three-source original-frozen physical run split vs shifted-candidate audit.

The strict physical hot episode splits and physical forecast-cold gaps depend on
daily exceedance series, NOT optimal/greedy episode matching. No reforecasting.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean

STATUS="v556_three_GCM_physical_temporal_gaps_vs_candidate_links"
SOURCES={
 "AWI":("AWI-CM-1-1-MR","v553_AWI_frozen_physical_run_splits_vs_candidate_links",46217927662),
 "BCC":("BCC-CSM2-MR","v554_BCC_frozen_physical_run_splits_vs_candidate_links",46220082678),
 "CAMS":("CAMS-CSM1-0","v555_CAMS_frozen_physical_run_splits_vs_candidate_links",46230631995),
}
YEARS=(2040,2050)
SCENARIOS=("ssp245","ssp585")
SEEDS=(11,22,33)
FIELDS=(
"physical_strict_split_fraction",
"physical_internal_gap_fraction",
"physical_internal_gap_days_per_observed_episode",
"physical_forecast_hot_coverage_on_reference_episode_days",
"strict_candidate_multi_link_fraction",
"relaxed_candidate_multi_link_fraction",
"relaxed_new_candidate_multi_link_fraction",
"strict_candidate_links_per_observed_episode",
"relaxed_candidate_links_per_observed_episode",
)
RATES={f for f in FIELDS if f.endswith("_fraction") or f.endswith("_coverage_on_reference_episode_days")}
COMPARISONS=(
"physical_strict_split_fraction",
"physical_internal_gap_fraction",
"physical_internal_gap_days_per_observed_episode",
"physical_forecast_hot_coverage_on_reference_episode_days",
"relaxed_candidate_multi_link_fraction",
"relaxed_new_candidate_multi_link_fraction",
)

def assert_near(a,b,label):
    if (a is None)!=(b is None):raise ValueError("Mismatch undefined physical statistic "+label)
    if a is not None and not math.isclose(a,b,rel_tol=0,abs_tol=1.e-7):
        raise ValueError("Mismatch source physical statistic "+label)

def verified(name,d):
    model,status,run=SOURCES[name]
    if (d.get("status")!=status or d.get("source_model")!=model
        or d.get("original_source_run")!={"AWI":46176510328,"BCC":46179190363,"CAMS":46208969647}[name]
        or d.get("original_v"+{"AWI":"546","BCC":"547","CAMS":"548"}[name]+
                 "_policies_and_event_day_metrics_reproduced") is not True
        or d.get("original_historical_checkpoint_count")!=18
        or len(d.get("original_historical_checkpoint_sha",{}))!=18
        or d.get("independent_GCM_count")!=1 or d.get("ssp_fitted") is not False
        or d.get("years")!=list(YEARS) or d.get("scenarios")!=list(SCENARIOS)):
        raise ValueError("Source-frozen original model provenance failed for "+name)
    expected={(y,s,"persistence",None,None) for y in YEARS for s in SCENARIOS}
    expected|={(y,s,"fno",w,seed) for y in YEARS for s in SCENARIOS
               for w in (1,4) for seed in SEEDS}
    rows=d.get("records",[])
    ids={(r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"]) for r in rows}
    if len(rows)!=28 or ids!=expected:raise ValueError("Missing original 28 provenance-locked frozen rows: "+name)
    for r in rows:
        obs=r.get("area_weighted_observed_episodes")
        if not isinstance(obs,(int,float)) or not math.isfinite(obs) or obs<=0:
            raise ValueError("Invalid reference episode denominator")
        for field in FIELDS:
            v=r.get(field)
            if v is not None and (not isinstance(v,(float,int)) or isinstance(v,bool) or not math.isfinite(v)):
                raise ValueError("Nonfinite source physical statistic "+field)
            if v is not None and field in RATES and not 0<=v<=1:
                raise ValueError("Invalid physical fraction or hot-day coverage "+field)
        assert_near(r["physical_strict_split_fraction"],r["strict_candidate_multi_link_fraction"],
                    name+"/strict split = strict candidate multiplicity")
        if r["relaxed_candidate_multi_link_fraction"]+1e-8 < r["strict_candidate_multi_link_fraction"]:
            raise ValueError("Relxed candidate edge set cannot drop strict edges")
        new=r["relaxed_new_candidate_multi_link_fraction"]
        if new is not None and new+1e-8 > r["relaxed_candidate_multi_link_fraction"]:
            raise ValueError(f"New relaxed matching links exceed relaxed total: GCM={name} year={r['year']} SSP={r['scenario']} model={r['model']} weight={r['historical_multiplier']} seed={r['seed']} new={new:.16g} relaxed={r['relaxed_candidate_multi_link_fraction']:.16g} diff={new-r['relaxed_candidate_multi_link_fraction']:.16g}")
        if r["relaxed_candidate_links_per_observed_episode"]+1e-8 < r["strict_candidate_links_per_observed_episode"]:
            raise ValueError("Relaxed links unexpectedly fewer than strict links")
    return rows

def mean_if_defined(records,field):
    if len(records)!=3:raise ValueError("Require all three original FNO neural seeds")
    vals=[r[field] for r in records]
    return None if any(v is None for v in vals) else float(mean(vals))

def audit(sources):
    if set(sources)!=set(SOURCES):raise ValueError("Three independent original source GCMs required")
    data={n:verified(n,sources[n]) for n in SOURCES}
    cases=[]
    for gcm in SOURCES:
        for year in YEARS:
            for scenario in SCENARIOS:
                members=[r for r in data[gcm] if r["year"]==year and r["scenario"]==scenario]
                baseline=next(r for r in members if r["model"]=="persistence")
                one=[r for r in members if r["model"]=="fno" and r["historical_multiplier"]==1]
                four=[r for r in members if r["model"]=="fno" and r["historical_multiplier"]==4]
                result={"gcm":gcm,"year":year,"scenario":scenario}
                for field in FIELDS:
                    v=baseline[field];a=mean_if_defined(one,field);b=mean_if_defined(four,field)
                    result["persistence_"+field]=v
                    result["fno_1x_"+field]=a
                    result["fno_4x_"+field]=b
                    result["fno_1x_minus_persistence_"+field]=None if v is None or a is None else (a-v)*(100 if field in RATES else 1)
                    result["fno_4x_minus_1x_"+field]=None if a is None or b is None else (b-a)*(100 if field in RATES else 1)
                # An invariant physical split fraction cannot reverse under
                # a matching-only candidate shift: a genuine identical array
                # must produce a single number for this physical indicator.
                assert_near(result["fno_1x_minus_persistence_physical_strict_split_fraction"],
                            result["fno_1x_minus_persistence_strict_candidate_multi_link_fraction"],
                            gcm+"/strict fraction")
                cases.append(result)
    if len(cases)!=12:raise ValueError("Require exactly 12 repeated GCM-year-SSP cases")
    keys=["fno_1x_minus_persistence_"+k for k in COMPARISONS]
    summary={}
    for key in keys:
        vals=[r[key] for r in cases]
        summary[key]={
            "positive":sum(v is not None and v>1.e-9 for v in vals),
            "negative":sum(v is not None and v< -1.e-9 for v in vals),
            "equal":sum(v is not None and abs(v)<=1.e-9 for v in vals),
            "undefined":sum(v is None for v in vals)}
    gcm_summary=[]
    for gcm in SOURCES:
        r=[v for v in cases if v["gcm"]==gcm]
        d={"gcm":gcm,"correlated_year_SSP_evaluations":4}
        for key in keys:
            vals=[x[key] for x in r if x[key] is not None]
            d[key+"_mean"]=float(mean(vals)) if vals else None
            d[key+"_min"]=min(vals) if vals else None
            d[key+"_max"]=max(vals) if vals else None
        gcm_summary.append(d)
    return {"status":STATUS,"source_runs":{g:SOURCES[g][2] for g in SOURCES},
        "independent_GCM_count":3,"correlated_GCM_year_SSP_cases":12,
        "original_frozen_Persistence_and_FNO_seed_rows":84,"original_historical_only_checkpoint_count":54,
        "strict_matching_reproduced_from_v546_v547_v548":True,
        "no_future_SSP_fitting":True,
        "original_source_rows":[{"gcm":g,**r} for g in SOURCES for r in data[g]],
        "paired_12_physical_gap_cases":cases,"three_GCM_case_descriptive_summary":gcm_summary,
        "direction_counts":summary,
        "limitations":[
          "Three independent GCM members, not 12 year-SSP scenarios, 84 seeds, pixels or daily records",
          "Strict qualifying split is algorithm-independent but physically descriptive, not a causal architecture mechanism",
          "Intra-reference forecast-cold gaps can involve sub-three-day predicted hot runs",
          "Relaxed multi-link is a changed candidate-graph definition, not physical split",
          "All event series are native same-grid-cell simulated daily-mean TAS, not spatially tracked heatwaves",
          "Only Historical-frozen checkpoint forecasts; no SSP re-fit; exploratory post hoc matching"]}

def save(report,folder):
    folder=Path(folder)
    if folder.exists():raise FileExistsError("Do not overwrite original-frozen evidence")
    folder.mkdir(parents=True)
    (folder/"v556_three_GCM_physical_gaps.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    for filename,which in (("v556_12_GCM_physical_gap_cases.csv","paired_12_physical_gap_cases"),
                            ("v556_three_GCM_physical_gap_summary.csv","three_GCM_case_descriptive_summary")):
        data=report[which]
        with (folder/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    lines=["# E1 v5.56 — Three original-frozen GCM physical forecast interruptions audit","",
           "All statistics are descriptive. Three independent GCM members; each has four correlated year–SSP conditions.","",
           "The strict physical split of qualifying forecast-hot runs is independent of greedy vs optimal assignment, while one-day shifted candidate links are **not** physical splits.","",
           "| GCM | Physical strict split difference (pp) | Internal forecast-cold gap fraction difference (pp) | Relaxed matching multi-link difference (pp) |",
           "|---|---:|---:|---:|"]
    for r in report["three_GCM_case_descriptive_summary"]:
        def val(k):
            v=r["fno_1x_minus_persistence_"+k+"_mean"]
            return "NA" if v is None else f"{v:.3f}"
        lines.append(f"| {r['gcm']} | {val('physical_strict_split_fraction')} | {val('physical_internal_gap_fraction')} | {val('relaxed_candidate_multi_link_fraction')} |")
    lines.extend(["","Effects use the mean of four *correlated* year–SSP cells per GCM, not a confidence interval. Native simulated daily mean TAS single-pixel runs are not regional heatwave objects. No causal claims.",""])
    (folder/"E1_v556_physical_gap_results.md").write_text("\n".join(lines))

def main():
    p=argparse.ArgumentParser()
    for g in SOURCES:p.add_argument("--"+g.lower(),required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    r=audit({g:json.loads(Path(getattr(a,g.lower())).read_text()) for g in SOURCES})
    save(r,a.output_dir)
    print(json.dumps({"status":STATUS,"three_GCM_case_descriptive_summary":
        r["three_GCM_case_descriptive_summary"],"direction_counts":r["direction_counts"]},indent=2))
if __name__=="__main__":main()
