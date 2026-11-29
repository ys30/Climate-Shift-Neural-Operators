"""E1 v5.68 source inventory (metadata only, no fitting or SSP inference).

Download exact original historical NPZs and verified v5.65 aggregate audit
using the pinned workflow. Output BLOCKED unless native future daily arrays
and disjoint historical calibration arrays are independently supplied.
"""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
from datetime import datetime, timezone
import numpy as np

EXPECTED = {
    "AWI": ("e1-cmip6-v45-awi-historical-only-training-data", 45857281051),
    "BCC": ("e1-v51-bcc-historical-noleap-training-cohort", 45868844059),
    "CAMS": ("e1-v516-cams-native-historical-only-training-data", 45900398047),
}
SOURCE_RUN = 46237399588

def file_sha256(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1048576), b""):
            digest.update(block)
    return digest.hexdigest()

def inspect_npz(path):
    """Inspect original arrays with pickle disabled; flag any unreadable member."""
    keys = []
    try:
        with np.load(path, allow_pickle=False) as npz:
            if not npz.files:
                return [{"error": "empty_npz_archive"}]
            if len(npz.files) != len(set(npz.files)):
                return [{"error": "duplicate_npz_members"}]
            for name in npz.files:
                try:
                    item = npz[name]
                    # Original BCC/CAMS Historical archives contain
                    # source_native_time / target_native_time Unicode arrays.
                    # These are safe with allow_pickle=False; object/pickle is not.
                    if item.dtype.kind not in ("b","i","u","f","c","U","S","M","m"):
                        keys.append({"key": name, "shape": list(item.shape),
                                     "dtype": str(item.dtype), "error": "unsupported_array_dtype"})
                    else:
                        keys.append({"key": name, "shape": list(item.shape),
                                     "dtype": str(item.dtype)})
                except (ValueError, KeyError, OSError, TypeError) as exc:
                    keys.append({"key": name, "error": type(exc).__name__})
    except (ValueError, KeyError, OSError, TypeError) as exc:
        return [{"error": "unreadable_npz_archive", "exception": type(exc).__name__}]
    return keys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--historical-root", required=True)
    ap.add_argument("--verified-audit", required=True)
    ap.add_argument("--future-continuous-root")
    ap.add_argument("--historical-calibration-root")
    ap.add_argument("--output", required=True)
    a = ap.parse_args()
    root = Path(a.historical_root)
    d = {
        "schema": "E1_v568_original_source_metadata_inventory_v1",
        "source_v565_run": SOURCE_RUN,
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "independent_GCMs": 3,
        "historical": {},
        "future_native_daily_arrays_verified": False,
        "disjoint_historical_calibration_verified": False,
        "v565_source_audit_verified": False,
        "calibration_experiment_executed": False,
    }
    for gcm, (artifact_name, run_id) in EXPECTED.items():
        folder = root / gcm
        files = sorted(folder.rglob("*.npz")) if folder.exists() else []
        inventory = [
            {"file": str(p.relative_to(root)), "sha256": file_sha256(p),
             "bytes": p.stat().st_size, "arrays": inspect_npz(p)}
            for p in files
        ]
        readable = bool(inventory) and all(
            row["bytes"] > 0 and bool(row["arrays"])
            and all("error" not in arr for arr in row["arrays"])
            for row in inventory
        )
        d["historical"][gcm] = {
            "original_artifact_name": artifact_name,
            "original_run_id": run_id,
            "npz": inventory,
            "available": bool(files),
            "npz_structure_readable": readable,
            "source_data_semantically_verified": False,
            "usable_as_disjoint_calibration": False,
        }
    audit_path = Path(a.verified_audit)
    if audit_path.exists():
        d["v565_sha256"] = file_sha256(audit_path)
        try:
            audit = json.loads(audit_path.read_text())
            if not isinstance(audit, dict):
                raise ValueError("original source audit must be JSON object")
            d["v565_source_audit_verified"] = bool(
                audit.get("independent_GCM_count") == 3
                and audit.get("correlated_GCM_year_SSP_cases") == 12
                and audit.get("source_frozen_model_seed_rows") == 84
                and audit.get("original_historical_only_checkpoint_count") == 54
                and audit.get("all_source_predicted_event_day_weights_reproduced") is True
            )
        except (OSError, ValueError, UnicodeError) as exc:
            d["v565_audit_error"] = type(exc).__name__
    for key, dest in (
        ("future_native_daily_arrays", a.future_continuous_root),
        ("disjoint_historical_calibration", a.historical_calibration_root),
    ):
        if dest is None:
            continue
        d[key + "_candidate_files"] = [
            str(p) for p in Path(dest).rglob("*.npz")
        ] if Path(dest).exists() else []
        # Candidate presence is NOT verified provenance and cannot flip gates.
    problems = []
    if not all(d["historical"][g]["available"] for g in EXPECTED):
        problems.append("missing_original_historical_npz")
    if not all(d["historical"][g]["npz_structure_readable"] for g in EXPECTED):
        problems.append("historical_npz_unreadable_or_invalid")
    if not d["v565_source_audit_verified"]:
        problems.append("v565_audit_missing_or_source_mismatch")
    if not d["future_native_daily_arrays_verified"]:
        problems.append("future_continuous_TAS_not_provenance_verified")
    if not d["disjoint_historical_calibration_verified"]:
        problems.append("disjoint_historical_calibration_not_provenance_verified")
    d["status"] = "BLOCKED_SOURCE_REPLAY" if problems else "READY_FOR_REPLAY"
    d["blockers"] = problems
    output = Path(a.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(d, indent=2, sort_keys=True) + "\n")
    print(json.dumps({
        "status": d["status"], "blockers": problems,
        "historical": {g: d["historical"][g]["available"] for g in EXPECTED},
        "v565_source_audit_verified": d["v565_source_audit_verified"],
    }, indent=2))

if __name__ == "__main__":
    main()
