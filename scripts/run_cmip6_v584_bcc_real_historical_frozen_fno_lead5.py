"""v5.84 original 18-source-checkpoint-verified BCC FNO4× Historical lead-five archive.

True 5-day recursive outputs for disjoint real Historical 1960-69 and
1970-79 each year June6-Aug31 (87 days per year). No adjustment, no
selection, no future SSP, no train/holdout leakage. Original Historical
P95 stays the fixed 1980-2004 source. Year boundaries are NEVER joined
in a persistent-event run.
"""
from __future__ import annotations
import argparse,csv,json,hashlib
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_bcc_v54_frozen_ssp import inspect_frozen_sources
from scripts.evaluate_cmip6_v523_bcc_contiguous_summer import predict
from scripts.audit_cmip6_v582_independent_historical_daily_windows import verify,sha256

STATUS="v584_REAL_BCC_ORIGINAL_FROZEN_FNO4X_PRE1980_HISTORICAL_LEAD5_NO_ADJUSTMENT"
SEEDS=(11,22,33)
WINDOWS={"correction_fit":(1960,1969),"untouched_validation":(1970,1979)}

def run(historical,checkpoint_dir,source_dir,output_dir):
    import torch
    frozen=inspect_frozen_sources(historical,checkpoint_dir)
    if len(frozen["checkpoints"])!=18 or len(frozen["checkpoint_sha_by_model"])!=18:
        raise ValueError("Original BCC historical checkpoint inventory incomplete")
    torch.set_num_threads(1)
    source=Path(source_dir)
    m=json.loads((source/"BCC_v583_actual_historical_source_manifest.json").read_text())
    if m.get("status")!="v583_BCC_ACTUAL_PRE1980_NATIVE_HISTORICAL_DAILY_CALIBRATION_HOLDOUT_SOURCE_ONLY" or m.get("future_SSP_data_read") is not False:
        raise ValueError("Only real original BCC native Historical 1960-79 source")
    paths={
      "correction_fit":source/"BCC_1960_1969_historical_native_daily_TAS.npz",
      "untouched_validation":source/"BCC_1970_1979_historical_native_daily_TAS.npz"}
    byname={row["role"]:row for row in m["historical_windows"]}
    if set(byname)!=set(WINDOWS):raise ValueError("Historical source windows incomplete")
    for role,p in paths.items():
        if sha256(p)!=byname[role]["sha256"]:
            raise ValueError("Original source full-daily SHA mismatch")
    audit=verify("BCC",paths["correction_fit"],paths["untouched_validation"],
           source/"BCC_historical_native_source_provenance.json",
           Path(output_dir).parent/"v584_source_preflight_check.json")
    if audit["forecast_model_evaluated"] is not False:
        raise ValueError("Source-only v582 preflight expected")
    out=Path(output_dir)
    if out.exists():raise FileExistsError("Do not overwrite original frozen predictions")
    rows=[];cohorts=[]
    prediction_blobs={}
    for role,(start,end) in WINDOWS.items():
        with np.load(paths[role],allow_pickle=False) as z:
            days=np.asarray(z["native_dates"]).astype("U10")
            temp=np.asarray(z["daily_TAS_K"],dtype=np.float32)
            lat=np.asarray(z["latitude_degrees"])
            lon=np.asarray(z["longitude_east_degrees"])
        if temp.shape!=((end-start+1)*365,23,23):
            raise ValueError("Historical native noleap daily grid count changed")
        if not np.array_equal(lat,frozen["lat"]) or not np.array_equal(lon,frozen["lon"]):
            raise ValueError("Original Historical training grid differs from newly sourced native daily blocks")
        origin=[];truth=[];months=[];year_ids=[]
        for yr in range(start,end+1):
            indices=np.where((days>=f"{yr}-06-01")&(days<=f"{yr}-08-31"))[0]
            expected=np.array([f"{yr}-06-{d:02d}" for d in range(1,31)]+
                [f"{yr}-07-{d:02d}" for d in range(1,32)]+
                [f"{yr}-08-{d:02d}" for d in range(1,32)])
            if len(indices)!=92 or not np.array_equal(days[indices],expected):
                raise ValueError("Historical original summer 92 consecutive source days absent")
            summer=temp[indices]
            origin.append(summer[:87])
            truth.append(summer[5:])
            months.append(np.array([6]*25+[7]*31+[8]*31,dtype=np.int8))
            year_ids.append(yr)
        origin=np.stack(origin).astype(np.float32)
        truth=np.stack(truth).astype(np.float32)
        months=np.stack(months)
        if origin.shape!=truth.shape!=(10,87,23,23):
            raise ValueError("Invalid true 5-day origin/target alignment")
        blob={
          "reference_TAS_K":truth,
          "persistence_TAS_K":origin,
          "target_month":months,
          "native_latitude_degrees":lat,
          "native_longitude_east_degrees":lon,
          "historical_train_only_monthly_P95_K":frozen["p95"],
          "year_ids":np.asarray(year_ids,dtype=np.int16),
          "original_Historical_training_mean_K":np.array(frozen["mean"]),
          "original_Historical_training_std_K":np.array(frozen["sd"])
        }
        for seed in SEEDS:
            flat=origin.reshape(870,1,23,23)
            for _ in range(5):
                flat=predict(frozen,"fno",3,seed,flat)
                if flat.shape!=(870,1,23,23) or not np.isfinite(flat).all():
                    raise ValueError("Original frozen BCC 5-step inference invalid")
            pred=flat[:,0].reshape(10,87,23,23)
            blob[f"fno4_seed_{seed}_TAS_K"]=pred
            rows.append({
              "GCM":"BCC","role":role,"model":"FNO4x",
              "seed":seed,"year_count":10,"same_target_days_per_year":87,
              "forecast_lead_days":5,"no_teacher_forcing":True,
              "source_sha256":sha256(paths[role]),
              "native_prediction_shape":"10x87x23x23",
              "RMSE_all_870_native_target_days_K":float(np.sqrt(np.mean((pred.astype(float)-truth.astype(float))**2))),
              "mean_error_all_870_native_target_days_K":float(np.mean(pred.astype(float)-truth.astype(float)))
            })
        rows.append({
          "GCM":"BCC","role":role,"model":"Persistence",
          "seed":"","year_count":10,"same_target_days_per_year":87,
          "forecast_lead_days":5,"no_teacher_forcing":True,
          "source_sha256":sha256(paths[role]),
          "native_prediction_shape":"10x87x23x23",
          "RMSE_all_870_native_target_days_K":float(np.sqrt(np.mean((origin.astype(float)-truth.astype(float))**2))),
          "mean_error_all_870_native_target_days_K":float(np.mean(origin.astype(float)-truth.astype(float)))
        })
        prediction_blobs[role]=blob
    if len(rows)!=8:raise ValueError("Require 2 blocks × 3 original seed FNO + Persistence")
    out.mkdir(parents=True)
    for role,blob in prediction_blobs.items():
        np.savez_compressed(out/f"v584_BCC_{role}_original_frozen_lead5_daily_predictions.npz",**blob)
    with (out/"v584_BCC_two_Historical_windows_original_forecast_8rows.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    result={
      "status":STATUS,"GCM":"BCC","historical_periods":WINDOWS,
      "independent_GCM_count":1,
      "historical_source_CI_run":47555089655,
      "frozen_checkpoint_source_training": "BCC original 1980-2004 sparse Historical",
      "original_checkpoint_model_count":18,
      "original_fno_weight":3,
      "original_fno_seed_set":list(SEEDS),
      "original_checkpoint_SHA256":frozen["checkpoint_sha_by_model"],
      "original_training_Historical_npz_SHA256":sha256(historical),
      "native_full_daily_source_SHA256_by_role":{k:sha256(v) for k,v in paths.items()},
      "prediction_archive_SHA256_by_role":{
          role:sha256(out/f"v584_BCC_{role}_original_frozen_lead5_daily_predictions.npz")
          for role in WINDOWS},
      "years_in_each_block":10,
      "native_verification_target_days_per_year":87,
      "original_true_forecast_lead_days":5,
      "continuous_event_runs_must_be_evaluated_per_year":True,
      "source_preflight_manifest_SHA256":sha256(out.parent/"v584_source_preflight_check.json"),
      "fit_block_evaluated_for_source_baseline_only":True,
      "validation_block_evaluated_for_source_baseline_only":True,
      "SSP_test_targets_opened":False,
      "correction_parameters_fitted":False,
      "calibration_policy_selected":False,
      "genuine_holdout_corrected_skill_claimed":False,
      "causal_mediation_established":False,
      "strict_older_original_cross_version_84row_equivalence_pass":False,
      "strict_older_original_cross_version_matched":81,
      "note":"Real original frozen BCC true lead5 pre1980 source forecasts; before ANY parameter fit or policy selection."
    }
    (out/"v584_BCC_real_Historical_frozen_forecast_manifest.json").write_text(
        json.dumps(result,indent=2)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("historical","checkpoint-dir","source-dir","output-dir"):
        p.add_argument("--"+key,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.historical,a.checkpoint_dir,a.source_dir,a.output_dir),indent=2))
