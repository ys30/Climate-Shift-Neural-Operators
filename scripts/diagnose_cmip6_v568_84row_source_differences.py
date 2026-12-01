"""Forensic comparison of original v5.65 reconstructed area counts vs v5.68 direct masks.

This diagnostic deliberately NEVER releases an audit PASS, picks a future
threshold, or changes the strict source-replay tolerances. Run only with
original pinned v5.65 and archived frozen native 91-day predictions.
"""
from __future__ import annotations
import argparse
import csv
import json
from collections import defaultdict
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v568_zero_offset_against_v565 import (
    GCMS, EXPORT_MANIFEST_FILES, CONDITIONS, digest, gate_original_source,
)
from scripts.cmip6_v568_threshold_kernel import event_confusion

FIELDS = (
    ("TP_area", "tp"), ("FP_area", "fp"), ("FN_area", "fn"),
    ("TN_area", "tn"), ("true_positive_rate", "recall"),
    ("precision", "precision"), ("false_positive_rate", "fpr"),
)
ARMS = [("persistence",None,None,"persistence_TAS_K")]
ARMS += [("fno",weight,seed,f"fno_weight_{weight-1}_seed_{seed}_TAS_K")
         for weight in (1,4) for seed in (11,22,33)]

def diagnose(audit_path, folders, output_dir):
    source=gate_original_source(json.loads(Path(audit_path).read_text()))
    out=Path(output_dir)
    if out.exists():
        raise FileExistsError("Do not overwrite original mismatch diagnostics")
    details=[]
    groups=defaultdict(lambda:{"rows":0,"outside_strict_tolerance":0,
                                "max_abs_TP_area_difference":0.0,
                                "max_abs_Recall_difference":0.0})
    for gcm in GCMS:
        folder=Path(folders[gcm])
        manifest_file=folder/EXPORT_MANIFEST_FILES[gcm]
        manifest=json.loads(manifest_file.read_text())
        if len(manifest.get("cases",[]))!=4 or {
            (c["year"],c["scenario"]) for c in manifest["cases"]
        }!=CONDITIONS:
            raise ValueError(f"Invalid source conditions for {gcm}")
        for case in manifest["cases"]:
            archived=folder/case["archive"]
            if digest(archived)!=case["sha256"]:
                raise ValueError(f"Source archive SHA mismatch: {gcm}")
            year,ssp=case["year"],case["scenario"]
            with np.load(archived,allow_pickle=False) as z:
                reference=z["reference_TAS_K"]
                pred_months=z["target_month"].astype(int)
                expected=np.array([6]*29+[7]*31+[8]*31)
                if not np.array_equal(pred_months,expected):
                    raise ValueError(f"Bad native target months: {gcm}/{year}/{ssp}")
                threshold=z["historical_monthly_p95_K"][pred_months-1]
                lat=z["native_latitude_degrees"]
                for model,weight,seed,key in ARMS:
                    if key not in z.files:
                        raise ValueError(f"Missing frozen seed array: {gcm}/{key}")
                    actual=event_confusion(reference,z[key],threshold,lat)
                    previous=source[(gcm,year,ssp,model,weight,seed)]
                    summary={"gcm":gcm,"year":year,"scenario":ssp,
                             "model":model,"historical_multiplier":weight,
                             "seed":seed,"archive_sha256":case["sha256"]}
                    fail=False
                    for field,attr in FIELDS:
                        direct=float(getattr(actual,attr))
                        reference_value=float(previous[field])
                        if not (np.isfinite(direct) and np.isfinite(reference_value)):
                            raise ValueError(f"Non-finite metric: {gcm}/{field}")
                        delta=direct-reference_value
                        summary["delta_"+field]=delta
                        if abs(delta)>(2e-6 if field.endswith("rate") or field in
                                       ("true_positive_rate","precision") else 5e-3):
                            fail=True
                    summary["strict_original_gate_failed"]=fail
                    # Compare original reconstructed reference positives and
                    # direct reference event-day totals, not just one TP.
                    # Legacy real source records include explicit reference
                    # areas; minimal synthetic fixtures store only the four
                    # confusion cells. Both representations must agree.
                    original_positive=previous.get(
                        "observed_positive_area",
                        previous["TP_area"]+previous["FN_area"])
                    original_negative=previous.get(
                        "non_event_reference_area",
                        previous["FP_area"]+previous["TN_area"])
                    summary["delta_observed_positive_area"]=(
                        actual.tp+actual.fn-original_positive)
                    summary["delta_non_event_reference_area"]=(
                        actual.fp+actual.tn-original_negative)
                    groups[gcm]["rows"]+=1
                    groups[gcm]["outside_strict_tolerance"]+=int(fail)
                    groups[gcm]["max_abs_TP_area_difference"]=max(
                        groups[gcm]["max_abs_TP_area_difference"],
                        abs(summary["delta_TP_area"]))
                    groups[gcm]["max_abs_Recall_difference"]=max(
                        groups[gcm]["max_abs_Recall_difference"],
                        abs(summary["delta_true_positive_rate"]))
                    details.append(summary)
    if len(details)!=84:
        raise ValueError("Missing frozen-source mismatch inventory rows")
    out.mkdir(parents=True)
    with (out/"v568_full_84row_direct_vs_reconstructed_differences.csv").open(
        "w",newline=""
    ) as f:
        writer=csv.DictWriter(f,fieldnames=list(details[0]))
        writer.writeheader()
        writer.writerows(details)
    report={
        "status":"DIAGNOSTIC_ONLY_NOT_SOURCE_VERIFIED",
        "source_sha256_v565":digest(audit_path),
        "independent_GCM_count":3,
        "original_frozen_source_rows_examined":84,
        "strict_original_84row_gate_verified":False,
        "summary_by_GCM":dict(groups),
        "strict_failed_rows":sum(x["strict_original_gate_failed"] for x in details),
        "max_abs_delta_observed_positive_area":max(
            abs(x["delta_observed_positive_area"]) for x in details),
        "limitations":[
            "Direct native event masks compared against archived reconstructed counts",
            "No tolerance change or source-based calibration occurred",
            "Discrepancies must be explained, not silently accepted",
        ],
    }
    (out/"v568_84row_source_mismatch_diagnostics.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--audit-v565",required=True)
    for gcm in GCMS:
        parser.add_argument("--"+gcm.lower()+"-dir",required=True)
    parser.add_argument("--output-dir",required=True)
    a=parser.parse_args()
    report=diagnose(a.audit_v565,
                    {g:getattr(a,g.lower()+"_dir") for g in GCMS},
                    a.output_dir)
    print(json.dumps(report,indent=2))

if __name__=="__main__":
    main()
