"""Independent three-source, immutable-artifact synthesis of frozen FNO lead skill.

Input outputs from successful original runs only:
 AWI #47169702386, BCC/CAMS #47179835521.
This descriptive synthesis neither re-infers checkpoints nor changes the original
historical v5.65<->v5.68 exact 84-row source equivalence (81/84, FAILED).
"""
import argparse,csv,hashlib,json,math
from pathlib import Path
from collections import defaultdict
import numpy as np

SOURCE_RUNS={"AWI":47169702386,"BCC":47179835521,"CAMS":47179835521}
EXPORT_RUNS={"AWI":46744129282,"BCC":46737630758,"CAMS":46744129159}
ARTIFACTS={"AWI":15761197486,"BCC":15772325526,"CAMS":15774154760}
LEADS=(1,3,5)
MODELS=("Persistence","FNO 1x","FNO 4x")
CONDITIONS={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}
METRICS=("recall","fpr","rmse_K","mae_K","bias_K")
STATUS="v572_3GCM_original_frozen_common87_1_3_5_multilead_descriptive_joint_NOT_84_EQUIVALENT"

def digest(path):
    h=hashlib.sha256()
    with open(path,"rb") as f:
        for c in iter(lambda:f.read(1<<20),b""):h.update(c)
    return h.hexdigest()

def load(gcm,folder):
    folder=Path(folder)
    if gcm=="AWI":
        csvfile=folder/"awi_four_cases_1_3_5_recursive_fno_and_persistence_84rows.csv"
        metapath=folder/"awi_four_conditions_multilead_manifest.json"
    else:
        csvfile=folder/"four_case_87day_autoregressive_fno_and_persistence_84rows.csv"
        metapath=folder/"source_locked_recursive_fno_manifest.json"
    meta=json.loads(metapath.read_text())
    assert_field=meta.get("combined_source_rows",meta.get("total_rows"))
    if (assert_field!=84 or meta.get("independent_GCM_count")!=1 or
        meta.get("teacher_forcing_after_origin") is not False or
        meta.get("original_84row_strict_matched",meta.get("original_84row_matched_records"))!=81 or
        meta.get("source_exporter_run_id")!=EXPORT_RUNS[gcm]):
        raise ValueError(f"{gcm} independent source provenance invalid")
    if (meta.get("original_fno_one_step_archive_comparisons",meta.get("one_step_replay_checks"))!=24 or
        meta.get("original_cross_version_84row_equivalence_pass",
                 meta.get("original_84row_exact_source_equivalence")) is not False):
        raise ValueError("Source comparison status must remain FAILED, original 1-day gates checked")
    with csvfile.open(newline="") as f:rows=list(csv.DictReader(f))
    if len(rows)!=84:raise ValueError("Original GCM output is not the 84-row full four-case matrix")
    identity=set()
    for z in rows:
        if z["gcm"]!=gcm or z["teacher_forcing_after_origin"]!="False" or z["common_target_days"]!="87":
            raise ValueError("Wrong source GCM or retrospective target conditions")
        y=int(z["year"]);ssp=z["scenario"];h=int(z["lead_days"]);model=z["model"]
        if (y,ssp) not in CONDITIONS or h not in LEADS or model not in MODELS:
            raise ValueError("Unregistered condition/lead/model")
        if int(z["source_exporter_run"])!=EXPORT_RUNS[gcm]:
            raise ValueError("Source exporter substituted")
        seed=None if model=="Persistence" else int(z["seed"])
        if model!="Persistence":
            if seed not in (11,22,33) or int(z["weight_id"])!=(0 if model=="FNO 1x" else 3):
                raise ValueError("Wrong frozen seed/weight")
        elif z["seed"] or z["weight_id"]:
            raise ValueError("Persistence must have only one model-free baseline")
        k=(y,ssp,h,model,seed)
        if k in identity:raise ValueError("Duplicated frozen GCM/condition/horizon/seed")
        identity.add(k)
        for m in METRICS:
            v=float(z[m])
            if not math.isfinite(v):raise ValueError(f"Nonfinite {m}")
            if m in ("recall","fpr") and not 0<=v<=1:raise ValueError("Invalid confusion metric")
        if model!="Persistence" and h==1:
            if float(z["one_step_replay_max_diff_K"])>0.001:
                raise ValueError("Frozen one-day source replay failed")
    required={(y,s,h,m,None if m=="Persistence" else seed)
         for y,s in CONDITIONS for h in LEADS for m in MODELS
         for seed in ((None,) if m=="Persistence" else (11,22,33))}
    if identity!=required:
        raise ValueError("Original 84 source/target/arm combinations incomplete")
    return rows,{"metadata_sha256":digest(metapath),"rows_sha256":digest(csvfile),
                 "artifact_id":ARTIFACTS[gcm],"successful_run":SOURCE_RUNS[gcm]}

def assemble(dirs,outdir):
    if set(dirs)!=set(SOURCE_RUNS):raise ValueError("Require all three independent GCM sources")
    rows=[];fingerprints={}
    for g in SOURCE_RUNS:
        rec,fp=load(g,dirs[g]);rows+=rec;fingerprints[g]=fp
    if len(rows)!=252:raise ValueError("Expected exactly 252 original seed-level records")
    means=[];deltas=[];conditions=[]
    for g in SOURCE_RUNS:
        for h in LEADS:
            permodel={}
            for model in MODELS:
                casevalues=[]
                for y,ssp in sorted(CONDITIONS):
                    group=[r for r in rows if r["gcm"]==g and int(r["lead_days"])==h and
                           int(r["year"])==y and r["scenario"]==ssp and r["model"]==model]
                    if len(group)!=(1 if model=="Persistence" else 3):
                        raise ValueError("Incomplete matched future case/seed group")
                    casevalues.append({"year":y,"scenario":ssp,"model":model,"lead_days":h,"gcm":g,
                        **{m:float(np.mean([float(z[m]) for z in group])) for m in METRICS}})
                conditions+=casevalues
                permodel[model]={m:float(np.mean([v[m] for v in casevalues])) for m in METRICS}
                means.append({"gcm":g,"lead_days":h,"model":model,"independent_GCMs":1,
                              "correlated_conditions":4,"fno_seeds_per_condition":0 if model=="Persistence" else 3,
                              **{"mean_"+m:permodel[model][m] for m in METRICS}})
            for model in ("FNO 1x","FNO 4x"):
                deltas.append({"gcm":g,"lead_days":h,"model":model,
                    **{("delta_"+m+"_pp" if m in ("recall","fpr") else "delta_"+m):
                        (100 if m in ("recall","fpr") else 1)*
                        (permodel[model][m]-permodel["Persistence"][m]) for m in METRICS}})
    if len(means)!=27 or len(deltas)!=18 or len(conditions)!=108:
        raise ValueError("Expected 27 means, 18 contrasts and 108 case-level summaries")
    g5={r["gcm"]:r for r in deltas if r["lead_days"]==5 and r["model"]=="FNO 4x"}
    if not(g5["AWI"]["delta_recall_pp"]>0 and g5["BCC"]["delta_recall_pp"]<0 and g5["CAMS"]["delta_recall_pp"]<0):
        raise ValueError("Observed 5-day lead crossover heterogeneity changed; review before publishing")
    # No across-GCM standard error: there are only three independent source models.
    out=Path(outdir)
    if out.exists():raise FileExistsError("Refuse to overwrite scientific provenance")
    out.mkdir(parents=True)
    def write(file,data):
        with (out/file).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for row in data for k in row)))
            w.writeheader();w.writerows(data)
    write("three_GCM_252_original_frozen_prediction_records.csv",rows)
    write("three_GCM_27_model_lead_descriptive_means.csv",means)
    write("three_GCM_18_FNO_minus_Persistence_contrasts.csv",deltas)
    write("three_GCM_108_case_arm_lead_descriptive_means.csv",conditions)
    manifest={
        "status":STATUS,"independent_GCM_count":3,
        "source_artifacts":fingerprints,
        "source_export_runs":EXPORT_RUNS,
        "original_seed_level_records":252,"GCM_model_lead_descriptive_means":27,
        "GCM_model_lead_contrasts":18,"correlated_case_arm_lead_means":108,
        "future_year_SSP_cases_per_GCM":4,"fno_seeds_per_condition":3,
        "common_target_days":87,"lead_days":list(LEADS),
        "no_teacher_forcing_after_origin":True,
        "no_training_or_future_threshold_calibration":True,
        "three_GCM_joint_artifact_validation_completed":True,
        "five_day_4x_recall_crossover_only_AWI":True,
        "five_day_4x_recall_deficit_BCC_and_CAMS":True,
        "GCM_population_significance_inference_performed":False,
        "original_84row_strict_source_equivalence_pass":False,
        "original_84row_strict_matches":81,
        "note":"Three independent CMIP6 GCM sources, four correlated conditions and three seeds each. Consistent AWI crossover NOT replicated in BCC/CAMS."
    }
    (out/"three_GCM_multilead_source_audit_manifest.json").write_text(
        json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for g in SOURCE_RUNS:p.add_argument("--"+g.lower()+"-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(assemble({g:getattr(a,g.lower()+"_dir") for g in SOURCE_RUNS},
                              a.output_dir),indent=2))
