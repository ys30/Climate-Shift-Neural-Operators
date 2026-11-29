"""E1 v5.61: source-locked FNO4x-vs-1x physical hot-event continuity response.

Original v5.56 audited independent GCM artifact contains all 84 source rows,
including each member's unchanged three FNO seeds at both frozen loss weights.
No recomputation/SSP fitting/inference from correlated case repetitions.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean
from scripts.audit_cmip6_v556_three_gcm_physical_gaps import SOURCES as ORIGINAL_SOURCES

STATUS="v561_three_GCM_frozen_4x_vs_1x_physical_continuity"
PARENT="v556_three_GCM_physical_temporal_gaps_vs_candidate_links"
GCMS=("AWI","BCC","CAMS")
CONDS=((2040,"ssp245"),(2040,"ssp585"),(2050,"ssp245"),(2050,"ssp585"))
METRICS=(
    ("physical_strict_split_fraction","Strict physical qualifying forecast split difference (pp)"),
    ("physical_internal_gap_fraction","Within-event forecast-cold gap difference (pp)"),
    ("physical_internal_gap_days_per_observed_episode","Forecast internal-gap days per true episode (days)"),
    ("physical_forecast_hot_coverage_on_reference_episode_days","Reference hot-day forecast coverage difference (pp)"),
    ("relaxed_candidate_multi_link_fraction","Matching-only relaxed candidate multilink difference (pp)"),
)
KEY=lambda k:"fno_4x_minus_1x_"+k
RATES={k for k,_ in METRICS if k.endswith("fraction") or k.endswith("coverage_on_reference_episode_days")}

def near(a,b):
    return (a is None and b is None) or (a is not None and b is not None and math.isclose(a,b,abs_tol=1e-7,rel_tol=0))

def check(d):
    if (d.get("status")!=PARENT
        or d.get("source_runs")!={"AWI":46217927662,"BCC":46220082678,"CAMS":46230631995}
        or d.get("independent_GCM_count")!=3
        or d.get("correlated_GCM_year_SSP_cases")!=12
        or d.get("original_frozen_Persistence_and_FNO_seed_rows")!=84
        or d.get("original_historical_only_checkpoint_count")!=54
        or d.get("strict_matching_reproduced_from_v546_v547_v548") is not True
        or d.get("no_future_SSP_fitting") is not True):
        raise ValueError("Exact original v5.56 source-locked physical continuity provenance required")
    cases=d.get("paired_12_physical_gap_cases",[])
    expect={(g,y,s) for g in GCMS for y,s in CONDS}
    if len(cases)!=12 or {(r["gcm"],r["year"],r["scenario"]) for r in cases}!=expect:
        raise ValueError("Require 12 unique original paired GCM×year×SSP cells")
    for r in cases:
        for metric,_ in METRICS:
            k=KEY(metric)
            v=r.get(k)
            a=r.get("fno_4x_"+metric)
            b=r.get("fno_1x_"+metric)
            if any(x is None or isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) for x in (v,a,b)):
                raise ValueError("Undefined or nonfinite original 4x/1x physical contrast: "+k)
            expected=(a-b)*(100 if metric in RATES else 1)
            if not math.isclose(v,expected,rel_tol=0,abs_tol=1e-7):
                raise ValueError("Original 4×-minus-1× contrast is not equal to frozen arm values: "+k)
        if not near(r[KEY("physical_strict_split_fraction")],
                    r[KEY("strict_candidate_multi_link_fraction")]):
            raise ValueError("Strict physical splitting must remain independent of assignment")
    # Cross-check each original FNO 3-seed arm explicitly, not only precomputed means.
    orig=d.get("original_source_rows",[])
    if len(orig)!=84:raise ValueError("Missing original 84 full source rows")
    for r in cases:
        relevant=[z for z in orig if z["gcm"]==r["gcm"] and z["year"]==r["year"] and z["scenario"]==r["scenario"]]
        if len(relevant)!=7:raise ValueError("Original one Persistence + 6 seeded arms incomplete")
        for weight in (1,4):
            seeds=[z for z in relevant if z["model"]=="fno" and z["historical_multiplier"]==weight]
            if {z["seed"] for z in seeds}!={11,22,33}:raise ValueError("Original three Historical-frozen FNO seeds missing")
            for metric,_ in METRICS:
                vals=[z[metric] for z in seeds]
                if any(v is None for v in vals):raise ValueError("Original source seed metric undefined")
                checkmean=r[f"fno_{weight}x_"+metric]
                if not math.isclose(checkmean,mean(vals),abs_tol=1e-8,rel_tol=0):
                    raise ValueError("Paired case metric differs from original three frozen seeds")
    return sorted(cases,key=lambda r:(GCMS.index(r["gcm"]),CONDS.index((r["year"],r["scenario"]))))

def summarize(rows):
    per_gcm=[]
    for g in GCMS:
        four=[r for r in rows if r["gcm"]==g]
        x={"gcm":g,"correlated_year_SSP_conditions":4}
        for metric,_ in METRICS:
            v=[r[KEY(metric)] for r in four]
            x[KEY(metric)+"_mean"]=mean(v)
            x[KEY(metric)+"_min"]=min(v)
            x[KEY(metric)+"_max"]=max(v)
            x[KEY(metric)+"_positive_conditions"]=sum(t>1e-9 for t in v)
            x[KEY(metric)+"_negative_conditions"]=sum(t< -1e-9 for t in v)
        per_gcm.append(x)
    signs={}
    for metric,_ in METRICS:
        vals=[r[KEY(metric)] for r in rows]
        signs[KEY(metric)]={"positive":sum(v>1e-9 for v in vals),
            "negative":sum(v< -1e-9 for v in vals),
            "equal":sum(abs(v)<=1e-9 for v in vals)}
    return per_gcm,signs

def produce(d,folder):
    rows=check(d)
    summary,signs=summarize(rows)
    p=Path(folder)
    if p.exists():raise FileExistsError("Refuse to overwrite immutable original source analysis")
    p.mkdir(parents=True)
    for name,data in (("v561_12_GCM_year_SSP_fno_4x_vs_1x.csv",rows),
                       ("v561_three_GCM_fno_4x_vs_1x_summary.csv",summary)):
        with (p/name).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]));writer.writeheader();writer.writerows(data)
    report={"status":STATUS,"source_parent_audit_run":46231434416,
            "source_runs":d["source_runs"],"independent_GCM_count":3,
            "correlated_cases":12,"original_frozen_seed_rows":84,
            "original_Historical_only_checkpoint_count":54,
            "future_SSP_fitting":False,"case_results":rows,
            "GCM_summaries":summary,"case_direction_counts":signs,
            "warnings":["Only n=3 independent GCMs; year-SSP and seeds are correlated",
              "This is 4× vs 1× historical loss-weight change on original frozen model forecasts, not a new experiment",
              "Lower gap/strict-split fraction and higher true-hot-day coverage may indicate improvement but rates differ",
              "Do not infer causal physical architectural mechanism or population-level significance"]}
    (p/"v561_three_GCM_4x_vs_1x_physical_continuity.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    lines=["# E1 v5.61 — Original frozen 4× versus 1× physical hot-episode continuity","",
      "Source audit: https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46231434416",
      "Only 3 independent CMIP6 model members; within-GCM four year–SSP comparisons are correlated, NOT independent GCMs.","",
      "| Independent GCM | Strict physical split 4×−1× (pp) | Internal forecast-cold gap 4×−1× (pp) | True-hot-episode hot-day coverage 4×−1× (pp) |",
      "|---|---:|---:|---:|"]
    for r in summary:
        def val(key):return f"{r[KEY(key)+'_mean']:+.3f}"
        lines.append(f"| {r['gcm']} | {val('physical_strict_split_fraction')} | {val('physical_internal_gap_fraction')} | {val('physical_forecast_hot_coverage_on_reference_episode_days')} |")
    lines.extend(["","A negative physical split/gap difference or a positive hot-day coverage difference favors the FNO4× weight in the respective diagnostic. These outcomes are empirically computed, not presumed based on previously established episode Recall improvements.","",
                  "FNO4× historical hot-tail weighting comparisons do not alter original Historical-only model checkpoint hashes, GCM-local P95 cutoffs or target forecast periods. Source 84 rows and 54 original checkpoints strictly verified.", ""])
    (p/"E1_v561_4x_vs_1x_manuscript_summary.md").write_text("\n".join(lines))
    print(json.dumps({"status":STATUS,"GCM_summaries":summary,"case_direction_counts":signs},indent=2))
    return report

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--source",required=True)
    parser.add_argument("--output-dir",required=True)
    a=parser.parse_args()
    produce(json.loads(Path(a.source).read_text()),a.output_dir)
if __name__=="__main__":main()
