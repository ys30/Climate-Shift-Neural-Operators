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
    with np.load(path, allow_pickle=False) as npz:
        keys = []
        for name in npz.files:
            # Reading arrays from trusted original source archives is required
            # to learn their native shape and dtype; no pickle deserialization.
            try:
                item = npz[name]
                keys.append({"key": name, "shape": list(item.shape), "dtype": str(item.dtype)})
            except (ValueError, KeyError, OSError) as exc:
                keys.append({"key": name, "error": type(exc).__name__})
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
        d["historical"][gcm] = {
            "original_artifact_name": artifact_name,
            "original_run_id": run_id,
            "npz": [
                {"file": str(p.relative_to(root)), "sha256": file_sha256(p),
                 "bytes": p.stat().st_size, "arrays": inspect_npz(p)}
                for p in files
            ],
            "available": bool(files),
        }
    audit_path = Path(a.verified_audit)
    if audit_path.exists():
        audit = json.loads(audit_path.read_text())
        d["v565_source_audit_verified"] = bool(
            audit.get("independent_GCM_count") == 3
            and audit.get("correlated_GCM_year_SSP_cases") == 12
            and audit.get("source_frozen_model_seed_rows") == 84
            and audit.get("original_historical_only_checkpoint_count") == 54
            and audit.get("all_source_predicted_event_day_weights_reproduced") is True
        )
        d["v565_sha256"] = file_sha256(audit_path)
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
