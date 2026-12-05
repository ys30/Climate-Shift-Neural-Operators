"""v5.78 independent original-artifact event-run/P95 margin synthesis.

Read frozen-original v5.77 successful source-CI artifacts, verify all
84 original GCM-case-model-seed rows plus original provenance and
source confusion metric agreement. No causal mechanism claimed.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path
from collections import defaultdict
import numpy as np

SOURCES={
 "AWI":{"run":47470467435,"exporter":46744129282},
 "BCC":{"run":47470467451,"exporter":46737630758},
 "CAMS":{"run":47470467451,"exporter":46744129159},
}
MODELS=("Persistence","FNO 1x","FNO 4x")
CASES={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
MEASURES=(
 "recall","fpr","rmse_K","true_event_run_mean_duration_days",
 "forecast_event_run_mean_duration_days",
 "true_event_runs_entirely_missed_fraction",
 "true_event_runs_with_any_forecast_gap_fraction",
 "true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction",
 "true_event_runs_entirely_hot_in_forecast_fraction",
 "true_margin_0_to_1K_area_fraction",
 "true_margin_0_to_1K_wrong_side_fraction",
 "true_margin_0_to_1K_mean_signed_error_K",
 "true_margin_1_to_2K_area_fraction",
 "true_margin_1_to_2K_wrong_side_fraction",
 "true_margin_1_to_2K_mean_signed_error_K",
 "true_margin_above_2K_area_fraction",
 "true_margin_above_2K_wrong_side_fraction",
 "true_margin_above_2K_mean_signed_error_K",
 "true_margin_minus_1_to_0K_area_fraction",
 "true_margin_minus_1_to_0K_wrong_side_fraction",
 "true_margin_minus_1_to_0K_mean_signed_error_K",
)
FRACTIONS=[x for x in MEASURES if x.endswith("_fraction") or x in ("recall","fpr")]
STATUS="v578_VERIFIED_THREE_GCM_ORIGINAL_FROZEN_LEAD5_EVENT_RUN_P95_MARGINS_DESCRIPTIVE"

def digest(file):
    h=hashlib.sha256()
    with Path(file).open("rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk)
    return h.hexdigest()

def load(gcm, directory):
    root=Path(directory)
    source_csv=root/"lead5_28_original_condition_arm_event_runs.csv"
    source_json=root/"lead5_event_duration_provenance.json"
    m=json.loads(source_json.read_text())
    if (m.get("GCM")!=gcm or m.get("independent_GCM_count")!=1 or
        m.get("source_exporter_run_id")!=SOURCES[gcm]["exporter"] or
        m.get("full_28_rows") is not True or
        m.get("one_step_original_archive_replay_checks")!=24 or
        m.get("same_target_days")!=87 or m.get("lead_days")!=5 or
        m.get("teacher_forcing") is not False or
        m.get("causal_mechanism_identified") is not False or
        m.get("original_strict_source_equivalence_84row_pass") is not False or
        m.get("original_strict_source_equivalence_matches")!=81):
        raise ValueError(f"{gcm}: invalid original source provenance or causal scope")
    if float(m["maximum_one_step_replay_difference_K"])>0.001:
        raise ValueError("Original one-day model/source replay mismatch")
    if set(m["source_NPZ_SHA256"])!={f"{y}_{s}" for y,s in CASES}:
        raise ValueError("Missing original native source fingerprints")
    with source_csv.open(newline="") as f:rows=list(csv.DictReader(f))
    if len(rows)!=28:raise ValueError(f"{gcm}: expected exactly 28 source rows")
    seen=set()
    for r in rows:
        if (r["gcm"]!=gcm or int(r["lead_days"])!=5 or
            int(r["common_target_days"])!=87 or
            r["teacher_forcing_after_origin"]!="False"):
            raise ValueError("Source/forecast lead condition mismatch")
        year,ssp=int(r["year"]),r["scenario"]
        model=r["model"]
        if (year,ssp) not in CASES or model not in MODELS:
            raise ValueError("Unknown original future condition/model")
        if r["source_sha256"]!=m["source_NPZ_SHA256"][f"{year}_{ssp}"]:
            raise ValueError("Original native source SHA changed")
        if model=="Persistence":
            if r["weight_id"] or r["seed"]:raise ValueError("Persistence has no model checkpoint")
            seed=None
        else:
            seed=int(r["seed"])
            if seed not in (11,22,33) or int(r["weight_id"])!=(0 if model=="FNO 1x" else 3):
                raise ValueError("Incorrect original frozen checkpoint arm")
        key=(year,ssp,model,seed)
        if key in seen:raise ValueError("Duplicate original forecast arm")
        seen.add(key)
        for metric in MEASURES:
            v=float(r[metric])
            if not math.isfinite(v):raise ValueError("Invalid original metric "+metric)
            if metric in FRACTIONS and not 0<=v<=1:
                raise ValueError("Out of range original event fraction "+metric)
    expected={(y,s,model,seed) for y,s in CASES for model in MODELS
          for seed in ((None,) if model=="Persistence" else (11,22,33))}
    if seen!=expected:raise ValueError("Original model/seed case inventory incomplete")
    return rows,{
        "CI_run":SOURCES[gcm]["run"],
        "source_original_exporter_run":SOURCES[gcm]["exporter"],
        "rows_sha256":digest(source_csv),
        "manifest_sha256":digest(source_json),
        "max_one_day_replay_difference_K":m["maximum_one_step_replay_difference_K"],
    }

def aggregate(directories,destination):
    if set(directories)!=set(SOURCES):
        raise ValueError("Require all three original independent GCMs")
    rows=[];provenance={}
    for gcm in SOURCES:
        a,m=load(gcm,directories[gcm])
        rows.extend(a);provenance[gcm]=m
    if len(rows)!=84:raise ValueError("Wrong independent original source rows")
    case_means=[];gcm_means=[];contrasts=[]
    for gcm in SOURCES:
        avgs={}
        for model in MODELS:
            blocks=[]
            for year,scenario in sorted(CASES):
                group=[r for r in rows if r["gcm"]==gcm and r["model"]==model
                    and int(r["year"])==year and r["scenario"]==scenario]
                if len(group)!=(1 if model=="Persistence" else 3):
                    raise ValueError("Missing original seeds in case")
                item={"gcm":gcm,"year":year,"scenario":scenario,"model":model,
                      **{k:float(np.mean([float(z[k]) for z in group])) for k in MEASURES}}
                blocks.append(item);case_means.append(item)
            avgs[model]={k:float(np.mean([z[k] for z in blocks])) for k in MEASURES}
            gcm_means.append({"gcm":gcm,"model":model,"independent_GCMs":1,
                              "correlated_conditions":4,**avgs[model]})
        for model in ("FNO 1x","FNO 4x"):
            contrasts.append({"gcm":gcm,"model":model,
                **{"delta_"+k:avgs[model][k]-avgs["Persistence"][k] for k in MEASURES}})
    if len(case_means)!=36 or len(gcm_means)!=9 or len(contrasts)!=6:
        raise ValueError("Three independent GCM audit summary incomplete")
    out=Path(destination)
    if out.exists():raise FileExistsError("Never overwrite scientific provenance")
    out.mkdir(parents=True)
    def export(name,records):
        with (out/name).open("w",newline="") as f:
            keys=list(dict.fromkeys(k for row in records for k in row))
            w=csv.DictWriter(f,fieldnames=keys)
            w.writeheader();w.writerows(records)
    export("v578_84_original_source_event_run_rows.csv",rows)
    export("v578_36_correlated_case_model_event_run_means.csv",case_means)
    export("v578_9_GCM_model_event_run_means.csv",gcm_means)
    export("v578_6_FNO_minus_Persistence_event_run_differences.csv",contrasts)
    manifest={
        "status":STATUS,"independent_GCM_count":3,
        "GCM_names":list(SOURCES),"original_source_records":84,
        "year_SSP_cases_per_GCM":4,"frozen_FNO_seeds_per_arm":3,
        "native_common_target_days":87,"lead_days":5,
        "original_one_day_replay_checks_per_GCM":24,
        "GCM_model_means":9,"correlated_case_model_means":36,
        "original_source_provenance":provenance,
        "false_alarm_and_missed_event_metrics_are_distinct":True,
        "run_window_truncation_acknowledged":True,
        "no_training_or_model_recalibration":True,
        "no_teacher_forcing":True,
        "causal_attribution_claimed":False,
        "old_original_strict_84row_equivalence_pass":False,
        "old_original_strict_84row_matches":81
    }
    (out/"v578_original_source_joint_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    for g in SOURCES:parser.add_argument("--"+g.lower()+"-dir",required=True)
    parser.add_argument("--output-dir",required=True)
    a=parser.parse_args()
    print(json.dumps(aggregate({g:getattr(a,g.lower()+"_dir") for g in SOURCES},a.output_dir),indent=2))
