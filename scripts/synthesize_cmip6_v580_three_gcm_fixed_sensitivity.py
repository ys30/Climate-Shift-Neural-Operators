"""v5.80 source-locked synthesis of original frozen five-day FNO fixed perturbations.

Read CI-successful original v5.79 AWI/BCC/CAMS source artifacts, verify
source SHA, predeclared transforms, all 156 rows, no future fitting,
and independently recompute GCM/case means. Descriptive sensitivities only.
"""
from __future__ import annotations
import argparse,csv,json,hashlib,math
from pathlib import Path
import numpy as np

GCM_RUNS={"AWI":47489761647,"BCC":47489776217,"CAMS":47489776217}
EXPORT_RUNS={"AWI":46744129282,"BCC":46737630758,"CAMS":46744129159}
CONDITIONS={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
TRANSFORMS=("untouched","fixed_plus_0p5K","fixed_historical_amp_1p1x",
            "fixed_plus_0p5K_and_amp_1p1x")
METRICS=("recall","fpr","rmse_K",
         "true_event_runs_entirely_missed_fraction",
         "true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction",
         "true_event_runs_with_any_forecast_gap_fraction",
         "true_event_runs_entirely_hot_in_forecast_fraction")
STATUS="v580_THREE_GCM_SOURCE_VERIFIED_FIXED_FNO_INTERVENTION_SENSITIVITY_NO_FUTURE_FIT"

def hash_file(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for x in iter(lambda:f.read(1<<20),b""):h.update(x)
    return h.hexdigest()

def load(gcm,folder):
    folder=Path(folder)
    csvpath=folder/"GCM_lead5_FNO4x_original_fixed_postprocess_52rows.csv"
    metapath=folder/"GCM_lead5_fixed_intervention_manifest.json"
    meta=json.loads(metapath.read_text())
    if (meta.get("gcm")!=gcm or meta.get("independent_GCM_count")!=1 or
        meta.get("original_source_exporter_run")!=EXPORT_RUNS[gcm] or
        meta.get("record_count")!=52 or meta.get("summary_rows")!=5 or
        meta.get("original_one_day_replay_checks")!=12 or
        meta.get("source_case_count")!=4 or
        meta.get("lead_days")!=5 or meta.get("common_target_days")!=87 or
        float(meta.get("fixed_shift_K"))!=0.5 or
        float(meta.get("fixed_scale"))!=1.1 or
        meta.get("postprocess_only_after_original_five_recursive_steps") is not True or
        meta.get("teacher_forcing") is not False or
        meta.get("future_truth_used_for_calibration") is not False or
        meta.get("future_predictions_used_to_fit_adjustment") is not False or
        meta.get("future_truth_used_for_postprocess_selection") is not False or
        meta.get("causal_mediation_proven") is not False or
        meta.get("generalized_improvement_proven") is not False or
        meta.get("old_original_strict_84row_source_equivalence_pass") is not False or
        meta.get("old_original_strict_84row_matches")!=81):
        raise ValueError(f"{gcm}: source provenance/claim gate failed")
    if float(meta["maximum_one_day_replay_difference_K"])>0.001:
        raise ValueError("Frozen source one-day parity broken")
    src=meta["native_source_case_sha256"]
    if set(src)!={f"{y}_{s}" for y,s in CONDITIONS}:
        raise ValueError("Expected four source hashes")
    with csvpath.open(newline="") as f:rows=list(csv.DictReader(f))
    if len(rows)!=52:raise ValueError("Need all 52 source records per GCM")
    seen=set()
    for x in rows:
        if (x["gcm"]!=gcm or int(x["lead_days"])!=5 or
            int(x["common_target_days"])!=87 or
            x["teacher_forcing_after_origin"]!="False" or
            int(x["source_exporter_run"])!=EXPORT_RUNS[gcm]):
            raise ValueError("Wrong original source or lead")
        year,ssp=int(x["year"]),x["scenario"]
        if (year,ssp) not in CONDITIONS or x["source_npz_sha256"]!=src[f"{year}_{ssp}"]:
            raise ValueError("Original source NPZ SHAs mismatched")
        model,t=x["model"],x["fixed_transform"]
        if model=="Persistence":
            if t!="untouched" or x["seed"]:raise ValueError("Persistence must be unchanged")
            seed=None
        elif model=="FNO 4x":
            seed=int(x["seed"])
            if t not in TRANSFORMS or seed not in (11,22,33):
                raise ValueError("Unregistered frozen arm/shift/scale")
        else:raise ValueError("Unknown model")
        key=(year,ssp,model,seed,t)
        if key in seen:raise ValueError("Duplicate source row")
        seen.add(key)
        for m in METRICS:
            v=float(x[m])
            if not math.isfinite(v):raise ValueError("Nonfinite original metric")
            if m.endswith("_fraction") or m in ("recall","fpr"):
                if not 0<=v<=1:raise ValueError("Source rate invalid")
    expected={(y,s,"Persistence",None,"untouched") for y,s in CONDITIONS}
    expected|={(y,s,"FNO 4x",seed,t) for y,s in CONDITIONS
               for seed in (11,22,33) for t in TRANSFORMS}
    if seen!=expected:raise ValueError("Incomplete original condition/seed/intervention grid")
    return rows,{"run":GCM_RUNS[gcm],"CSV_sha256":hash_file(csvpath),
                 "provenance_sha256":hash_file(metapath),
                 "original_export_run":EXPORT_RUNS[gcm]}

def synthesize(paths,outdir):
    if set(paths)!=set(GCM_RUNS):raise ValueError("All three original GCM artifacts required")
    source=[];refs={}
    for gcm in GCM_RUNS:
        records,reference=load(gcm,paths[gcm])
        source.extend(records);refs[gcm]=reference
    if len(source)!=156:raise ValueError("Missing original 156 source rows")
    cases=[];means=[]
    for gcm in GCM_RUNS:
        for model,t in [("Persistence","untouched")]+[("FNO 4x",v) for v in TRANSFORMS]:
            groupmeans=[]
            for y,ssp in sorted(CONDITIONS):
                subset=[row for row in source if row["gcm"]==gcm and
                        int(row["year"])==y and row["scenario"]==ssp and
                        row["model"]==model and row["fixed_transform"]==t]
                if len(subset)!=(1 if model=="Persistence" else 3):
                    raise ValueError("Source seed count invalid")
                m={"gcm":gcm,"year":y,"scenario":ssp,
                   "model":model,"fixed_transform":t,
                   **{k:float(np.mean([float(row[k]) for row in subset])) for k in METRICS}}
                cases.append(m);groupmeans.append(m)
            means.append({"gcm":gcm,"model":model,"fixed_transform":t,
                          "correlated_conditions":4,"independent_GCM_count":1,
                          **{k:float(np.mean([v[k] for v in groupmeans])) for k in METRICS}})
    if len(cases)!=60 or len(means)!=15:raise ValueError("Expected 60 case and 15 GCM arm summaries")
    deltas=[]
    for g in GCM_RUNS:
        m={x["fixed_transform"]:x for x in means if x["gcm"]==g and x["model"]=="FNO 4x"}
        baseline=m["untouched"]
        for transform in TRANSFORMS[1:]:
            delta={"gcm":g,"fixed_transform":transform,
                **{"delta_"+name+("_pp" if name!="rmse_K" else ""):
                      (100 if name!="rmse_K" else 1)*(m[transform][name]-baseline[name])
                   for name in METRICS}}
            deltas.append(delta)
    # Hard-coded scientific direction is NOT a source validation gate;
    # report whatever the original audited source arrays reveal.
    out=Path(outdir)
    if out.exists():raise FileExistsError("Refuse overwrite of original scientific evidence")
    out.mkdir(parents=True)
    def emit(filename,records):
        with (out/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in records for k in row)))
            w.writeheader();w.writerows(records)
    emit("v580_156_original_fixed_intervention_source_records.csv",source)
    emit("v580_60_correlated_condition_model_intervention_means.csv",cases)
    emit("v580_15_GCM_model_intervention_means.csv",means)
    emit("v580_9_fixed_intervention_minus_original_FNO_differences.csv",deltas)
    manifest={
      "status":STATUS,"independent_GCM_count":3,
      "original_source_ci":GCM_RUNS,
      "original_source_fingerprints":refs,
      "frozen_original_FNO_source_records":156,
      "GCM_model_intervention_descriptive_means":15,
      "GCM_intervention_minus_original_contrasts":9,
      "correlated_condition_means":60,
      "original_one_day_replay_checks_per_GCM":12,
      "fixed_interventions":list(TRANSFORMS),
      "lead_days":5,"common_target_days":87,
      "no_future_fitting_or_model_retraining":True,
      "no_teacher_forcing":True,"causal_attribution_claimed":False,
      "independent_calibration_claimed":False,
      "strict_original_84row_source_equivalence_pass":False,
      "strict_original_84row_source_matches":81,
      "warning":"The 1.1x Historical-mean-centered transform also changes level relative to Historical mean; not variance-only ablation."
    }
    (out/"v580_three_GCM_fixed_intervention_source_manifest.json").write_text(
        json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for g in GCM_RUNS:p.add_argument("--"+g.lower()+"-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(synthesize({g:getattr(a,g.lower()+"_dir") for g in GCM_RUNS},a.output_dir),indent=2))
