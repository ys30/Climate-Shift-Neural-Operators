"""v5.87 AWI original frozen FNO4x, 5-day recursive Historical forecasts.

This is a source-backed FORECAST archive only. No calibration fitting, SSP
read, checkpoint selection or heat-event significance claim.
"""
from __future__ import annotations
import argparse, csv, json
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v529_awi_2040_contiguous_holdout import verified_frozen
from scripts.evaluate_cmip6_v524_awi_contiguous_summer import predict
from scripts.audit_cmip6_v582_independent_historical_daily_windows import verify, sha256

STATUS = "v587_REAL_AWI_ORIGINAL_FROZEN_FNO4X_PRE1980_HISTORICAL_LEAD5_NO_ADJUSTMENT"
SEEDS = (11, 22, 33)
WINDOWS = {"correction_fit": (1960, 1969), "untouched_validation": (1970, 1979)}
SHAPE = (26, 27)


def source_gates(source: Path, frozen, output: Path):
    manifest = json.loads(
        (source / "AWI_v586_actual_Historical_source_manifest.json").read_text()
    )
    if (manifest.get("status") !=
        "v586_REAL_AWI_CAMS_HISTORICAL_FULL_DAILY_SOURCE_ONLY"
        or manifest.get("GCM") != "AWI"
        or manifest.get("calendar") != "proleptic_gregorian"
        or manifest.get("native_grid_shape") != list(SHAPE)
        or manifest.get("forecast_or_calibration_performed") is not False):
        raise ValueError("Invalid actual AWI full Historical native source")
    entries = {v["role"]: v for v in manifest["windows"]}
    if set(entries) != set(WINDOWS):
        raise ValueError("Exactly two disjoint original AWI historical windows required")
    paths = {}
    for role, (start, end) in WINDOWS.items():
        entry = entries[role]
        path = source / f"AWI_{start}_{end}_historical_native_daily_TAS.npz"
        if (entry["years"] != [start, end] or entry["file"] != path.name
            or entry["days"] != (3653 if start == 1960 else 3652)
            or entry["sha256"] != sha256(path)):
            raise ValueError("AWI full-daily source artifact SHA/year mismatch")
        paths[role] = path
    preflight = verify(
        "AWI", paths["correction_fit"], paths["untouched_validation"],
        source / "AWI_historical_native_source_provenance.json",
        output.parent / "v587_AWI_source_preflight_again.json",
    )
    if preflight["forecast_model_evaluated"] is not False:
        raise ValueError("Source gate unexpectedly contains model forecasts")
    return paths


def summer_targets(dates, temps, start, end):
    origins, truths, months = [], [], []
    for year in range(start, end + 1):
        required = np.asarray(
            [f"{year}-06-{d:02d}" for d in range(1, 31)]
            + [f"{year}-07-{d:02d}" for d in range(1, 32)]
            + [f"{year}-08-{d:02d}" for d in range(1, 32)]
        )
        indices = np.flatnonzero((dates >= required[0]) & (dates <= required[-1]))
        if len(indices) != 92 or not np.array_equal(dates[indices], required):
            raise ValueError("AWI June 1-August 31 must have 92 consecutive days")
        summer = temps[indices]
        origins.append(summer[:87])
        truths.append(summer[5:])
        months.append([6] * 25 + [7] * 31 + [8] * 31)
    origin = np.stack(origins).astype(np.float32)
    truth = np.stack(truths).astype(np.float32)
    month = np.asarray(months, dtype=np.int8)
    if origin.shape != (10, 87, *SHAPE) or truth.shape != (10, 87, *SHAPE):
        raise ValueError("Incorrect 5-day AWI autoregressive origin/target cohort")
    return origin, truth, month


def run(historical, checkpoint_dir, source_dir, output_dir):
    import torch
    frozen = verified_frozen(historical, checkpoint_dir)
    if len(frozen["models"]) != 18 or len(frozen["checkpoint_sha256_by_arm"]) != 18:
        raise ValueError("Need all 18 original verified frozen AWI checkpoints")
    source, out = Path(source_dir), Path(output_dir)
    paths = source_gates(source, frozen, out)
    if out.exists():
        raise FileExistsError("Cannot replace frozen AWI historical predictions")
    torch.set_num_threads(1)
    rows = []
    archives = {}
    for role, (start, end) in WINDOWS.items():
        with np.load(paths[role], allow_pickle=False) as z:
            dates = np.asarray(z["native_dates"]).astype("U10")
            tas = np.asarray(z["daily_TAS_K"], dtype=np.float32)
            lat = np.asarray(z["latitude_degrees"], dtype=np.float64)
            lon = np.asarray(z["longitude_east_degrees"], dtype=np.float64)
        if tas.shape != ((3653 if start == 1960 else 3652), *SHAPE):
            raise ValueError("AWI real native Gregorian source day count mismatch")
        if (not np.array_equal(lat, frozen["latitude"]) or
            not np.allclose([lon[0], lon[-1]],
                            frozen["historical_lon_bounds"], rtol=0, atol=1e-8)):
            raise ValueError("AWI native source differs from frozen Historical grid")
        origin, truth, months = summer_targets(dates, tas, start, end)
        blob = {
            "reference_TAS_K": truth,
            "persistence_TAS_K": origin,
            "target_month": months,
            "native_latitude_degrees": lat,
            "native_longitude_east_degrees": lon,
            "historical_train_only_monthly_P95_K": frozen["local_p95"],
            "year_ids": np.arange(start, end + 1, dtype=np.int16),
            "original_Historical_training_mean_K": np.asarray(frozen["train_mean"]),
            "original_Historical_training_std_K": np.asarray(frozen["train_std"]),
        }
        for seed in SEEDS:
            flat = origin.reshape(870, 1, *SHAPE)
            for step in range(5):
                flat = predict(frozen, "fno", 3, seed, flat)
                if flat.shape != (870, 1, *SHAPE) or not np.isfinite(flat).all():
                    raise ValueError(f"AWI frozen FNO lead step {step + 1} invalid")
            pred = flat[:, 0].reshape(10, 87, *SHAPE)
            blob[f"fno4_seed_{seed}_TAS_K"] = pred
            rows.append({
                "GCM": "AWI", "role": role, "model": "FNO4x", "seed": seed,
                "forecast_lead_days": 5, "target_days": 870,
                "no_teacher_forcing": True, "source_sha256": sha256(paths[role]),
                "rmse_K_unweighted_diagnostic": float(np.sqrt(np.mean(
                    (pred.astype(np.float64) - truth.astype(np.float64)) ** 2
                ))),
            })
        rows.append({
            "GCM": "AWI", "role": role, "model": "Persistence", "seed": "",
            "forecast_lead_days": 5, "target_days": 870,
            "no_teacher_forcing": True, "source_sha256": sha256(paths[role]),
            "rmse_K_unweighted_diagnostic": float(np.sqrt(np.mean(
                (origin.astype(np.float64) - truth.astype(np.float64)) ** 2
            ))),
        })
        archives[role] = blob
    if len(rows) != 8:
        raise ValueError("Require AWI 2 periods times 3 frozen seeds + persistence")
    out.mkdir(parents=True)
    for role, blob in archives.items():
        np.savez_compressed(
            out / f"v587_AWI_{role}_original_frozen_lead5_daily_predictions.npz",
            **blob
        )
    with (out / "v587_AWI_two_Historical_windows_original_forecast_8rows.csv").open(
        "w", newline=""
    ) as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    result = {
        "status": STATUS, "GCM": "AWI",
        "source_windows": {k: list(v) for k, v in WINDOWS.items()},
        "original_checkpoint_model_count": len(frozen["models"]),
        "original_fno_loss_weight": 3,
        "seed_ids": list(SEEDS),
        "checkpoint_sha256_by_arm": frozen["checkpoint_sha256_by_arm"],
        "historical_training_npz_sha256": sha256(historical),
        "source_archive_sha256_by_role": {k: sha256(v) for k, v in paths.items()},
        "prediction_archive_sha256_by_role": {
            k: sha256(out / f"v587_AWI_{k}_original_frozen_lead5_daily_predictions.npz")
            for k in WINDOWS
        },
        "lead_days": 5, "year_count_per_role": 10, "target_days_per_year": 87,
        "SSP_data_opened": False, "correction_fitted": False,
        "heldout_correction_claimed": False, "teacher_forcing_after_origin": False,
        "backwards_in_Historical_time_not_prospective": True,
        "strict_older_84_row_cross_version_equivalence_pass": False,
        "strict_older_84_row_cross_version_matched": 81,
    }
    (out / "v587_AWI_real_Historical_frozen_forecast_manifest.json").write_text(
        json.dumps(result, indent=2) + "\n"
    )
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    for flag in ("historical", "checkpoint-dir", "source-dir", "output-dir"):
        p.add_argument("--" + flag, required=True)
    a = p.parse_args()
    result = run(a.historical, a.checkpoint_dir, a.source_dir, a.output_dir)
    print(json.dumps({
        "status": result["status"],
        "checkpoint_count": result["original_checkpoint_model_count"],
        "target_days_per_year": result["target_days_per_year"],
        "forecast_correction_fit": result["correction_fitted"],
    }, indent=2))
