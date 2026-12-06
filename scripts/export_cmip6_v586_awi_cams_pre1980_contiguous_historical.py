"""v5.86 AWI/CAMS full daily Historical 1960s-fit / 1970s-holdout source export.

Source extraction ONLY; never fit or score forecasts. Calendar-native dates are
decoded from CF metadata. Previous sparse Historical training data is metadata
provenance, not a substitute for full daily trajectories.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np

from scripts.audit_cmip6_awi_daily_pairs import contiguous_span
from scripts.audit_cmip6_v582_independent_historical_daily_windows import (
    CALENDARS, native_days, sha256, verify,
)

MODELS = {"AWI": "AWI-CM-1-1-MR", "CAMS": "CAMS-CSM1-0"}
MEMBERS = {"AWI": "r1i1p1f1", "CAMS": "r2i1p1f1"}
GRID = "gn"
WINDOWS = (
    ("correction_fit", 1960, 1969),
    ("untouched_validation", 1970, 1979),
)


def source_identity(gcm: str, manifest: dict, previous: dict) -> tuple[str, str]:
    if gcm not in MODELS:
        raise ValueError("Only original AWI/CAMS GCMs")
    candidates = [
        item for item in manifest.get("selected_candidates", [])
        if (item.get("source_id"), item.get("member_id"), item.get("grid_label"))
        == (MODELS[gcm], MEMBERS[gcm], GRID)
    ]
    if len(candidates) != 1:
        raise ValueError("Exactly one original member-grid source required")
    src = candidates[0]["historical"]["store"]
    catalog_sha = manifest.get("catalog_sha256")
    if (not isinstance(catalog_sha, str) or len(catalog_sha) != 64
        or not src.startswith("gs://cmip6/")
        or f"/{MODELS[gcm]}/" not in src
        or f"/{MEMBERS[gcm]}/" not in src
        or "/historical/" not in src or "/day/tas/" not in src):
        raise ValueError("Unverified original Historical TAS store or catalog")
    if gcm == "AWI":
        if (previous.get("status") !=
            "v45_historical_dense_sparsely_sampled_training_ready_no_model_training"
            or previous.get("source") != src
            or previous.get("source_catalog_sha256") != catalog_sha
            or previous.get("model") != MODELS[gcm]
            or previous.get("member") != MEMBERS[gcm]
            or previous.get("grid") != GRID
            or previous.get("region_grid_shape") != [26, 27]
            or previous.get("train_years") != [1980, 2004]
            or previous.get("validation_years") != [2005, 2014]
            or previous.get("ssp_test_data_read") is not False):
            raise ValueError("AWI original v4.5 frozen Historical provenance mismatch")
    else:
        if (previous.get("status") !=
            "v516_CAMS_native_historical_only_1140_pairs_training_ready"
            or previous.get("source_store") != src
            or previous.get("catalog_sha256") != catalog_sha
            or previous.get("source_id") != MODELS[gcm]
            or previous.get("member_id") != MEMBERS[gcm]
            or previous.get("grid_label") != GRID
            or previous.get("train_years") != [1980, 2004]
            or previous.get("validation_years") != [2005, 2014]
            or previous.get("ssp_data_opened") is not False):
            raise ValueError("CAMS original v5.16 frozen Historical provenance mismatch")
    return src, catalog_sha


def decode_native_dates(values, units: str, calendar: str) -> np.ndarray:
    import cftime
    numeric = np.asarray(values, dtype=np.float64)
    if (numeric.ndim != 1 or len(numeric) == 0 or
        not np.isfinite(numeric).all() or not np.all(np.diff(numeric) > 0)):
        raise ValueError("Nonmonotonic native CF dates")
    dates = cftime.num2date(numeric, units=units, calendar=calendar,
                           only_use_cftime_datetimes=True)
    return np.asarray([f"{d.year:04d}-{d.month:02d}-{d.day:02d}" for d in dates],
                      dtype="U10")


def select_native_window(all_dates: np.ndarray, start: int, end: int,
                         calendar: str) -> np.ndarray:
    expected = native_days(start, end, calendar)
    i = int(np.searchsorted(all_dates, expected[0], side="left"))
    j = i + len(expected)
    if j > len(all_dates) or not np.array_equal(all_dates[i:j], expected):
        raise ValueError(f"Missing/duplicate Historical native daily dates {start}-{end}")
    return np.arange(i, j, dtype=np.int64)


def export(gcm: str, manifest_path: str, previous_path: str, output_dir: str):
    import fsspec
    import xarray as xr
    manifest = json.loads(Path(manifest_path).read_text())
    previous = json.loads(Path(previous_path).read_text())
    src, catalog_sha = source_identity(gcm, manifest, previous)
    root = Path(output_dir)
    if root.exists():
        raise FileExistsError("Do not overwrite real source-native evidence")
    ds = xr.open_zarr(fsspec.get_mapper(src, anon=True, token="anon"),
                      consolidated=True, decode_times=False,
                      chunks=None, mask_and_scale=True)
    try:
        tas = ds["tas"]
        if tas.attrs.get("units") != "K" or set(tas.dims) != {"time", "lat", "lon"}:
            raise ValueError("Require daily Kelvin TAS(time,lat,lon)")
        lat_all = np.asarray(ds["lat"].values, dtype=np.float64)
        lon_all = np.asarray(ds["lon"].values, dtype=np.float64) % 360
        ilat = contiguous_span(lat_all, 25., 50.)
        ilon = contiguous_span(lon_all, 235., 260.)
        lat, lon = lat_all[ilat].copy(), lon_all[ilon].copy()
        shape = [len(lat), len(lon)]
        if gcm == "AWI":
            if (shape != previous["region_grid_shape"] or
                not np.array_equal(lat, np.asarray(previous["latitude_degrees"])) or
                not np.allclose([lon[0], lon[-1]],
                                previous["longitude_east_bounds"], rtol=0, atol=1e-8)):
                raise ValueError("AWI original native grid changed")
        elif shape != previous["native_grid_shape"]:
            raise ValueError("CAMS original native grid dimensions changed")
        t = ds["time"]
        calendar = str(t.attrs.get("calendar", t.encoding.get("calendar", "")))
        if calendar != CALENDARS[gcm]:
            raise ValueError("GCM native calendar differs from original contract")
        if gcm == "CAMS" and calendar != previous["native_calendar"]:
            raise ValueError("CAMS original v5.16 source calendar changed")
        units = str(t.attrs.get("units", ""))
        if "days since" not in units:
            raise ValueError("Native CF time units unavailable")
        dates = decode_native_dates(t.values, units, calendar)
        outputs = []
        root.mkdir(parents=True)
        for role, start, end in WINDOWS:
            index = select_native_window(dates, start, end, calendar)
            subset = np.asarray(tas.isel(time=index, lat=ilat, lon=ilon).values,
                                dtype=np.float32)
            if (subset.shape != (len(index), *shape)
                or not np.isfinite(subset).all()
                or not (150. < float(subset.min()) <= float(subset.max()) < 350.)):
                raise ValueError("Real Historical daily temperature invalid")
            path = root / f"{gcm}_{start}_{end}_historical_native_daily_TAS.npz"
            np.savez_compressed(path, native_dates=dates[index],
                                daily_TAS_K=subset, latitude_degrees=lat,
                                longitude_east_degrees=lon,
                                source_id=np.asarray(gcm))
            outputs.append({"role": role, "years": [start, end], "days": len(index),
                            "file": path.name, "sha256": sha256(path)})
        metadata = {
            "GCM": gcm, "experiment": "historical",
            "native_calendar": calendar, "source_member_id": MEMBERS[gcm],
            "grid_label": GRID, "source_catalog_sha256": catalog_sha,
            "source_store": src, "source_store_contains_only_historical_TAS": True,
            "native_grid_shape": shape, "native_latitudes": lat.tolist(),
            "native_longitudes_east": lon.tolist(),
            "original_sparse_historical_provenance_sha256": sha256(previous_path),
            "original_catalog_file_sha256": sha256(manifest_path),
            "no_SSP_data_opened": True, "no_model_fit_or_forecast": True,
        }
        meta_path = root / f"{gcm}_historical_native_source_provenance.json"
        meta_path.write_text(json.dumps(metadata, indent=2) + "\n")
        gate = verify(gcm, root / outputs[0]["file"],
                      root / outputs[1]["file"], meta_path,
                      root / f"{gcm}_v586_contiguous_Historical_preflight.json")
        if (gate["correction_parameters_fit"] is not False or
            gate["chronological_forward_transfer_claimed"] is not False):
            raise ValueError("Preflight scope changed")
        result = {
            "status": "v586_REAL_AWI_CAMS_HISTORICAL_FULL_DAILY_SOURCE_ONLY",
            "GCM": gcm, "source": src, "calendar": calendar,
            "native_grid_shape": shape, "windows": outputs,
            "preflight_sha256": sha256(root / f"{gcm}_v586_contiguous_Historical_preflight.json"),
            "forecast_or_calibration_performed": False,
            "backward_in_time_Historical_transfer_not_prospective": True,
        }
        (root / f"{gcm}_v586_actual_Historical_source_manifest.json").write_text(
            json.dumps(result, indent=2) + "\n")
        return result
    finally:
        ds.close()


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--gcm", choices=tuple(MODELS), required=True)
    for flag in ("manifest", "previous-historical-json", "output-dir"):
        p.add_argument("--" + flag, required=True)
    args = p.parse_args()
    print(json.dumps(export(args.gcm, args.manifest,
                            args.previous_historical_json, args.output_dir), indent=2))
