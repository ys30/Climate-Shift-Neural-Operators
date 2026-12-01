"""E1 v5.68 — original frozen AWI/CAMS source-replay daily TAS exporter.

Exactly the original v5.34 / v5.36 read and predict functions; no SSP refit.
Only release a full set after all original three-day per-seed mean
Recall/Precision metrics reproduce the independent historical-frozen refs.
Outputs are forecast data for later calibration, NOT calibrated results.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v534_awi_duration_sensitivity import (
    event,check_match,summarize,reference_gate,YEARS,SSPS,SEEDS,WEIGHTS)
from scripts.evaluate_cmip6_v536_cams_duration_sensitivity import gate as cams_gate
from scripts.evaluate_cmip6_v529_awi_2040_contiguous_holdout import verified_frozen
from scripts.evaluate_cmip6_v524_awi_contiguous_summer import read_awi_91, predict as awi_predict
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import (
    real_future_91,fixed_prediction)
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen,manifest_for_CAMS
from scripts.evaluate_cmip6_v48_frozen_ssp import manifest_entry
from scripts.audit_cmip6_catalog import read_catalog,select_pairs

def _sha(path: Path) -> str:
    h=hashlib.sha256()
    with path.open("rb") as file:
        for piece in iter(lambda:file.read(1<<20),b""):
            h.update(piece)
    return h.hexdigest()

def prepare(gcm, historical, metadata, arm_dir, catalog):
    """Check all frozen checkpoints and Historical provenance BEFORE SSP access."""
    if gcm=="AWI":
        frozen=verified_frozen(historical,arm_dir)
        if len(frozen.get("models",{}))!=18 or len(frozen.get("checkpoint_sha256_by_arm",{}))!=18:
            raise ValueError("AWI original frozen checkpoint set incomplete")
        # Original AWI native Historical archive has longitude bounds in companion JSON.
        meta=json.loads(Path(metadata).read_text())
        if (meta.get("dataset_sha256")!=_sha(Path(historical))
            or meta.get("NPZ_contains_only_historical") is not True
            or meta.get("ssp_test_data_read") is not False
            or meta.get("region_grid_shape")!=[26,27]
            or len(meta.get("longitude_east_bounds",[]))!=2
            or not np.allclose(meta.get("latitude_degrees",[]),frozen["latitude"],rtol=0,atol=1e-8)):
            raise ValueError("AWI Historical native geometry or companion SHA invalid")
        frozen["historical_lon_bounds"]=meta["longitude_east_bounds"]
        row=manifest_entry(json.loads(Path(catalog).read_text()))
        sha=frozen["checkpoint_sha256_by_arm"]
        return frozen,row,sha
    if gcm=="CAMS":
        frozen=inspect_frozen(historical,metadata,arm_dir)
        if len(frozen.get("checkpoints",{}))!=18:
            raise ValueError("CAMS original frozen checkpoint set incomplete")
        src,src_sha=read_catalog()
        selected=select_pairs(src,src_sha,max_models=12)
        row=manifest_for_CAMS(selected,frozen)
        sha={f"{m}_weight{w}_seed{s}":v["sha256"]
             for (m,w,s),v in frozen["checkpoints"].items()}
        return frozen,row,sha
    raise ValueError("Only AWI and CAMS supported; BCC has its own original exporter")

def export(gcm,frozen,row,sha,reference_2040,reference_2050,output_dir):
    for year,ref in ((2040,reference_2040),(2050,reference_2050)):
        if gcm=="AWI":
            reference_gate(ref,year,sha)
        elif gcm=="CAMS":
            cams_gate(ref,year,frozen)
        else:
            raise ValueError("Unsupported original GCM")
    if len(sha)!=18:
        raise ValueError("Original 18 checkpoint SHA manifest missing")
    out=Path(output_dir)
    if out.exists():
        raise FileExistsError("Never overwrite original source replay export")
    import torch
    torch.set_num_threads(1)
    manifest={
        "status":"v568_"+gcm+"_original_frozen_native_91day_TAS_source_replay",
        "GCM":gcm,"independent_GCM_count":1,
        "original_historical_only_checkpoints":18,
        "checkpoint_sha":sha,"calibration_performed":False,
        "historical_calibration_split_verified":False,
        "ssp_fitted":False,"cases":[]}
    out.mkdir(parents=True)
    try:
        for year,ref in ((2040,reference_2040),(2050,reference_2050)):
            for ssp in SSPS:
                if gcm=="AWI":
                    X,Y,months,source=read_awi_91(row[ssp]["store"],ssp,frozen,year=year)
                    p95,lat=frozen["local_p95"],frozen["latitude"]
                    forecast_fn=awi_predict
                    shape=(91,1,26,27)
                else:
                    X,Y,months,source=real_future_91(row[ssp]["store"],ssp,frozen,year=year)
                    p95,lat=frozen["p95"],frozen["lat"]
                    forecast_fn=fixed_prediction
                    shape=(91,1,*frozen["shape"])
                if X.shape!=shape or Y.shape!=shape or p95.shape!=(12,*shape[2:]):
                    raise ValueError("Original native daily source grid/time changed")
                # Original target days are June 2–August 31, not an arbitrary
                # 91-day selection with a superficially valid summer label.
                expected_months=np.array([6]*29+[7]*31+[8]*31,dtype=np.int64)
                if not np.array_equal(np.asarray(months),expected_months):
                    raise ValueError("Original 91-day target-month sequence changed")
                arrays={
                    "reference_TAS_K":Y[:,0].astype(np.float32),
                    "persistence_TAS_K":X[:,0].astype(np.float32),
                    "target_month":np.asarray(months,dtype=np.uint8),
                    "historical_monthly_p95_K":np.asarray(p95,dtype=np.float32),
                    "native_latitude_degrees":np.asarray(lat,dtype=np.float64),
                }
                if gcm=="CAMS":
                    arrays["native_longitude_degrees"]=np.asarray(frozen["lon"],dtype=np.float64)
                baseline=event(X,Y,months,p95,lat,3)
                original=ref["scenarios"][ssp]
                for metric in ("event_day_recall","event_day_precision"):
                    check_match(baseline[metric],original["persistence"][metric],
                                f"{gcm}/{year}/{ssp}/persistence/{metric}")
                for weight in WEIGHTS:
                    per_seed=[]
                    for seed in SEEDS:
                        pred=forecast_fn(frozen,"fno",weight,seed,X)
                        if pred.shape!=shape or not np.isfinite(pred).all():
                            raise ValueError("Invalid original frozen daily FNO prediction")
                        per_seed.append(event(pred,Y,months,p95,lat,3))
                        # Retain the inference tensor's original dtype. The
                        # archived event mask was evaluated BEFORE export;
                        # forcing float32 here can flip a handful of native
                        # pixels exactly at the strict Historical P95 border.
                        # A lossy round-trip is not valid zero-offset replay.
                        arrays[f"fno_weight_{weight}_seed_{seed}_TAS_K"]=np.array(
                            pred[:,0],copy=True)
                    for metric in ("event_day_recall","event_day_precision"):
                        check_match(summarize(per_seed,metric),
                                    original["models"]["fno"][str(weight)][metric]["mean"],
                                    f"{gcm}/{year}/{ssp}/fno/{weight}/{metric}")
                filename=f"{gcm}_{year}_{ssp}_original_native_daily_TAS.npz"
                path=out/filename
                np.savez_compressed(path,**arrays)
                manifest["cases"].append({
                    "year":year,"scenario":ssp,"source":source,
                    "archive":filename,"sha256":_sha(path),
                    "shape":list(shape[0:1]+shape[2:]),"seeds":list(SEEDS),
                    "weights":list(WEIGHTS),"original_3day_recall_precision_reproduced":True,
                    "arrays":sorted(arrays),
                    "AWI_longitude_bounds_east":frozen["historical_lon_bounds"] if gcm=="AWI" else None,
                })
        if len(manifest["cases"])!=4:
            raise ValueError("Original four correlated conditions missing")
        (out/f"v568_{gcm}_daily_export_manifest.json").write_text(
            json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    except Exception:
        for p in out.glob("*.npz"):p.unlink()
        (out/f"v568_{gcm}_daily_export_manifest.json").unlink(missing_ok=True)
        raise
    return manifest

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--gcm",choices=("AWI","CAMS"),required=True)
    for key in ("historical","metadata","arm-dir","reference-2040","reference-2050","output-dir"):
        p.add_argument("--"+key,required=True)
    p.add_argument("--catalog",help="Required AWI catalog manifest; CAMS uses original pinned catalog")
    a=vars(p.parse_args())
    if a["gcm"]=="AWI" and not a["catalog"]:
        p.error("--catalog required for AWI")
    frozen,row,sha=prepare(a["gcm"],a["historical"],a["metadata"],a["arm_dir"],a["catalog"])
    outcome=export(a["gcm"],frozen,row,sha,
        json.loads(Path(a["reference_2040"]).read_text()),
        json.loads(Path(a["reference_2050"]).read_text()),a["output_dir"])
    print(json.dumps({"status":outcome["status"],"cases":len(outcome["cases"]),
                      "calibration_performed":False},indent=2))

if __name__=="__main__":
    main()
