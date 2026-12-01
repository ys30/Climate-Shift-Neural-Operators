"""E1 v5.68 Actions health report from GitHub CLI JSON snapshots.

Read-only, no model training or source-result claims. Intended for CI workflow
to give actionable original job IDs and failure stages for the next revision.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path

WORKFLOWS = {
    "source_inventory": "e1-cmip6-v568-source-inventory.yml",
    "threshold_kernel": "e1-cmip6-v568-threshold-kernel-tests.yml",
    "AWI_daily_export": "e1-cmip6-v568-awi-native-export.yml",
    "BCC_daily_export": "e1-cmip6-v568-bcc-native-export.yml",
    "CAMS_daily_export": "e1-cmip6-v568-cams-native-export.yml",
    "84row_zero_offset": "e1-cmip6-v568-three-gcm-zero-offset-replay.yml",
    "372row_fixed_offsets": "e1-cmip6-v568-exploratory-fixed-grid.yml",
}

def summarize(snapshot):
    """Avoid asserting CI success from code commits or missing run data."""
    out = {"schema": "v568_actions_health_read_only_v1", "workflows": {},
           "all_source_exporters_success": False,
           "zero_offset_84row_verified": False}
    for label, filename in WORKFLOWS.items():
        entries = snapshot.get(label, [])
        query_error = None
        if isinstance(entries, dict) and entries.get("query_failed") is True:
            query_error = str(entries.get("query_error", "GitHub Actions query failed"))[:2000]
            entries = entries.get("runs", [])
        if not isinstance(entries, list):
            raise ValueError(f"Invalid workflow results: {label}")
        entries = sorted(entries, key=lambda r: r.get("createdAt", ""), reverse=True)
        latest = entries[0] if entries else None
        status = ("QUERY_FAILED" if query_error else "NO_RUN_FOUND") if latest is None else latest.get("status", "unknown")
        conclusion = None if latest is None else latest.get("conclusion")
        out["workflows"][label] = {
            "workflow_filename": filename,
            "run_id": None if latest is None else latest.get("databaseId"),
            "status": status,
            "conclusion": conclusion,
            "url": None if latest is None else latest.get("url"),
            "created_at": None if latest is None else latest.get("createdAt"),
            "source_sha": None if latest is None else latest.get("headSha"),
            "query_error": query_error,
            "action_required": (
                "Run the source exporter or inspect its failed job log"
                if label in ("AWI_daily_export","BCC_daily_export","CAMS_daily_export")
                and conclusion != "success" else None
            ),
        }
    out["all_source_exporters_success"] = all(
        out["workflows"][key]["conclusion"] == "success"
        and out["workflows"][key]["status"] == "completed"
        and out["workflows"][key]["query_error"] is None
        for key in ("AWI_daily_export","BCC_daily_export","CAMS_daily_export")
    )
    # Success of the workflow is only a PRECONDITION; actual 84-row certified
    # source replay remains gated on the verified uploaded audit artifact.
    out["zero_offset_84row_workflow_success"] = (
        out["workflows"]["84row_zero_offset"]["conclusion"] == "success"
        and out["workflows"]["84row_zero_offset"]["status"] == "completed"
        and out["workflows"]["84row_zero_offset"]["query_error"] is None
    )
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    out=summarize(json.loads(Path(a.input).read_text()))
    target=Path(a.output)
    target.parent.mkdir(parents=True,exist_ok=True)
    target.write_text(json.dumps(out,indent=2,sort_keys=True)+"\n")
    print(json.dumps({key:{
        "run_id":value["run_id"],"status":value["status"],
        "conclusion":value["conclusion"],"url":value["url"]}
        for key,value in out["workflows"].items()},indent=2))

if __name__=="__main__":
    main()
