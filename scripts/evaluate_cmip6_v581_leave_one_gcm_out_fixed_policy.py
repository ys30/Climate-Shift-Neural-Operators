"""v5.81 leave-one-GCM-out selection over four fixed FNO4x transforms.

A deliberately limited cross-GCM TRANSPORT test: select a global fixed
intervention using two source GCMs' future evaluation outcomes; lock it
before assessing the left-out third GCM. Do NOT call this Historical-only,
prospective, time-independent, or causal calibration.

Provenance requires v5.79 original seed outputs, 156 rows and the
source-frozen integrity gates in v5.80. Do not repeatedly optimize policy
after inspecting the three held-out scores.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.synthesize_cmip6_v580_three_gcm_fixed_sensitivity import (
    load,GCM_RUNS,TRANSFORMS,CONDITIONS
)

METRICS=("recall","fpr","rmse_K",
  "true_event_runs_entirely_missed_fraction",
  "true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction")
STATUS="v581_L1GCMO_FIXED_POLICY_SELECTION_ON_TWO_SSP_GCMS_THIRD_HELDOUT_NOT_HISTORICAL"

def source_means(dirs):
    result={}
    provenance={}
    for gcm in GCM_RUNS:
        data,meta=load(gcm,dirs[gcm])
        provenance[gcm]=meta
        arm_metrics={}
        for arm in TRANSFORMS:
            conditions=[]
            for yr,scenario in sorted(CONDITIONS):
                group=[r for r in data if r["model"]=="FNO 4x" and
                       r["fixed_transform"]==arm and int(r["year"])==yr and
                       r["scenario"]==scenario]
                if len(group)!=3:raise ValueError("Incomplete original FNO seed trio")
                conditions.append({m:float(np.mean([float(z[m]) for z in group])) for m in METRICS})
            arm_metrics[arm]={m:float(np.mean([z[m] for z in conditions])) for m in METRICS}
        result[gcm]=arm_metrics
    return result,provenance

def choose_policy(training, max_mean_rmse_increase_K=0.10):
    """Fixed BEFORE left-out test: maximize Recall - FPR under mean RMSE cap.

    Constraint compares to untouched FNO4x on the SAME two training GCMs.
    Ties prefer original unchanged output before perturbations.
    """
    if len(training)!=2:raise ValueError("Precisely two distinct training sources")
    order=TRANSFORMS
    base_rmse=float(np.mean([v["untouched"]["rmse_K"] for v in training.values()]))
    candidates=[]
    for arm in order:
        rmse=float(np.mean([v[arm]["rmse_K"] for v in training.values()]))
        recall=float(np.mean([v[arm]["recall"] for v in training.values()]))
        fpr=float(np.mean([v[arm]["fpr"] for v in training.values()]))
        feasible=rmse<=base_rmse+max_mean_rmse_increase_K+1e-12
        candidates.append({
          "arm":arm,"train_mean_rmse_K":rmse,
          "train_mean_recall":recall,"train_mean_fpr":fpr,
          "train_mean_Youden_J":recall-fpr,"rmse_cap_K":base_rmse+max_mean_rmse_increase_K,
          "feasible":feasible,
        })
    possible=[v for v in candidates if v["feasible"]]
    if not possible:raise ValueError("Untouched reference unexpectedly infeasible")
    winner=max(possible,key=lambda v:(v["train_mean_Youden_J"],-order.index(v["arm"])))
    return winner,candidates

def evaluate(dirs,outdir):
    if set(dirs)!=set(GCM_RUNS):raise ValueError("All three independent original GCM source artifacts required")
    means,source=source_means(dirs)
    folds=[];candidate_rows=[]
    for heldout in GCM_RUNS:
        train={g:means[g] for g in GCM_RUNS if g!=heldout}
        selected,options=choose_policy(train)
        for opt in options:
            candidate_rows.append({"heldout_GCM":heldout,
                "training_GCMs":",".join(sorted(train)),**opt})
        arm=selected["arm"]
        reference=means[heldout]["untouched"]
        test=means[heldout][arm]
        # The selected adjustment is evaluated ONCE for the held-out GCM.
        fold={
            "heldout_GCM":heldout,
            "training_GCMs":",".join(sorted(train)),
            "selection_metric":"mean_train_GCM_Recall_minus_FPR",
            "training_constraint":"mean_training_GCM_RMSE<=original+0.10K",
            "selected_fixed_transform":arm,
            "train_selected_Youden_J":selected["train_mean_Youden_J"],
            "train_selected_rmse_K":selected["train_mean_rmse_K"],
            "train_RMSE_cap_K":selected["rmse_cap_K"],
            "heldout_original_recall":reference["recall"],
            "heldout_selected_recall":test["recall"],
            "heldout_delta_recall_pp":100*(test["recall"]-reference["recall"]),
            "heldout_original_FPR":reference["fpr"],
            "heldout_selected_FPR":test["fpr"],
            "heldout_delta_FPR_pp":100*(test["fpr"]-reference["fpr"]),
            "heldout_original_RMSE_K":reference["rmse_K"],
            "heldout_selected_RMSE_K":test["rmse_K"],
            "heldout_delta_RMSE_K":test["rmse_K"]-reference["rmse_K"],
            "heldout_original_full_run_omission":
                reference["true_event_runs_entirely_missed_fraction"],
            "heldout_selected_full_run_omission":
                test["true_event_runs_entirely_missed_fraction"],
            "heldout_delta_full_run_omission_pp":100*(
                test["true_event_runs_entirely_missed_fraction"]-
                reference["true_event_runs_entirely_missed_fraction"]),
            "heldout_original_interior_3day_retention":
                reference["true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction"],
            "heldout_selected_interior_3day_retention":
                test["true_event_runs_with_at_least_three_consecutive_forecast_hot_days_fraction"],
        }
        folds.append(fold)
    if len(folds)!=3 or len(candidate_rows)!=12:
        raise ValueError("Expected exactly three independently held-out source-model folds")
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite audited source transfer evaluation")
    out.mkdir(parents=True)
    for name,data in [
      ("v581_three_heldout_GCM_global_policy_results.csv",folds),
      ("v581_12_training_only_candidate_evaluations.csv",candidate_rows),
    ]:
        with (out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]))
            w.writeheader();w.writerows(data)
    manifest={
       "status":STATUS,"independent_GCM_count":3,
       "selection_sources_per_fold":2,
       "independent_heldout_GCM_count_per_fold":1,
       "total_heldout_folds":3,"candidate_interventions_per_fold":4,
       "predeclared_selection_metric":"Recall_minus_FPR",
       "predeclared_training_only_max_mean_RMSE_increase_K":0.10,
       "training_future_GCM_SSP_outcomes_used_for_selection":True,
       "heldout_GCM_SSP_outcomes_used_for_selection":False,
       "historical_only_calibration":False,
       "independent_future_year_temporal_holdout":False,
       "frozen_original_source_CI":GCM_RUNS,
       "frozen_original_source_SHA256_fingerprints":source,
       "candidate_intervention_strengths_predeclared":True,
       "heldout_original_comparator_included":True,
       "source_rows":156,
       "old_84row_strict_original_cross_version_source_equivalence_pass":False,
       "old_84row_strict_original_cross_version_matches":81,
       "causal_mechanism_established":False,
       "operational_improvement_established":False,
       "note":"Source-transfer illustration conditional on two GCMs' SSP labels, not historical-only, temporal, or prospective calibration."
    }
    (out/"v581_original_source_leave_one_GCM_out_policy_manifest.json").write_text(
        json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for g in GCM_RUNS:p.add_argument("--"+g.lower()+"-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(evaluate({g:getattr(a,g.lower()+"_dir") for g in GCM_RUNS},a.output_dir),indent=2))
