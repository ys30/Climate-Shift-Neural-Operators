"""E1 v5.68 fixed-grid exploratory FPR/Recall sweep of VERIFIED source arrays.

This is a descriptive diagnostic, NOT Historical-only calibration. Future SSP
targets are used strictly for reporting each predeclared offset's metrics,
never to optimize/select/tune any operating point. Do not infer independent
sample size 12 from three original GCMs.
"""
from __future__ import annotations
import argparse
import csv
import json
import hashlib
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v568_zero_offset_against_v565 import (
    GCMS, CONDITIONS, EXPORT_MANIFEST_FILES, digest, gate_original_source,
    replay_one,
)
from scripts.cmip6_v568_threshold_kernel import event_confusion

OFFSETS_K=(-1.0,-0.5,0.0,0.5,1.0)
ARMS=(("persistence",None,None,"persistence_TAS_K"),)+tuple(
    ("fno",weight,seed,f"fno_weight_{weight-1}_seed_{seed}_TAS_K")
    for weight in (1,4) for seed in (11,22,33)
)
STATUS="v568_FIXED_GRID_EXPLORATORY_SOURCE_VERIFIED_NO_SSP_SELECTION"

def safe_precision(op):
    """Undefined when no predicted event days; never manufacture precision=0."""
    if np.isfinite(op.precision):
        return float(op.precision)
    if op.tp == 0.0 and op.fp == 0.0:
        return None
    raise ValueError("Non-finite precision with predicted events")

def validate_fixed_offset_monotonicity(rows):
    """Increasing additive TAS offsets cannot shrink qualifying event-day masks.

    For each original GCM/condition/FNO seed, larger offsets must never
    decrease area-weighted predicted positives, true positives, false
    positives, Recall or FPR. This invariant is necessary, not evidence of
    actual forecast performance or independently calibrated thresholds.
    """
    cohorts={}
    for row in rows:
        if row["model"] != "fno":
            continue
        key=(row["gcm"],row["year"],row["scenario"],
             row["historical_multiplier"],row["seed"])
        cohorts.setdefault(key,[]).append(row)
    if len(cohorts)!=12*6:
        raise ValueError("Incomplete original 72 FNO source/seed cohorts")
    expected=list(OFFSETS_K)
    for key,group in cohorts.items():
        order=sorted(group,key=lambda row:row["offset_K"])
        if [row["offset_K"] for row in order]!=expected:
            raise ValueError(f"Missing or repeated predeclared offset for {key}")
        for metric in ("TP_area","FP_area","recall","fpr"):
            values=[float(row[metric]) for row in order]
            if not all(np.isfinite(v) for v in values):
                raise ValueError(f"Non-finite monotonicity metric {key}/{metric}")
            if any(new+1e-9<old for old,new in zip(values,values[1:])):
                raise ValueError(
                    f"Invalid growing-threshold detection monotonicity {key}/{metric}"
                )
    for key,group in cohorts.items():
        order=sorted(group,key=lambda row:row["offset_K"])
        for label,yes,no in (("true_event_area","TP_area","FN_area"),
                             ("non_event_area","FP_area","TN_area")):
            totals=[float(row[yes])+float(row[no]) for row in order]
            if not all(np.isfinite(v) and np.isclose(v,totals[0],rtol=0,atol=1e-7)
                       for v in totals):
                raise ValueError(f"Fixed-reference denominator conservation failure {key}/{label}")
        for metric in ("FN_area","TN_area"):
            vals=[float(row[metric]) for row in order]
            if any(new>old+1e-9 for old,new in zip(vals,vals[1:])):
                raise ValueError(f"Negative-area monotonicity failure {key}/{metric}")
    return True

def sweep(audit_path,source_dirs,output_dir,verified_report=None):
    """Fail closed unless the exact original source 84-row attestation is supplied."""
    if verified_report is None:
        raise ValueError("BLOCKED: original verified 84-row attestation required")
    audit_path=Path(audit_path)
    attested=json.loads(Path(verified_report).read_text())
    if (attested.get("status")!="v568_3GCM_84_original_zero_offset_weighted_confusion_SOURCE_REPLAY_PASS"
        or attested.get("source_verified_rows")!=84
        or len(attested.get("rows",[]))!=84
        or attested.get("original_v565_sha256")!=digest(audit_path)
        or set(attested.get("verified_source_fingerprints",{}))!=set(GCMS)):
        raise ValueError("BLOCKED: incomplete or incompatible original 84-row attestation")
    for gcm in GCMS:
        folder=Path(source_dirs[gcm])
        manifest_file=folder/EXPORT_MANIFEST_FILES[gcm]
        actual=json.loads(manifest_file.read_text())
        actual_fingerprint={
            "manifest_sha256":digest(manifest_file),
            "checkpoint_sha":actual["checkpoint_sha"],
            "archives":{
                f"{case['year']}_{case['scenario']}":case["sha256"]
                for case in actual["cases"]
            },
        }
        if actual_fingerprint!=attested["verified_source_fingerprints"][gcm]:
            raise ValueError(f"BLOCKED: {gcm} source files differ from 84-row attestation")
    original=gate_original_source(json.loads(audit_path.read_text()))
    verified=[]
    for gcm in GCMS:
        # replay_one returns (verified_rows, max_metric_differences).
        # Extending with the tuple itself adds two objects per GCM, not 28 rows.
        source_rows, _differences = replay_one(
            gcm, Path(source_dirs[gcm]), original
        )
        verified.extend(source_rows)
    if len(verified)!=84:
        raise ValueError("BLOCKED: original source 84/84 zero-offset gate not satisfied")
    # Do not trust a success label and row count alone. The artifact must
    # contain the exact 84 frozen-source identities reverified from these
    # archives; a duplicated or substituted seed invalidates attestation.
    fields=("gcm","year","scenario","model","historical_multiplier",
            "seed","zero_offset_source_verified")
    def identity(row):
        return tuple(row[field] for field in fields)
    try:
        certified=[identity(row) for row in attested["rows"]]
        reproduced=[identity(row) for row in verified]
    except (KeyError,TypeError) as error:
        raise ValueError("BLOCKED: malformed 84-row source identity attestation") from error
    if (len(set(certified))!=84 or set(certified)!=set(reproduced)
        or any(row[-1] is not True for row in certified)):
        raise ValueError("BLOCKED: 84-row source identity attestation differs from actual replay")

    destination=Path(output_dir)
    if destination.exists():
        raise FileExistsError("Refuse to overwrite fixed-grid exploratory output")
    records=[]
    undefined_precision_rows=0
    source_shas={}
    for gcm in GCMS:
        folder=Path(source_dirs[gcm])
        manifest_file=folder/EXPORT_MANIFEST_FILES[gcm]
        meta=json.loads(manifest_file.read_text())
        source_shas[gcm]={"manifest_sha256":digest(manifest_file),
                          "checkpoints":meta["checkpoint_sha"],
                          "archives":{}}
        for condition in meta["cases"]:
            year,ssp=condition["year"],condition["scenario"]
            if (year,ssp) not in CONDITIONS:
                raise ValueError("Unexpected original SSP condition")
            fname=folder/condition["archive"]
            if digest(fname)!=condition["sha256"]:
                raise ValueError("Changed source archive after replay")
            source_shas[gcm]["archives"][f"{year}_{ssp}"]=condition["sha256"]
            with np.load(fname,allow_pickle=False) as z:
                reference=z["reference_TAS_K"]
                p95=z["historical_monthly_p95_K"]
                months=z["target_month"].astype(int)
                lat=z["native_latitude_degrees"]
                th=p95[months-1]
                for model,weight,seed,key in ARMS:
                    if key not in z.files:
                        raise ValueError(f"Missing original source forecast {key}")
                    pred=z[key]
                    for offset in OFFSETS_K:
                        # Persistence is included as a reference ONLY at zero
                        # offset; shifting Persistence would change the
                        # baseline definition and inflate output comparisons.
                        if model=="persistence" and offset!=0.0:
                            continue
                        op=event_confusion(reference,pred,th,lat,
                                           offset_kelvin=offset,min_days=3)
                        if not np.isfinite(op.recall) or not np.isfinite(op.fpr):
                            raise ValueError("Undefined true-event rate; do not discard conditions")
                        # Precision has no denominator when the forecast
                        # identifies zero qualifying events. This is a valid
                        # fixed-grid result, not zero precision or a dropped
                        # condition. Never serialize IEEE NaN to the CSV.
                        precision=safe_precision(op)
                        if precision is None:
                            undefined_precision_rows+=1
                        record={
                            "gcm":gcm,"year":year,"scenario":ssp,
                            "model":model,"historical_multiplier":weight,
                            "seed":seed,"offset_K":offset,
                            "TP_area":op.tp,"FP_area":op.fp,
                            "FN_area":op.fn,"TN_area":op.tn,
                            "recall":op.recall,"fpr":op.fpr,
                            "precision":precision,
                        }
                        records.append(record)
    # 12 correlated cases: 6 FNO seeds * 5 fixed offsets + 1 persistence.
    if len(records)!=12*(6*len(OFFSETS_K)+1):
        raise ValueError("All original 3-GCM/seed/offset diagnostic rows required")
    validate_fixed_offset_monotonicity(records)

    report={
        "status":STATUS,
        "independent_GCM_count":3,
        "correlated_year_SSP_conditions":12,
        "frozen_checkpoint_count":54,
        "original_zero_offset_rows_verified":84,
        "original_v565_sha256":digest(audit_path),
        "source_attestation_enforced":True,
        "verified_84row_attestation_sha256":digest(verified_report),
        "fixed_predeclared_offsets_K":list(OFFSETS_K),
        "offset_grid_sha256":hashlib.sha256(
            json.dumps(list(OFFSETS_K),separators=(",",":")).encode()).hexdigest(),
        "future_SSP_offset_selection_performed":False,
        "historical_only_calibration_performed":False,
        "model_retraining_performed":False,
        "analysis_classification":"EXPLORATORY_FIXED_GRID_NOT_CALIBRATION",
        "source_sha256":source_shas,
        "n_rows":len(records),
        "undefined_precision_rows":undefined_precision_rows,
        "undefined_precision_policy":"null_when_no_predicted_qualified_event_days",
        "monotone_recall_fpr_across_fixed_offsets_verified":True,
        "fixed_reference_confusion_denominators_verified":True,
        "forecast_offset_semantics":"additive_kelvin_to_forecast_before_fixed_historical_p95",
        "limitations":[
            "Offsets compared descriptively; no best threshold selected on future SSP labels",
            "No independent Historical calibration/test set identified",
            "Only 3 independent GCMs; 12 year/SSP cases, seeds and pixels are correlated",
            "Daily-mean TAS 3-day qualified events, not tasmax or measured future weather",
            "Only the original 91-day summer target window per condition",
        ],
    }
    destination.mkdir(parents=True)
    try:
        (destination/"v568_fixed_grid_exploratory_manifest.json").write_text(
            json.dumps(report,indent=2,allow_nan=False)+"\n")
        with (destination/"v568_372_fixed_grid_seed_rows.csv").open("w",newline="") as file:
            writer=csv.DictWriter(file,fieldnames=list(records[0]))
            writer.writeheader()
            writer.writerows(records)
    except Exception:
        for child in destination.iterdir():child.unlink()
        destination.rmdir()
        raise
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--audit-v565",required=True)
    p.add_argument("--verified-84row-attestation",required=True,
                   help="Exact source-verified 84-row artifact from upstream gate")
    for gcm in GCMS:
        p.add_argument(f"--{gcm.lower()}-dir",required=True)
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    report=sweep(args.audit_v565,
                 {g:getattr(args,g.lower()+"_dir") for g in GCMS},
                 args.output_dir,
                 verified_report=args.verified_84row_attestation)
    print(json.dumps({"status":report["status"],
                      "rows":report["n_rows"],
                      "future_SSP_offset_selection_performed":False,
                      "historical_only_calibration_performed":False},indent=2))

if __name__=="__main__":
    main()
