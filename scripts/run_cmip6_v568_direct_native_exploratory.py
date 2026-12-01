"""Reproduce predeclared direct-native 372-row offset sensitivity, separately.

This workflow is NOT the strict original 84-row equivalence audit, and
cannot be used to authorize the source-verified v5.68 372-row pipeline.
No future scenario is used to select an offset; fixed grid only.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from collections import defaultdict
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v568_zero_offset_against_v565 import (
    GCMS,CONDITIONS,EXPORT_MANIFEST_FILES,digest,gate_original_source
)
from scripts.sweep_cmip6_v568_verified_fixed_offsets import (
    OFFSETS_K,ARMS,validate_fixed_offset_monotonicity,safe_precision
)
from scripts.cmip6_v568_threshold_kernel import event_confusion
from scripts.diagnose_cmip6_v568_84row_source_differences import diagnose

STATUS="v568_DIRECT_NATIVE_EXPLORATORY_NOT_ORIGINAL_84ROW_EQUIVALENT"

def run(audit_file,source_dirs,output_dir,run_ids):
    audit_file=Path(audit_file)
    dest=Path(output_dir)
    if dest.exists():
        raise FileExistsError("Refuse to overwrite direct-native exploratory analysis")
    if set(run_ids)!=set(GCMS) or any(
        not isinstance(run_ids[g],int) or run_ids[g]<=0 for g in GCMS):
        raise ValueError("All three pinned exporter GitHub run IDs are required")
    original=gate_original_source(json.loads(audit_file.read_text()))
    if len(original)!=84:
        raise ValueError("Original v5.65 exactly 84 frozen source keys required")
    rows=[]
    fingerprints={}
    for gcm in GCMS:
        folder=Path(source_dirs[gcm])
        manifest_file=folder/EXPORT_MANIFEST_FILES[gcm]
        manifest=json.loads(manifest_file.read_text())
        cases=manifest.get("cases",[])
        if (len(cases)!=4 or {(c["year"],c["scenario"]) for c in cases}
            !=set(CONDITIONS) or manifest["calibration_performed"] is not False
            or manifest["ssp_fitted"] is not False
            or manifest["original_historical_only_checkpoints"]!=18
            or len(manifest["checkpoint_sha"])!=18):
            raise ValueError("Malformed original frozen exporter manifest: "+gcm)
        fingerprints[gcm]={
            "run_id":run_ids[gcm],
            "manifest_sha256":digest(manifest_file),
            "checkpoint_sha":manifest["checkpoint_sha"],
            "archive_sha256":{},
        }
        for case in cases:
            key=str(case["year"])+"_"+case["scenario"]
            path=folder/case["archive"]
            if digest(path)!=case["sha256"]:
                raise ValueError("Source SHA mismatch: "+gcm+"/"+key)
            fingerprints[gcm]["archive_sha256"][key]=case["sha256"]
            with np.load(path,allow_pickle=False) as archive:
                months=np.asarray(archive["target_month"],dtype=int)
                if not np.array_equal(months,np.array([6]*29+[7]*31+[8]*31)):
                    raise ValueError("Native original summer target months changed")
                reference=archive["reference_TAS_K"]
                threshold=archive["historical_monthly_p95_K"][months-1]
                latitude=archive["native_latitude_degrees"]
                for model,multiplier,seed,field in ARMS:
                    if field not in archive:
                        raise ValueError("Frozen original seed missing: "+field)
                    forecast=archive[field]
                    offsets=(0.0,) if model=="persistence" else OFFSETS_K
                    for offset in offsets:
                        q=event_confusion(reference,forecast,threshold,
                                          latitude,offset_kelvin=offset,min_days=3)
                        if not np.isfinite(q.recall) or not np.isfinite(q.fpr):
                            raise ValueError("Undefined source reference event denominators")
                        rows.append({
                            "gcm":gcm,"year":case["year"],
                            "scenario":case["scenario"],"model":model,
                            "historical_multiplier":multiplier,"seed":seed,
                            "offset_K":offset,"TP_area":q.tp,"FP_area":q.fp,
                            "FN_area":q.fn,"TN_area":q.tn,
                            "recall":q.recall,"fpr":q.fpr,
                            "precision":safe_precision(q),
                            "reference_positive_area":q.tp+q.fn,
                            "reference_negative_area":q.fp+q.tn,
                            "predicted_positive_area":q.tp+q.fp,
                            "source_run_id":run_ids[gcm],
                        })
    if len(rows)!=372 or not validate_fixed_offset_monotonicity(rows):
        raise ValueError("Incomplete or invalid native 372-row fixed offset grid")
    # Forensics is deliberately independent of the original 84/84 PASS gate.
    # The full mismatch report prevents accidental rewriting of this output
    # as source-equivalent results.
    diagnostics=diagnose(audit_file,source_dirs,dest/"original_equivalence_diagnostics")
    if (diagnostics["original_frozen_source_rows_examined"]!=84
        or diagnostics["strict_original_84row_gate_verified"] is not False):
        raise ValueError("Direct-native exploratory disclaimer not enforced")
    failed=diagnostics["strict_failed_rows"]
    if failed!=3 or diagnostics["summary_by_GCM"]["AWI"]["outside_strict_tolerance"]!=3 or any(
        diagnostics["summary_by_GCM"][g]["outside_strict_tolerance"]!=0 for g in ("BCC","CAMS")):
        raise ValueError("Pinned source anomaly inventory changed; manual review required")
    summary=[]
    for gcm in GCMS:
        for weight in (1,4):
            for offset in OFFSETS_K:
                cohort=[x for x in rows if x["gcm"]==gcm
                        and x["historical_multiplier"]==weight
                        and x["offset_K"]==offset]
                if len(cohort)!=12:
                    raise ValueError("Incomplete correlated source/seed cohort")
                summary.append({
                    "gcm":gcm,"weight":weight,"offset_kelvin":offset,
                    "repeated_rows":len(cohort),
                    "mean_recall":float(np.mean([x["recall"] for x in cohort])),
                    "mean_FPR":float(np.mean([x["fpr"] for x in cohort])),
                    "mean_precision":float(np.mean([x["precision"] for x in cohort
                                                   if x["precision"] is not None]))
                })
    with (dest/"v568_372_direct_native_exploratory_NOT_84ROW_EQUIVALENT.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (dest/"v568_three_GCM_direct_native_descriptive_means.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    report={
        "status":STATUS,
        "source_original_equivalence_84row_verified":False,
        "strict_original_rows_matched":84-failed,
        "strict_original_rows_failed":failed,
        "all_original_GCM_exporters_successfully_archived":True,
        "independent_GCM_count":3,
        "correlated_GCM_year_SSP_conditions":12,
        "frozen_checkpoint_count":54,
        "n_rows":372,
        "fixed_offsets_kelvin":list(OFFSETS_K),
        "future_SSP_offset_selection_performed":False,
        "historical_calibration_performed":False,
        "retraining_performed":False,
        "original_v565_sha256":digest(audit_file),
        "source_fingerprints":fingerprints,
        "uncertainty":"Descriptive means only; n=3 independent GCM members, not 12 or 372",
        "interpretation":"Direct-native sensitivity only; separate from strict v5.65-v5.68 equivalence",
        "source_diagnostics":"original_equivalence_diagnostics/v568_84row_source_mismatch_diagnostics.json",
    }
    (dest/"v568_direct_native_exploratory_manifest.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--audit-v565",required=True)
    for gcm in GCMS:
        p.add_argument("--"+gcm.lower()+"-dir",required=True)
        p.add_argument("--"+gcm.lower()+"-run-id",required=True,type=int)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    report=run(a.audit_v565,
        {g:getattr(a,g.lower()+"_dir") for g in GCMS},
        a.output_dir,
        {g:getattr(a,g.lower()+"_run_id") for g in GCMS})
    print(json.dumps({"status":report["status"],"n_rows":report["n_rows"],
        "strict_original_rows_matched":report["strict_original_rows_matched"],
        "strict_original_rows_failed":report["strict_original_rows_failed"]},indent=2))

if __name__=="__main__":
    main()
