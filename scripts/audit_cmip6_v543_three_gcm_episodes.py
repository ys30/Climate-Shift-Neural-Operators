"""E1 v5.43: three independently sourced GCM single-pixel episode audit.

Inputs: successful original v5.40 AWI, v5.41 BCC, v5.42 CAMS archives.
Never combine native pixels or treat SSPs/years/neural seeds as independent GCMs.
Episode duration bias is defined ONLY for matched uncensored interior episodes;
do not confuse it with event-day duration-threshold Recall.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean

STATUS="v543_three_GCM_two_year_frozen_native_episode_audit"
SOURCES={
    "AWI":("AWI-CM-1-1-MR","v540_AWI_2040_2050_frozen_same_pixel_episode_matching",46123378926),
    "BCC":("BCC-CSM2-MR","v541_BCC_2040_2050_frozen_native_noleap_same_pixel_episode_matching",46167917947),
    "CAMS":("CAMS-CSM1-0","v542_CAMS_2040_2050_frozen_native_same_pixel_episode_matching",46169026651),
}
YEARS=(2040,2050)
SSPS=("ssp245","ssp585")
SEEDS=(11,22,33)
METRICS=(
    "episode_recall","episode_precision","fragmentation_rate",
    "mean_matched_interior_duration_bias_days",
    "mean_matched_interior_duration_absolute_error_days",
    "mean_matched_interior_onset_lag_days",
    "three_day_event_day_recall","three_day_event_day_precision",
)
COUNTS=(
    "area_weighted_observed_episodes","area_weighted_forecast_episodes",
    "area_weighted_matched_episodes","area_weighted_fragmented_true_episodes",
    "area_weighted_matched_interior_episodes",
    "area_weighted_boundary_censored_true_episodes",
    "area_weighted_boundary_censored_predicted_episodes",
)
RATE_METRICS={"episode_recall","episode_precision","fragmentation_rate",
              "three_day_event_day_recall","three_day_event_day_precision"}
DURATION_METRICS={"mean_matched_interior_duration_bias_days",
                  "mean_matched_interior_duration_absolute_error_days",
                  "mean_matched_interior_onset_lag_days"}
COUNT_TOL=1e-5

def number(value,name,allow_none=False,nonnegative=False):
    if value is None:
        if allow_none:return None
        raise ValueError("Missing numeric "+name)
    if isinstance(value,bool) or not isinstance(value,(int,float)) or not math.isfinite(value):
        raise ValueError("Nonfinite or invalid "+name)
    value=float(value)
    if nonnegative and value<0:
        raise ValueError("Negative original area-weighted "+name)
    return value

def verified(g,source):
    gcm,status,run=SOURCES[g]
    if (source.get("status")!=status or source.get("source_model")!=gcm
        or source.get("independent_GCM_count")!=1
        or source.get("years")!=list(YEARS)
        or source.get("scenarios")!=list(SSPS)
        or source.get("three_day_reference_reproduced") is not True
        or source.get("ssp_fitted") is not False
        or source.get("original_frozen_checkpoint_count")!=18
        or len(source.get("original_frozen_checkpoint_sha",{}))!=18):
        raise ValueError("Historical frozen source or original three-day score gate changed for "+g)
    rows=source.get("records",[])
    expected={(y,s,"persistence",None,None) for y in YEARS for s in SSPS}
    expected|={(y,s,"fno",weight,seed) for y in YEARS for s in SSPS
               for weight in (1,4) for seed in SEEDS}
    observed={(r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"])
              for r in rows}
    if len(rows)!=28 or expected!=observed:
        raise ValueError("Missing, duplicate, or unexpected original seed/episode rows in "+g)
    for r in rows:
        for k in COUNTS:
            number(r.get(k),k,nonnegative=True)
        for k in METRICS:
            x=number(r.get(k),k,allow_none=True)
            if x is not None and k in RATE_METRICS and not 0<=x<=1:
                raise ValueError("Invalid event Recall/Precision or fragmentation rate "+g+"/"+k)
            if x is not None and k=="mean_matched_interior_duration_absolute_error_days" and x<0:
                raise ValueError("Negative duration absolute error")
        observed_count=r["area_weighted_observed_episodes"]
        forecast_count=r["area_weighted_forecast_episodes"]
        matched=r["area_weighted_matched_episodes"]
        fragmented=r["area_weighted_fragmented_true_episodes"]
        interior=r["area_weighted_matched_interior_episodes"]
        if (matched>min(observed_count,forecast_count)+COUNT_TOL
            or fragmented>observed_count+COUNT_TOL
            or interior>matched+COUNT_TOL
            or r["area_weighted_boundary_censored_true_episodes"]>observed_count+COUNT_TOL
            or r["area_weighted_boundary_censored_predicted_episodes"]>forecast_count+COUNT_TOL):
            raise ValueError("Original matched/censored episode support inconsistent")
        for field,denominator in (
            ("episode_recall",observed_count),
            ("fragmentation_rate",observed_count),
            ("episode_precision",forecast_count),
        ):
            if (denominator<=COUNT_TOL)!=(r[field] is None):
                raise ValueError("Missing/undefined episode rate denominator mismatch: "+field)
        if observed_count>COUNT_TOL:
            for field,numer in (("episode_recall",matched),("fragmentation_rate",fragmented)):
                if not math.isclose(r[field],numer/observed_count,abs_tol=1e-6,rel_tol=0):
                    raise ValueError("Episode recall/fragmentation has changed")
        if forecast_count>COUNT_TOL and not math.isclose(
           r["episode_precision"],matched/forecast_count,abs_tol=1e-6,rel_tol=0):
            raise ValueError("Episode precision has changed")
        for field in DURATION_METRICS:
            if (interior<=COUNT_TOL)!=(r[field] is None):
                raise ValueError("Uncensored matched-event support disagrees with duration/onset metric")
        if interior>COUNT_TOL and abs(r["mean_matched_interior_duration_bias_days"])>(
           r["mean_matched_interior_duration_absolute_error_days"]+1e-5):
            raise ValueError("Signed duration bias exceeds mean absolute duration error")
    for year in YEARS:
        for scenario in SSPS:
            cell=[r for r in rows if r["year"]==year and r["scenario"]==scenario]
            values=[r["area_weighted_observed_episodes"] for r in cell]
            if max(values)-min(values)>1e-6*max(1,max(values)):
                raise ValueError("Observed episodes differ across original forecasts")
    return rows

def avg(rows,field):
    values=[r[field] for r in rows]
    if len(values)!=3:raise ValueError("Original three neural seeds missing")
    # Do not silently drop an undefined score, which would change the seed sample.
    if any(v is None for v in values):return None
    return float(mean(values))

def delta(a,b):
    return None if a is None or b is None else float(a-b)

def paired_sign(rows,field):
    vals=[r[field] for r in rows]
    return {
        "defined":sum(v is not None for v in vals),
        "positive":sum(v is not None and v>1e-9 for v in vals),
        "negative":sum(v is not None and v< -1e-9 for v in vals),
        "equal":sum(v is not None and abs(v)<=1e-9 for v in vals),
        "undefined":sum(v is None for v in vals),
    }

def audit(inputs):
    if set(inputs)!=set(SOURCES):
        raise ValueError("Require exactly three source-verified independent GCM member archives")
    original=[]
    for g in SOURCES:
        original.extend({"gcm":g,**r} for r in verified(g,inputs[g]))
    if len(original)!=84:
        raise ValueError("Three original GCMs must have 84 source rows")
    cells=[]
    for g in SOURCES:
        for year in YEARS:
            for scenario in SSPS:
                group=[r for r in original if (r["gcm"],r["year"],r["scenario"])==(g,year,scenario)]
                p=next(r for r in group if r["model"]=="persistence")
                f1=[r for r in group if r["model"]=="fno" and r["historical_multiplier"]==1]
                f4=[r for r in group if r["model"]=="fno" and r["historical_multiplier"]==4]
                if len(f1)!=3 or len(f4)!=3:
                    raise ValueError("Missing original FNO seeds")
                rec={"gcm":g,"year":year,"scenario":scenario,
                     "persistence_observed_episodes_native_weighted":p["area_weighted_observed_episodes"]}
                for field in METRICS:
                    rec["persistence_"+field]=p[field]
                    rec["fno_1x_"+field]=avg(f1,field)
                    rec["fno_4x_"+field]=avg(f4,field)
                rec["persistence_minus_fno_1x_episode_recall_pp"]=None if (
                    delta(p["episode_recall"],avg(f1,"episode_recall")) is None
                ) else 100*delta(p["episode_recall"],avg(f1,"episode_recall"))
                rec["fno_4x_minus_1x_episode_recall_pp"]=None if (
                    delta(avg(f4,"episode_recall"),avg(f1,"episode_recall")) is None
                ) else 100*delta(avg(f4,"episode_recall"),avg(f1,"episode_recall"))
                rec["fno_1x_minus_persistence_fragmentation_pp"]=None if (
                    delta(avg(f1,"fragmentation_rate"),p["fragmentation_rate"]) is None
                ) else 100*delta(avg(f1,"fragmentation_rate"),p["fragmentation_rate"])
                rec["fno_4x_minus_1x_fragmentation_pp"]=None if (
                    delta(avg(f4,"fragmentation_rate"),avg(f1,"fragmentation_rate")) is None
                ) else 100*delta(avg(f4,"fragmentation_rate"),avg(f1,"fragmentation_rate"))
                rec["fno_1x_minus_persistence_duration_bias_days"]=delta(
                    avg(f1,"mean_matched_interior_duration_bias_days"),
                    p["mean_matched_interior_duration_bias_days"])
                rec["fno_4x_minus_1x_duration_bias_days"]=delta(
                    avg(f4,"mean_matched_interior_duration_bias_days"),
                    avg(f1,"mean_matched_interior_duration_bias_days"))
                rec["fno_1x_interior_matched_seed_count"]=sum(
                    r["area_weighted_matched_interior_episodes"]>COUNT_TOL for r in f1)
                rec["fno_4x_interior_matched_seed_count"]=sum(
                    r["area_weighted_matched_interior_episodes"]>COUNT_TOL for r in f4)
                cells.append(rec)
    if len(cells)!=12:raise ValueError("Exactly twelve paired GCM-year-SSP cells required")
    directional={
       "persistence_recall_advantage":paired_sign(cells,"persistence_minus_fno_1x_episode_recall_pp"),
       "fno_4x_recall_gain":paired_sign(cells,"fno_4x_minus_1x_episode_recall_pp"),
       "fno_1x_fragmentation_increase_vs_persistence":paired_sign(cells,"fno_1x_minus_persistence_fragmentation_pp"),
       "fno_4x_fragmentation_change_vs_1x":paired_sign(cells,"fno_4x_minus_1x_fragmentation_pp"),
       "fno_1x_duration_bias_change_vs_persistence":paired_sign(cells,"fno_1x_minus_persistence_duration_bias_days"),
       "fno_4x_duration_bias_change_vs_1x":paired_sign(cells,"fno_4x_minus_1x_duration_bias_days"),
    }
    gcm_summary=[]
    for g in SOURCES:
        rows=[r for r in cells if r["gcm"]==g]
        rec={"gcm":g,"correlated_GCM_year_SSP_cases":4}
        for field in ("persistence_minus_fno_1x_episode_recall_pp",
                      "fno_4x_minus_1x_episode_recall_pp",
                      "fno_1x_minus_persistence_fragmentation_pp",
                      "fno_1x_minus_persistence_duration_bias_days"):
            vals=[r[field] for r in rows if r[field] is not None]
            rec[field+"_mean_descriptive"]=float(mean(vals)) if vals else None
            rec[field+"_defined_case_count"]=len(vals)
        gcm_summary.append(rec)
    return {"status":STATUS,
            "independent_GCM_count":3,
            "GCM_year_SSP_cells":12,
            "original_seed_and_persistence_episode_rows":84,
            "original_historical_frozen_checkpoints":54,
            "original_three_day_event_day_metrics_reproduced_for_all_GCMs":True,
            "future_SSP_used_for_training":False,
            "original_source_runs":{g:SOURCES[g][2] for g in SOURCES},
            "original_84_episode_rows":original,
            "paired_12_GCM_year_SSP_episode_findings":cells,
            "three_independent_GCM_descriptive_summaries":gcm_summary,
            "direction_counts":directional,
            "limitations":[
              "Exactly 3 independent climate-model members; 12 scenario cells and 84 rows are correlated within members",
              "Three neural seeds are repeated initialization, NOT independent GCM members",
              "Native-grid per-pixel TAS runs are not contiguous multi-pixel heatwave objects",
              "Greedy one-to-one same-pixel positive overlap is a fixed matching convention, not a uniquely optimal climate event matcher",
              "Censored window-edge episodes can count for detection but are excluded from duration/onset bias",
              "Duration bias is conditional on interior MATCHED episodes and may have selection bias; unmatched episodes do not have duration bias",
              "Unmatched/undefined rates are not imputed; partial undefined seed averages remain missing",
              "Daily-mean TAS simulated future SSP source, not tasmax or observed hazard",
              "Exploratory post hoc follow-up after reviewing original event-day results; no significance claims"]}

def write(report,output):
    out=Path(output)
    if out.exists():raise FileExistsError("Do not overwrite evidence audit directory")
    out.mkdir(parents=True)
    (out/"v543_three_GCM_episode_audit.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    for name,key in (("v543_84_original_seed_episode_rows.csv","original_84_episode_rows"),
                     ("v543_12_paired_episode_cases.csv","paired_12_GCM_year_SSP_episode_findings"),
                     ("v543_three_GCM_episode_summary.csv","three_independent_GCM_descriptive_summaries")):
        with (out/name).open("w",newline="",encoding="utf-8") as f:
            rows=report[key]; w=csv.DictWriter(f,fieldnames=list(rows[0]))
            w.writeheader();w.writerows(rows)
    summary=report["direction_counts"]
    lines=["# E1 v5.43 three original GCM matched-episode audit","",
           "The analysis combines three **independently simulated CMIP6 model members** but only in descriptive GCM-by-GCM contrasts. AWI, BCC and CAMS retain their own native grids and Historical-only local monthly P95. Archived source runs validated original three-day event-DAY Recall/Precision and 54 immutable checkpoints; 84 input rows are original Persistence and FNO 1×/4× three-seed forecasts over 12 correlated GCM-year-SSP cells.","",
           "| Paired outcome | Positive | Negative | Equal | Undefined |",
           "|---|---:|---:|---:|---:|"]
    for name,item in summary.items():
        lines.append(f"| {name} | {item['positive']} | {item['negative']} | {item['equal']} | {item['undefined']} |")
    lines+=["","No signed effects are assumed from the previous event-day results; explicitly compare full 12-cell CSV and 3-GCM GCM-level summary.","",
      "**Important:** same-pixel temporally contiguous episodes only; not tracked spatial heatwave objects, nor tasmax or observed heat-health exposure. 2040/2050 and SSP245/585 are repeated correlated measurements within each GCM. No p-values from daily-pixel or neural-seed pseudo-replication. Interior matched episode duration bias is conditional on events having been matched and fully within the 91-day window; it cannot measure the duration of completely missed events.","",
      "Source runs: "+", ".join(f"{g} #{SOURCES[g][2]}" for g in SOURCES),""]
    (out/"E1_v543_episode_manuscript_evidence.md").write_text("\n".join(lines))

def main():
    p=argparse.ArgumentParser()
    for g in SOURCES:p.add_argument("--"+g.lower(),required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    inputs={g:json.loads(Path(getattr(a,g.lower())).read_text()) for g in SOURCES}
    result=audit(inputs)
    write(result,a.output_dir)
    print(json.dumps({"status":STATUS,"independent_GCM_count":3,
                      "source_episode_rows":84,"scenario_cells":12,
                      "direction_counts":result["direction_counts"]},indent=2))
if __name__=="__main__":main()
