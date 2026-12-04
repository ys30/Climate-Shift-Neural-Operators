"""Join three original CI-verified five-day daily error diagnostics, fail closed.

Original successes: AWI #47435134365, BCC and CAMS #47435332210.
Three independent GCM sources, 12 correlated year×SSP windows, three
frozen FNO seeds per arm, 87 common target days. Descriptive diagnostics,
NOT a causal experiment. Older 81/84 strict equivalence still FAILED.
"""
from __future__ import annotations
import argparse,csv,json,math,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np

SOURCE_RUNS={"AWI":47435134365,"BCC":47435332210,"CAMS":47435332210}
EXPORT_RUNS={"AWI":46744129282,"BCC":46737630758,"CAMS":46744129159}
CASES={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
MODELS=("Persistence","FNO 1x","FNO 4x")
MEASURES=("rmse_K","qualified_event_Recall","qualified_event_FPR",
 "mean_temperature_bias_K","mean_bias_when_reference_daily_above_P95_K",
 "mean_bias_when_reference_daily_below_P95_K",
 "mean_bias_within_1K_of_reference_P95_K",
 "daily_P95_missed_fraction_of_true_hot_area",
 "daily_P95_false_hot_fraction_of_true_not_hot_area",
 "forecast_to_reference_temporal_std_ratio",
 "reference_daily_exceedance_area_fraction",
 "forecast_daily_exceedance_area_fraction")
STATUS="v576_THREE_GCM_LEAD5_DAILY_ERROR_DESCRIPTIVE_JOINT_NOT_CAUSAL"

def hashfile(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for block in iter(lambda:f.read(1<<20),b""):h.update(block)
    return h.hexdigest()

def load(gcm,directory):
    folder=Path(directory)
    if gcm=="AWI":
        csvpath=folder/"AWI_lead5_original_native_daily_mechanism_28rows.csv"
        metapath=folder/"AWI_lead5_native_daily_mechanism_provenance.json"
    else:
        csvpath=folder/"four_case_lead5_native_daily_error_diagnostics_28rows.csv"
        metapath=folder/"lead5_daily_mechanism_source_manifest.json"
    meta=json.loads(metapath.read_text())
    if (meta["independent_GCM_count"]!=1 or meta["cases"]!=4 or
        meta.get("source_exporter_run",meta.get("source_export_run"))!=EXPORT_RUNS[gcm] or
        meta.get("one_step_archive_replay_checks",meta.get("original_one_step_replay_checks"))!=24 or
        meta.get("historical_cross_version_exact_84_equivalence",
                 meta.get("original_84row_source_equivalence_pass")) is not False or
        meta.get("historical_cross_version_matches",
                 meta.get("original_84row_strict_matched"))!=81):
        raise ValueError("Original independent source provenance gate failed for "+gcm)
    replay=float(meta.get("maximum_one_step_archive_replay_difference_K",
                          meta.get("maximum_one_step_original_forecast_difference_K")))
    if replay>0.001:
        raise ValueError("Original one-day checkpoint replay exceeds 0.001 K")
    if meta.get("causal_mechanism_established") is not False:
        raise ValueError("Do not claim causal attribution")
    with csvpath.open(newline="") as f:rows=list(csv.DictReader(f))
    if len(rows)!=28:raise ValueError("Expected 28 original native daily diagnostic records")
    identities=set()
    for row in rows:
        if (row["gcm"]!=gcm or row["teacher_forcing_after_origin"]!="False"
            or int(row["lead_days"])!=5 or int(row["common_target_days"])!=87):
            raise ValueError("Wrong native lead or GCM target source")
        y=int(row["year"]);scenario=row["scenario"];model=row["model"]
        if (y,scenario) not in CASES or model not in MODELS:
            raise ValueError("Unregistered future source/model")
        seed=None if model=="Persistence" else int(row["seed"])
        if model!="Persistence" and (seed not in (11,22,33) or
            int(row["original_weight_id"])!=(0 if model=="FNO 1x" else 3)):
            raise ValueError("Wrong original frozen arm/seed")
        if model=="Persistence" and (row["seed"] or row["original_weight_id"]):
            raise ValueError("Persistence is one fixed no-seed source")
        key=(y,scenario,model,seed)
        if key in identities:raise ValueError("Duplicated original frozen model prediction")
        identities.add(key)
        for m in MEASURES:
            v=float(row[m])
            if not math.isfinite(v):raise ValueError("Nonfinite source metric "+m)
        for m in ("qualified_event_Recall","qualified_event_FPR",
                 "daily_P95_missed_fraction_of_true_hot_area",
                 "daily_P95_false_hot_fraction_of_true_not_hot_area",
                 "forecast_to_reference_temporal_std_ratio",
                 "reference_daily_exceedance_area_fraction",
                 "forecast_daily_exceedance_area_fraction"):
            if float(row[m])<0 or (m!="forecast_to_reference_temporal_std_ratio" and float(row[m])>1):
                raise ValueError("Invalid source classification metric")
        if abs(float(row["qualified_event_Recall"])-float(row["recall"]))>1e-10:
            raise ValueError("Daily-source event Recall differs from archived weighted confusion")
        if abs(float(row["qualified_event_FPR"])-float(row["fpr"]))>1e-10:
            raise ValueError("Daily-source event FPR differs from archived weighted confusion")
    expected={(y,s,m,None if m=="Persistence" else seed)
              for y,s in CASES for m in MODELS
              for seed in ((None,) if m=="Persistence" else (11,22,33))}
    if identities!=expected:raise ValueError("Incomplete 28 original source records")
    return rows,{"run":SOURCE_RUNS[gcm],"csv_sha256":hashfile(csvpath),
                 "metadata_sha256":hashfile(metapath),
                 "one_step_max_abs_difference_K":replay}

def analyze(directories,output):
    if set(directories)!=set(SOURCE_RUNS):raise ValueError("Require all three independent GCM original sources")
    originals=[];provenance={}
    for g in SOURCE_RUNS:
        data,sha=load(g,directories[g])
        originals+=data;provenance[g]=sha
    if len(originals)!=84:raise ValueError("Expected exactly 84 lead-5 native diagnostics records")
    means=[];case_means=[]
    for g in SOURCE_RUNS:
        for m in MODELS:
            casevalues=[]
            for year,scenario in sorted(CASES):
                group=[x for x in originals if x["gcm"]==g and x["model"]==m
                    and int(x["year"])==year and x["scenario"]==scenario]
                if len(group)!=(1 if m=="Persistence" else 3):
                    raise ValueError("Missing source/seed/condition")
                row={"gcm":g,"model":m,"year":year,"scenario":scenario,
                     **{k:float(np.mean([float(a[k]) for a in group])) for k in MEASURES}}
                casevalues.append(row);case_means.append(row)
            means.append({"gcm":g,"model":m,"independent_GCM_count":1,
                "correlated_year_ssp_cases":4,
                **{k:float(np.mean([a[k] for a in casevalues])) for k in MEASURES}})
    if len(means)!=9 or len(case_means)!=36:
        raise ValueError("Expected nine GCM×model means and 36 case/model means")
    contrast=[]
    for g in SOURCE_RUNS:
        models={r["model"]:r for r in means if r["gcm"]==g}
        for f in ("FNO 1x","FNO 4x"):
            contrast.append({"gcm":g,"model":f,
                 **{"delta_"+k:models[f][k]-models["Persistence"][k] for k in MEASURES}})
    target=Path(output)
    if target.exists():raise FileExistsError("Do not overwrite original result bundle")
    target.mkdir(parents=True)
    def write(name,data):
        with (target/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in data for k in row)))
            w.writeheader();w.writerows(data)
    write("v576_original_84_source_native_daily_diagnostics.csv",originals)
    write("v576_36_correlated_case_model_means.csv",case_means)
    write("v576_9_GCM_model_means.csv",means)
    write("v576_6_FNO_minus_Persistence_diagnostics.csv",contrast)
    doc={
       "status":STATUS,"independent_GCM_count":3,"original_source_jobs":SOURCE_RUNS,
       "source_fingerprints":provenance,"source_GCM_count":3,
       "original_native_daily_records":84,"correlated_case_model_means":36,
       "GCM_model_means":9,"paired_GCM_model_contrasts":6,
       "per_GCM_one_step_replay_checks":24,
       "lead_days":5,"native_common_target_days":87,
       "original_frozen_Historical_only":True,"teacher_forcing_after_origin":False,
       "causal_mechanism_established":False,
       "strict_old_original_84row_source_equivalence_pass":False,
       "strict_old_original_84row_matches":81,
       "warning":"Variance damping, P95-adjacent bias, and event misses are observationally associated; no causal error ablation performed."
    }
    (target/"v576_joint_native_daily_diagnostic_manifest.json").write_text(
       json.dumps(doc,indent=2,allow_nan=False)+"\n")
    return doc

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    for g in SOURCE_RUNS:ap.add_argument("--"+g.lower()+"-dir",required=True)
    ap.add_argument("--output-dir",required=True)
    a=ap.parse_args()
    print(json.dumps(analyze({g:getattr(a,g.lower()+"_dir") for g in SOURCE_RUNS},a.output_dir),indent=2))
