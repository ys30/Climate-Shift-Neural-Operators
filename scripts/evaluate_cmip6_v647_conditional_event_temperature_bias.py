"""v6.44 source-locked per-lead FNO temperature errors and event misses.

Computes already-inspected 2005-2014 Historical target scores from original
v6.39 checkpoint and 1980-2004 train-only monthly P95. Reconciles every
annual arm against immutable v6.40 confusion counts and aggregated RMSE.
No 1970s or SSP target TAS. No causal mechanism claims.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v640_multiseed_historical_fiveday import (
    validate_manifest,restore,P95_STATUS
)
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    refuse_future_and_verify,get_verified_summer,downsample_fields,GRID_TARGETS
)
from scripts.train_cmip6_v613_full_historical_jja_fixed_coarse_fno import VALID_YEARS
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS
from scripts.evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity import (
    build_five_day_trajectories,within_horizon_qualifying_days,
    MONTH_DAY_LABEL,LAUNCHES,MAX_LEAD
)
from scripts.audit_cmip6_v641_multiseed_historical_fiveday import source_audit,COUNTS
STATUS="v647_ORIGINAL_HISTORICAL_CONDITIONAL_EVENT_TEMPERATURE_MARGIN_DIAGNOSTICS_NOT_BLIND"
BINS=((0.,.5),(.5,1.),(1.,2.),(2.,float("inf")))

def threshold_for_targets(p95,shape):
    if len(shape)!=4 or shape[0]!=LAUNCHES or shape[1]!=MAX_LEAD:
        raise ValueError("Original 87x5 launch shape changed")
    th=np.empty(shape,dtype=np.float64)
    month=MONTH_DAY_LABEL[np.arange(LAUNCHES)[:,None]+np.arange(1,MAX_LEAD+1)[None,:]]
    for m in (6,7,8):
        v=np.asarray(p95[m],dtype=np.float64)
        if v.shape!=shape[2:] or not np.isfinite(v).all():raise ValueError("Bad original train-only grid threshold")
        th[month==m]=v
    return th

def decompose_fno_false_negatives(truth,forecast,threshold):
    """Disjoint partition of true qualified-event misses into single-day
    nonexceedance and same-day exceedance without 3-day run qualification."""
    if (truth.shape!=forecast.shape or truth.shape!=threshold.shape or
        truth.ndim!=4 or truth.shape[1]!=MAX_LEAD or
        not np.isfinite(truth).all() or not np.isfinite(forecast).all()):
        raise ValueError("Five-day decomposition shape/finite gate")
    observed=within_horizon_qualifying_days(truth>threshold)
    above=forecast.astype(np.float64)>threshold
    qualified=within_horizon_qualifying_days(above)
    misses=observed & ~qualified
    below=misses & ~above
    run_break=misses & above
    # For each lead determine the longest consecutive predicted hot streak
    # that contains the lead, within its individual five-day forecast window.
    longest=np.zeros_like(above,dtype=np.int8)
    for lead in range(MAX_LEAD):
        stretch=np.zeros_like(above[:,0],dtype=np.int8)
        for start in range(lead+1):
            for stop in range(lead,MAX_LEAD):
                active=np.all(above[:,start:stop+1],axis=1)
                stretch=np.maximum(stretch,np.where(active,stop-start+1,0))
        longest[:,lead]=stretch
    if (not np.array_equal(misses,below|run_break)
        or np.any(run_break&(longest==0))
        or np.any(run_break&(longest>=3))):
        raise ValueError("Invalid source false-negative streak partition")
    return observed,qualified,misses,below,run_break,longest

def summarize(pred,persist,truth,p95):
    if pred.shape!=truth.shape or persist.shape!=truth.shape or not np.isfinite(pred).all():
        raise ValueError("Trajectory shape/finite gate failed")
    th=threshold_for_targets(p95,truth.shape)
    observed,fno_event,missed,below,run_break,streak=decompose_fno_false_negatives(truth,pred,th)
    base_event=within_horizon_qualifying_days(persist.astype(np.float64)>th)
    rows=[]
    for lead in range(MAX_LEAD):
        y=truth[:,lead].astype(np.float64)
        f=pred[:,lead].astype(np.float64)
        p=persist[:,lead].astype(np.float64)
        obs=observed[:,lead];ef=fno_event[:,lead];ep=base_event[:,lead]
        n=int(obs.size);positives=int(obs.sum())
        low=int(below[:,lead].sum());broken=int(run_break[:,lead].sum())
        run1=int(np.count_nonzero(run_break[:,lead]&(streak[:,lead]==1)))
        run2=int(np.count_nonzero(run_break[:,lead]&(streak[:,lead]==2)))
        row={"lead":lead+1,"n_units":n,"truth_event_positive":positives,
            "FNO_TP":int(np.count_nonzero(obs&ef)),"FNO_FN":int(np.count_nonzero(obs&~ef)),
            "FNO_FP":int(np.count_nonzero(~obs&ef)),"FNO_TN":int(np.count_nonzero(~obs&~ef)),
            "Persistence_TP":int(np.count_nonzero(obs&ep)),"Persistence_FN":int(np.count_nonzero(obs&~ep)),
            "Persistence_FP":int(np.count_nonzero(~obs&ep)),"Persistence_TN":int(np.count_nonzero(~obs&~ep)),
            "FNO_RMSE_K":float(np.sqrt(np.mean((f-y)**2))),
            "Persistence_RMSE_K":float(np.sqrt(np.mean((p-y)**2))),
            "FNO_bias_K":float(np.mean(f-y)),"Persistence_bias_K":float(np.mean(p-y)),
            "FNO_FN_same_day_at_or_below_P95":low,
            "FNO_FN_same_day_above_P95_run_break":broken,
            "FNO_FN_run_break_streak_length_1":run1,
            "FNO_FN_run_break_streak_length_2":run2}
        if low+broken!=row["FNO_FN"] or run1+run2!=broken:
            raise ValueError("Nonexhaustive original event FN partition")
        margin=y-th[:,lead]
        for k,(lo,hi) in enumerate(BINS):
            q=obs&(margin>=lo)&(margin<hi)
            row["event_margin_bin%d_positive"%k]=int(q.sum())
            row["event_margin_bin%d_FNO_missed"%k]=int(np.count_nonzero(q&~ef))
            row["event_margin_bin%d_Persistence_missed"%k]=int(np.count_nonzero(q&~ep))
            row["event_margin_bin%d_FNO_FN_below"%k]=int(np.count_nonzero(q&below[:,lead]))
            row["event_margin_bin%d_FNO_FN_run_break"%k]=int(np.count_nonzero(q&run_break[:,lead]))
        # Conditional diagnostic on ORIGINAL truth-qualified event-day/cell units.
        # Truth-positive is defined independently of model predictions.
        qualified=obs
        fnmask=obs & ~ef
        localmiss=below[:,lead]
        hotmiss=run_break[:,lead]
        strata={"event":qualified,"FN":fnmask,"FN_below":localmiss,
                "FN_run_break":hotmiss}
        for name,mask in strata.items():
            count=int(mask.sum())
            row[f"cond_{name}_count"]=count
            row[f"cond_{name}_FNO_error_sum_K"]=float(np.sum((f-y)[mask],dtype=np.float64))
            row[f"cond_{name}_Persistence_error_sum_K"]=float(np.sum((p-y)[mask],dtype=np.float64))
            row[f"cond_{name}_true_margin_sum_K"]=float(np.sum((y-th[:,lead])[mask],dtype=np.float64))
            row[f"cond_{name}_FNO_margin_sum_K"]=float(np.sum((f-th[:,lead])[mask],dtype=np.float64))
            row[f"cond_{name}_Persistence_margin_sum_K"]=float(np.sum((p-th[:,lead])[mask],dtype=np.float64))
            row[f"cond_{name}_FNO_squared_error_sum_K2"]=float(np.sum(((f-y)[mask])**2,dtype=np.float64))
        if row["cond_event_count"]!=positives or row["cond_FN_count"]!=row["FNO_FN"]:
            raise ValueError("Conditional event or FN count mismatch")
        if row["cond_FN_below_count"]+row["cond_FN_run_break_count"]!=row["cond_FN_count"]:
            raise ValueError("Conditional FN mechanisms nonexhaustive")
        for k,(lo,hi) in enumerate(BINS):
            q=qualified & (y-th[:,lead]>=lo) & (y-th[:,lead]<hi)
            row[f"margin_bin{k}_event_FNO_error_sum_K"]=float(np.sum((f-y)[q],dtype=np.float64))
            row[f"margin_bin{k}_event_FNO_margin_sum_K"]=float(np.sum((f-th[:,lead])[q],dtype=np.float64))
            row[f"margin_bin{k}_event_Persistence_error_sum_K"]=float(np.sum((p-y)[q],dtype=np.float64))
            missed_bin=q&fnmask
            row[f"margin_bin{k}_FN_FNO_margin_sum_K"]=float(np.sum((f-th[:,lead])[missed_bin],dtype=np.float64))
        rows.append(row)
    return rows

def reconcile(rows,annual):
    if len(rows)!=5 or [r["lead"] for r in rows]!=list(range(1,6)):
        raise ValueError("Missing original individual forecast lead")
    for model in ("FNO","Persistence"):
        for count in COUNTS:
            if sum(x[f"{model}_{count}"] for x in rows)!=annual[model][count]:
                raise ValueError("Per-lead confusion fails original annual v640 source count")
    if sum(x["n_units"] for x in rows)!=annual["denominator"]:
        raise ValueError("Lead denominator changed")
    if sum(x["truth_event_positive"] for x in rows)!=annual["truth_event_days"]:
        raise ValueError("Truth event denominator changed")
    for model in ("FNO","Persistence"):
        aggregate=np.sqrt(sum(r["n_units"]*r[f"{model}_RMSE_K"]**2 for r in rows)/
                          sum(r["n_units"] for r in rows))
        if abs(aggregate-annual[f"five_day_mean_RMSE_{model}_K"])>1e-5:
            raise ValueError("Per-lead RMSE does not reproduce original v640 five-day RMSE")

def run(v603,v604,v611,v617,v639,v640,ckptdir,outdir):
    paths=[Path(x) for x in (v603,v604,v611,v617,v639,v640)]
    objects=[json.loads(p.read_text()) for p in paths]
    source,times,original=refuse_future_and_verify(*objects[:3])
    if objects[4].get("source_v611_SHA256")!=hashlib.sha256(paths[2].read_bytes()).hexdigest():
        raise ValueError("v639 source chain mismatch")
    for ix,n in enumerate(("603","604","611")):
        if objects[4].get("source_v"+n+"_SHA256")!=hashlib.sha256(paths[ix].read_bytes()).hexdigest():
            raise ValueError("Original metadata / Historical source changed")
    records=validate_manifest(objects[4],hashlib.sha256(paths[2].read_bytes()).hexdigest())
    audited=source_audit(paths[5].read_bytes())
    d640=objects[5]
    if d640.get("original_v639_manifest_sha256")!=hashlib.sha256(paths[4].read_bytes()).hexdigest():
        raise ValueError("v640 checkpoint manifest SHA mismatch")
    if d640.get("original_v617_P95_manifest_sha256")!=hashlib.sha256(paths[3].read_bytes()).hexdigest():
        raise ValueError("v640 P95 archive SHA mismatch")
    p95=objects[3]
    if p95.get("status")!=P95_STATUS or p95.get("original_future_SSP_tas_chunks_read")!=0:
        raise ValueError("Train-only original threshold archive changed")
    thresholds={r["GCM"]:r for r in p95["GCM_results"]}
    if set(thresholds)!=set(GCMS):raise ValueError("Original P95 source GCM mismatch")
    by_annual={(r["GCM"],r["seed"],r["epochs"],r["year"]):r for r in d640["annual_results"]}
    import torch
    torch.set_num_threads(2)
    export=[]
    hashes={}
    for g in GCMS:
        fixed_p95={}
        for m in (6,7,8):
            arr=np.asarray(thresholds[g]["monthly_train_only_P95_K_by_coarse_cell"][str(m)],dtype=np.float64)
            sha=hashlib.sha256(np.ascontiguousarray(arr).tobytes()).hexdigest()
            if arr.shape!=GRID_TARGETS[g] or sha!=thresholds[g]["monthly_train_only_P95_sha256"][str(m)]:
                raise ValueError("Train-only P95 source SHA mismatched")
            fixed_p95[m]=arr
        models=[(r,*restore(g,r,ckptdir)) for r in records if r["GCM"]==g]
        hashes[g]={}
        for year in VALID_YEARS:
            source_year,source_hash=get_verified_summer(g,year,source[g],
                      times[g]["experiments"]["historical"],original[(g,year)])
            hashes[g][str(year)]=source_hash
            if source_hash!=d640["source_per_year_Historical_chunk_SHA256"][g][str(year)]:
                raise ValueError("Original v640 annual TAS chunk SHA mismatch")
            coarse=downsample_fields(source_year,GRID_TARGETS[g])
            del source_year
            for r,model,mean,std in models:
                pred,persist,truth=build_five_day_trajectories(model,coarse,mean,std)
                data=summarize(pred,persist,truth,fixed_p95)
                original_row=by_annual[(g,r["seed"],r["epochs"],year)]
                reconcile(data,original_row)
                for d in data:
                    export.append({"GCM":g,"seed":r["seed"],"epochs":r["epochs"],
                         "year":year,"checkpoint_sha256":r["checkpoint_sha256"],**d})
                del pred,persist,truth
            del coarse
    if any(x["FNO_FN_same_day_at_or_below_P95"]+x["FNO_FN_same_day_above_P95_run_break"]!=x["FNO_FN"] or x["FNO_FN_run_break_streak_length_1"]+x["FNO_FN_run_break_streak_length_2"]!=x["FNO_FN_same_day_above_P95_run_break"] for x in export):
        raise ValueError("Source false negative partition failed")
    if len(export)!=600:raise ValueError("Expected original 12 arms x 10 years x 5 leads")
    result={"status":STATUS,"source_original_v640_sha256":hashlib.sha256(paths[5].read_bytes()).hexdigest(),
      "source_original_v641_replay_verified":audited["status"],
      "original_v639_checkpoint_sha256_verified":True,
      "original_v617_train_only_P95_sha256_verified":True,
      "original_2005_2014_tas_chunk_sha256_verified":True,
      "per_year_lead_confusion_and_aggregate_RMSE_reproduce_v640":True,
      "number_annual_lead_rows":len(export),
      "all_original_FNO_FN_partitioned":True,
      "conditional_event_and_FN_temperature_sums":True,
      "conditioned_on_truth_qualified_3day_event":True,
      "same_day_hot_but_nonqualifying_run_length_1_or_2":True,
      "margin_bins_K":[[a,b if np.isfinite(b) else None] for a,b in BINS],
      "event_miss_uses_qualified_3day_streak_not_single_P95_exceedance":True,
      "no_cross_launch_event_stitching":True,
      "validation_Historical_previously_inspected":True,
      "original_1970s_assessment_TAS_chunks_read":0,
      "future_SSP_TAS_chunks_read":0,
      "prospective_SSP_generalization":False,
      "no_model_retraining":True,
      "rows":export}
    out=Path(outdir)
    if out.exists():raise FileExistsError("Refuse overwrite of original result")
    out.mkdir(parents=True)
    (out/"v647_source_verified_600_lead_conditional_event_diagnostics.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    with (out/"v647_600_conditional_event_diagnostics.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(export[0]))
        w.writeheader();w.writerows(export)
    print(STATUS,"rows",len(export))
    for g in GCMS:
      for lead in range(1,6):
        rr=[x for x in export if x["GCM"]==g and x["lead"]==lead]
        tp=sum(x["FNO_TP"] for x in rr);pos=sum(x["truth_event_positive"] for x in rr)
        p_tp=sum(x["Persistence_TP"] for x in rr)
        print(f"LEAD {g} {lead} FNO_Recall={100*tp/pos:.4f}% Persistence_Recall={100*p_tp/pos:.4f}% delta={100*(tp-p_tp)/pos:+.4f}pp")
    return result

def main():
    a=argparse.ArgumentParser()
    for k in ("v603","v604","v611","v617","v639","v640","checkpoint-dir","output-dir"):
        a.add_argument("--"+k,required=True)
    z=a.parse_args()
    run(z.v603,z.v604,z.v611,z.v617,z.v639,z.v640,z.checkpoint_dir,z.output_dir)
if __name__=="__main__":main()
