"""E1 v6.26 reserved 1970s-only frozen selected-offset internal assessment.

Use v6.25 source-SHA-frozen selected 1960s-only FPR-policy offsets. For
each GCM re-evaluate original 1970–1979 Historical JJA TAS against exactly
the selected FNO offset; never test unselected offsets on 1970s. Read the
original v6.13 FNO checkpoints and original v6.17 immutable 1980–2004
monthly coarse-grid P95 without refitting. Native original Historical source
SHA must match v6.22 original pre1980 QC per year. This is an INTERNAL,
previously source-inspected older-Historical assessment, NOT independent
prospective SSP generalization or an untouched validation study.
"""
from __future__ import annotations
import argparse,hashlib,json,math
from pathlib import Path
import numpy as np
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    get_verified_summer,downsample_fields,GRID_TARGETS
)
from scripts.evaluate_cmip6_v615_frozen_historical_recursive_leads import (
    check_sources,build_frozen_model
)
from scripts.evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity import (
    per_year_event_scores,build_five_day_trajectories,MONTHS,OFFSETS_K
)
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS

STATUS="v626_FROZEN_1960S_SELECTED_FNO_OFFSETS_1970S_INTERNAL_HISTORICAL_ASSESSMENT_NOT_BLIND"
ASSESS=tuple(range(1970,1980))
CAL=tuple(range(1960,1970))

def run(paths,ckpt_dir,outdir):
    keys=("v603","v604","v611","v613","v614","v617","v622","v623","v624","v625")
    ps={k:Path(paths[k]) for k in keys}
    raw={k:ps[k].read_bytes() for k in keys}
    d={k:json.loads(raw[k]) for k in keys}
    sha=lambda k:hashlib.sha256(raw[k]).hexdigest()
    if (d["v625"].get("status")!="v625_SOURCE_LOCKED_1960S_ONLY_FPR_BUDGET_FROZEN_OFFSET_SELECTION_NO_1970S"
        or d["v625"].get("original_v624_JSON_SHA256")!=sha("v624")
        or d["v625"].get("calibration_years")!=list(CAL)
        or d["v625"].get("reserved_1970s_assessment_years")!=list(ASSESS)
        or d["v625"].get("assessment_1970s_TAS_chunks_read")!=0
        or d["v625"].get("future_SSP_TAS_chunks_read")!=0
        or d["v625"].get("new_FNO_training") is not False
        or d["v625"].get("P95_recalibration") is not False
        or d["v625"].get("target_FPR_budget_calibration_same_1960s_Persistence") is not True
        or d["v624"].get("status")!="v624_PRE1980_1960S_ONLY_FROZEN_FNO_P95_FIXED_OFFSET_CALIBRATION_EXPLORATION_NO_1970S"
        or d["v624"].get("reserved_1970s_tas_chunks_opened")!=0
        or d["v623"].get("status")!="v623_FROZEN_PRE1980_HISTORICAL_CALIBRATION_1960S_ASSESSMENT_1970S_COHORT_MANIFEST_NO_FIT"
        or d["v623"].get("internal_assessment_reserved_years")!=list(ASSESS)
        or d["v623"].get("calibration_candidate_years")!=list(CAL)
        or d["v622"].get("status")!="v622_TWO_GCM_PRE1980_40_ORIGINAL_HISTORICAL_JJA_SOURCE_QC_ONLY"
        or d["v622"].get("immutable_source_manifest_SHA256",{}).get("v621") is None
        or d["v623"].get("original_source_JSON_SHA256",{}).get("v622")!=sha("v622")
        or d["v617"].get("status")!="v617_TWO_GCM_FROZEN_HISTORICAL_JJA_MONTHLY_TRAIN_P95_FIVEDAY_EVENT_RUNS_NOT_BLIND"
        or d["v617"].get("source_v613_SHA256")!=sha("v613")):
        raise ValueError("Immutable 1960s-selected 1970s assessment source SHA chain invalid")
    selected={x["GCM"]:x for x in d["v625"]["GCM_results"]}
    old_p95={x["GCM"]:x for x in d["v617"]["GCM_results"]}
    original={(x["GCM"],x["Historical_year"]):x for x in d["v622"]["rows"]}
    if (set(selected)!=set(GCMS) or set(old_p95)!=set(GCMS) or
        len(original)!=40 or set(original)!={(g,year) for g in GCMS for year in range(1960,1980)}):
        raise ValueError("Original source cohort inventory incomplete")
    source,times,_,records,ckpts=check_sources(
        d["v603"],d["v604"],d["v611"],d["v613"],d["v614"],ckpt_dir)
    import torch
    torch.set_num_threads(2)
    results=[]
    for g in GCMS:
        policy=selected[g]
        offset=policy["selected_offset_K"]
        if (policy["no_feasible_offset"] is True or offset not in OFFSETS_K
            or policy["years_used_for_selection"]!=list(CAL)
            or policy["selected_operating_point"]["offset_K"]!=offset
            or policy["selected_operating_point"]["within_baseline_FPR_budget"] is not True):
            raise ValueError("Frozen original GCM 1960s FPR budget policy has no feasible offset")
        model,center,scale=build_frozen_model(g,ckpts[g],records[g])
        thresholds={m:np.array(old_p95[g]["monthly_train_only_P95_K_by_coarse_cell"][str(m)],
                                dtype=np.float64) for m in MONTHS}
        for m in MONTHS:
            digest=hashlib.sha256(np.ascontiguousarray(thresholds[m]).tobytes()).hexdigest()
            if (digest!=old_p95[g]["monthly_train_only_P95_sha256"][str(m)]
                or thresholds[m].shape!=GRID_TARGETS[g]):
                raise ValueError("Original fixed training 1980-2004 P95 grid SHA changed")
        annual=[]
        for year in ASSESS:
            prev=original[(g,year)]
            if (prev.get("full_native_grid_finite") is not True
                or prev.get("original_v621_calendar_indices_replayed") is not True
                or prev.get("daily_next_day_Persistence_pairs")!=92):
                raise ValueError("Original pre1980 native source QC failed")
            native,chunk_sha=get_verified_summer(g,year,source[g],
                   times[g]["experiments"]["historical"],prev)
            coarse=downsample_fields(native,GRID_TARGETS[g])
            del native
            forecast,baseline,truth=build_five_day_trajectories(model,coarse,center,scale)
            scores=per_year_event_scores(thresholds,forecast,baseline,truth,offset=offset)
            annual.append({
               "Historical_year":year,
               "selected_1960s_only_offset_K":offset,
               "original_native_source_chunk_SHA256":chunk_sha,
               "selected_frozen_FNO_vs_Persistence_event_scores":scores,
               "fno_RMSE_by_recursive_day_K":[
                    float(np.sqrt(np.mean((forecast[:,i].astype(np.float64)-truth[:,i])**2)))
                    for i in range(5)],
               "Persistence_RMSE_by_recursive_day_K":[
                    float(np.sqrt(np.mean((baseline[:,i].astype(np.float64)-truth[:,i])**2)))
                    for i in range(5)],
               "no_1970s_offset_selection":True
            })
            del coarse,forecast,baseline,truth
        if len(annual)!=10:raise ValueError("Original ten reserved years missing")
        results.append({
            "GCM":g,"selected_offset_from_1960s_K":offset,
            "original_v613_checkpoint_SHA256":records[g]["checkpoint_SHA256"],
            "original_train_only_P95_SHA256_by_month":old_p95[g]["monthly_train_only_P95_sha256"],
            "source_assessment_Historical_years":list(ASSESS),
            "per_year_internal_assessment":annual,
            "previous_original_1960s_policy_LOYO_stable":policy["LOYO_all_10_same_as_full_selection"]
        })
    report={
      "status":STATUS,"GCMs":list(GCMS),
      "calibration_years_not_reopened":list(CAL),
      "internal_assessment_years":list(ASSESS),
      "assessment_only_frozen_selected_offset":True,
      "other_four_offsets_not_evaluated_on_1970s":True,
      "original_source_SHA256":{k:sha(k) for k in keys},
      "no_new_FNO_training":True,"P95_refitted":False,
      "1970s_used_to_select_or_modify_offset":False,
      "future_SSP_tas_chunks_read":0,
      "independent_prospective_SSP_skill_claim":False,
      "1970s_original_native_temperature_replayed":True,
      "prior_1970s_native_source_QC_inspected":True,
      "early_Historical_internal_assessment_only":True,
      "GCM_results":results
    }
    out=Path(outdir)
    if out.exists():raise FileExistsError("Never overwrite original frozen 1970s assessment")
    out.mkdir(parents=True)
    (out/"v626_two_GCM_frozen_1970s_only_selected_offset_event_assessment_NOT_BLIND.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v611","v613","v614","v617","v622","v623","v624","v625"):
        p.add_argument("--"+k+"-source",required=True)
    p.add_argument("--v613-checkpoint-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    report=run({k:getattr(a,k+"_source") for k in
       ("v603","v604","v611","v613","v614","v617","v622","v623","v624","v625")},
       a.v613_checkpoint_dir,a.output_dir)
    print(json.dumps({k:v for k,v in report.items() if k!="GCM_results"},indent=2))
