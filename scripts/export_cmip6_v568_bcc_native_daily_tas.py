"""E1 v5.68 BCC native continuous TAS export from original frozen checkpoints.

No retraining or threshold optimization. Export is gated against independently
archived v5.23/v5.30 BCC 3-day event-day Recall/Precision benchmarks.
The source JSON contains three-seed means; this script never averages Kelvin
forecasts before classifying events.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

from scripts.evaluate_cmip6_bcc_v54_frozen_ssp import inspect_frozen_sources
from scripts.evaluate_cmip6_v523_bcc_contiguous_summer import read_bcc_91, predict
from scripts.audit_cmip6_bcc_regional_pairs import get_model
from scripts.evaluate_cmip6_v535_bcc_duration_sensitivity import gate
from scripts.evaluate_cmip6_v534_awi_duration_sensitivity import (
    event, check_match, summarize, YEARS, SSPS, SEEDS, WEIGHTS
)

def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            h.update(block)
    return h.hexdigest()

def export(frozen, manifest, ref_2040, ref_2050, outdir):
    if len(frozen.get("checkpoints", {})) != 18:
        raise ValueError("All original 18 frozen BCC checkpoints are required")
    for year, reference in ((2040, ref_2040), (2050, ref_2050)):
        gate(reference, year, frozen)
    dest = Path(outdir)
    if dest.exists():
        raise FileExistsError("Refuse to overwrite immutable v5.68 source arrays")
    row = get_model(manifest)
    # Do not read any SSP before checkpoint and source benchmark gates above.
    import torch
    torch.set_num_threads(1)
    manifest_out = {
        "status": "v568_BCC_original_daily_TAS_export_3day_source_replayed",
        "independent_GCM_count": 1,
        "GCM": "BCC-CSM2-MR",
        "original_historical_only_checkpoints": 18,
        "checkpoint_sha": frozen["checkpoint_sha_by_model"],
        "ssp_fitted": False,
        "calibration_performed": False,
        "historical_calibration_split_verified": False,
        "cases": [],
    }
    dest.mkdir(parents=True)
    try:
        for year, original_ref in ((2040, ref_2040), (2050, ref_2050)):
            for scenario in SSPS:
                X,Y,months,source = read_bcc_91(row[scenario]["store"],scenario,frozen,year=year)
                if X.shape != (91, 1, 23, 23) or Y.shape != X.shape:
                    raise ValueError("Changed original BCC daily native window")
                expected_months=np.array([6]*29+[7]*31+[8]*31,dtype=np.int64)
                if not np.array_equal(np.asarray(months),expected_months):
                    raise ValueError("Original 91-day BCC target-month sequence changed")
                arrays = {
                    "reference_TAS_K": Y[:,0].astype(np.float32),
                    "persistence_TAS_K": X[:,0].astype(np.float32),
                    "target_month": np.asarray(months, dtype=np.uint8),
                    "historical_monthly_p95_K": np.asarray(frozen["p95"],dtype=np.float32),
                    "native_latitude_degrees": np.asarray(frozen["lat"],dtype=np.float64),
                    "native_longitude_degrees": np.asarray(frozen["lon"],dtype=np.float64),
                }
                t = original_ref["scenarios"][scenario]
                p = event(X,Y,months,frozen["p95"],frozen["lat"],3)
                for metric in ("event_day_recall","event_day_precision"):
                    check_match(p[metric], t["persistence"][metric],
                                f"BCC/{year}/{scenario}/Persistence/{metric}")
                for weight in WEIGHTS:
                    seed_rows = []
                    for seed in SEEDS:
                        forecast = predict(frozen,"fno",weight,seed,X)
                        if forecast.shape != X.shape or not np.isfinite(forecast).all():
                            raise ValueError("Original FNO forecast absent or invalid")
                        arrays[f"fno_weight_{weight}_seed_{seed}_TAS_K"] = forecast[:,0].astype(np.float32)
                        seed_rows.append(event(forecast,Y,months,frozen["p95"],frozen["lat"],3))
                    for metric in ("event_day_recall","event_day_precision"):
                        result = summarize(seed_rows, metric)
                        original=t["models"]["fno"][str(weight)][metric]["mean"]
                        check_match(result,original,
                                    f"BCC/{year}/{scenario}/FNO/{weight}/{metric}")
                name = f"BCC_{year}_{scenario}_original_daily_TAS.npz"
                file_path = dest/name
                np.savez_compressed(file_path, **arrays)
                manifest_out["cases"].append({
                    "year":year,"scenario":scenario,"original_source":source,
                    "archive":name,"sha256":sha256(file_path),
                    "shape":[91,23,23],"weights":[0,3],
                    "seeds":list(SEEDS),"original_3day_recall_precision_reproduced":True,
                    "arrays":sorted(arrays),
                })
        if len(manifest_out["cases"]) != 4:
            raise ValueError("Require all BCC 2040/2050 x SSP245/585 source cases")
        (dest/"v568_BCC_native_daily_export_manifest.json").write_text(
            json.dumps(manifest_out,indent=2,allow_nan=False)+"\n")
    except Exception:
        # Partial archive is never an evidence artifact.
        for p in dest.glob("*.npz"):
            p.unlink()
        (dest/"v568_BCC_native_daily_export_manifest.json").unlink(missing_ok=True)
        raise
    return manifest_out

def main():
    p=argparse.ArgumentParser()
    for key in ("historical","arm-dir","manifest","reference-2040","reference-2050","output-dir"):
        p.add_argument("--"+key,required=True)
    a=vars(p.parse_args())
    frozen=inspect_frozen_sources(Path(a["historical"]),Path(a["arm_dir"]))
    summary=export(
        frozen,json.loads(Path(a["manifest"]).read_text()),
        json.loads(Path(a["reference_2040"]).read_text()),
        json.loads(Path(a["reference_2050"]).read_text()),
        a["output_dir"]
    )
    print(json.dumps({"status":summary["status"],"original_cases":len(summary["cases"]),
                      "calibration_performed":False},indent=2))

if __name__ == "__main__":
    main()
