"""E1 v5.68 — zero-offset source replay of original v5.65 84 weighted rows.

Only checks unchanged ORIGINAL frozen forecast tensors against the independent
v5.65 source reconstruction. It performs NO selection or calibration and does
not claim source success until artifacts are downloaded and this gate passes.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from scripts.cmip6_v568_threshold_kernel import event_confusion

GCMS=("AWI","BCC","CAMS")
# Source exporters preserve source-specific original identifiers. Never infer
# model identity from a filename; pin the exact frozen GCM source model names.
GCM_SOURCE_MODELS={
    "AWI":"AWI-CM-1-1-MR",
    "BCC":"BCC-CSM2-MR",
    "CAMS":"CAMS-CSM1-0",
}
EXPORT_GCM_LABELS={"AWI":"AWI","BCC":"BCC-CSM2-MR","CAMS":"CAMS"}
EXPORT_MANIFEST_FILES={
    "AWI":"v568_AWI_daily_export_manifest.json",
    "BCC":"v568_BCC_native_daily_export_manifest.json",
    "CAMS":"v568_CAMS_daily_export_manifest.json",
}
CONDITIONS={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}

def digest(path):
    h=hashlib.sha256()
    with Path(path).open("rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):
            h.update(chunk)
    return h.hexdigest()

def close(a,b,label,*,is_rate=False):
    """Separate probability and weighted-area tolerances.

    The old 0.005 absolute tolerance was acceptable only for aggregate
    weighted area, NOT for Recall/Precision/FPR: 0.005 on a probability
    silently admits a 0.5 percentage-point mismatch.
    """
    x,y=float(a),float(b)
    if not math.isfinite(x) or not math.isfinite(y):
        raise ValueError(f"Non-finite original v5.65 source metric {label}")
    tolerance = 2e-6 if is_rate else 5e-3
    if not math.isclose(x,y,rel_tol=0,abs_tol=tolerance):
        raise ValueError(f"Original v5.65 source confusion mismatch {label}: {a} vs {b}")

def gate_original_source(audit):
    if (audit.get("status")!="v565_three_GCM_frozen_event_day_weighted_confusion_FPR"
        or audit.get("independent_GCM_count")!=3
        or audit.get("source_frozen_model_seed_rows")!=84
        or audit.get("correlated_GCM_year_SSP_cases")!=12
        or audit.get("original_historical_only_checkpoint_count")!=54
        or audit.get("all_source_predicted_event_day_weights_reproduced") is not True):
        raise ValueError("Not the original successful frozen v5.65 3-GCM audit")
    rows=audit.get("original_source_rows",[])
    if len(rows)!=84:
        raise ValueError("Original 84 per-seed source rows missing")
    keys=[(r["gcm"],r["year"],r["scenario"],r["model"],
           r["historical_multiplier"],r["seed"]) for r in rows]
    if len(set(keys))!=84:
        raise ValueError("Duplicated original per-seed rows")
    expected={(g,y,s,"persistence",None,None)
              for g in GCMS for y,ssp in CONDITIONS for s in (ssp,)}
    expected.update((g,y,ssp,"fno",w,seed)
                    for g in GCMS for y,ssp in CONDITIONS
                    for w in (1,4) for seed in (11,22,33))
    if set(keys)!=expected:
        raise ValueError("Original 84-row GCM/year/SSP/arm/seed identity mismatch")
    return dict(zip(keys,rows))

def replay_one(gcm,root,original):
    manifest_path=root/EXPORT_MANIFEST_FILES[gcm]
    meta=json.loads(manifest_path.read_text())
    if (meta.get("GCM")!=EXPORT_GCM_LABELS[gcm] or meta.get("original_historical_only_checkpoints")!=18
        or len(meta.get("checkpoint_sha",{}))!=18
        or meta.get("calibration_performed") is not False
        or meta.get("ssp_fitted") is not False
        or len(meta.get("cases",[]))!=4
        or {(r["year"],r["scenario"]) for r in meta["cases"]}!=CONDITIONS):
        raise ValueError("Native replay manifest missing original frozen source gates")
    results=[]
    max_differences={"weighted_area":0.0,"rates":0.0}
    for info in meta["cases"]:
        y,s=info["year"],info["scenario"]
        archive=root/info["archive"]
        if digest(archive)!=info["sha256"]:
            raise ValueError("Original native daily archive SHA changed")
        with np.load(archive,allow_pickle=False) as z:
            required={"reference_TAS_K","persistence_TAS_K","historical_monthly_p95_K",
                      "native_latitude_degrees","target_month"}
            if not required.issubset(z.files):
                raise ValueError("Missing original native forecast reference arrays")
            ref=z["reference_TAS_K"]
            lat=z["native_latitude_degrees"]
            months=z["target_month"]
            p95=z["historical_monthly_p95_K"]
            if (ref.ndim!=3 or ref.shape[0]!=91 or p95.shape!=(12,*ref.shape[1:])
                or months.shape!=(91,) or not np.array_equal(
                    months, np.array([6]*29+[7]*31+[8]*31, dtype=months.dtype))
                or lat.shape!=(ref.shape[1],)):
                raise ValueError("Native summer geometry/threshold/date mismatch")
            threshold=p95[months.astype(int)-1]
            plans=[("persistence",None,None,"persistence_TAS_K")]
            plans.extend(("fno",w,seed,f"fno_weight_{w-1}_seed_{seed}_TAS_K")
                         for w in (1,4) for seed in (11,22,33))
            for model,weight,seed,key in plans:
                if key not in z.files:
                    raise ValueError(f"Missing original seed forecast {gcm}/{y}/{s}/{key}")
                measured=event_confusion(ref,z[key],threshold,lat,offset_kelvin=0.0)
                old=original[(gcm,y,s,model,weight,seed)]
                for source_field,calc in (
                    ("TP_area",measured.tp),("FP_area",measured.fp),
                    ("FN_area",measured.fn),("TN_area",measured.tn),
                    ("true_positive_rate",measured.recall),
                    ("precision",measured.precision),("false_positive_rate",measured.fpr)):
                    rate=source_field in ("true_positive_rate","precision","false_positive_rate")
                    close(calc,old[source_field],f"{gcm}/{y}/{s}/{key}/{source_field}",
                          is_rate=rate)
                    group="rates" if rate else "weighted_area"
                    max_differences[group]=max(max_differences[group],
                                               abs(float(calc)-float(old[source_field])))
                results.append({"gcm":gcm,"year":y,"scenario":s,
                                "model":model,"historical_multiplier":weight,
                                "seed":seed,"zero_offset_source_verified":True})
    if len(results)!=28:
        raise ValueError("Expected 28 original forecast arms per independent GCM")
    return results,max_differences

def run(audit_path,paths,output,source_run_ids=None):
    audit=json.loads(Path(audit_path).read_text())
    if source_run_ids is not None:
        if (set(source_run_ids)!=set(GCMS) or any(
            type(source_run_ids[g]) is not int or source_run_ids[g] <= 0
            for g in GCMS
        )):
            raise ValueError("Source run ID attestation requires three positive integer IDs")
    original=gate_original_source(audit)
    result=[]
    by_gcm={}
    source_fingerprints={}
    for g in GCMS:
        root=Path(paths[g])
        rows,differences=replay_one(g,root,original)
        manifest=root/EXPORT_MANIFEST_FILES[g]
        meta=json.loads(manifest.read_text())
        source_fingerprints[g]={
            "manifest_sha256":digest(manifest),
            "checkpoint_sha":meta["checkpoint_sha"],
            "archives":{
                f"{case['year']}_{case['scenario']}":case["sha256"]
                for case in meta["cases"]
            },
        }
        if len(source_fingerprints[g]["archives"])!=4:
            raise ValueError("Missing distinct four original source fingerprints")
        result.extend(rows)
        by_gcm[g]={"verified_original_arms":len(rows),
                   "maximum_absolute_weighted_area_difference":differences["weighted_area"],
                   "maximum_absolute_rate_difference":differences["rates"]}
    if len(result)!=84:
        raise ValueError("Missing original 84 frozen source replay arms")
    out={"status":"v568_3GCM_84_original_zero_offset_weighted_confusion_SOURCE_REPLAY_PASS",
         "original_v565_sha256":digest(audit_path),
         "independent_GCM_count":3,"correlated_GCM_year_SSP_conditions":12,
         "source_verified_rows":84,"offset_kelvin":0.0,
         "no_new_model_training":True,"calibration_performed":False,
         "historical_calibration_verified":False,
         "original_source_replay_differences_by_GCM":by_gcm,
         "verified_source_fingerprints":source_fingerprints,
         "source_export_run_ids":source_run_ids,
         "rows":result}
    dest=Path(output)
    if dest.exists():
        raise FileExistsError("Refuse to overwrite original source verification")
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(out,indent=2)+"\n")
    return out

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--audit-v565",required=True)
    for g in GCMS:p.add_argument("--"+g.lower()+"-dir",required=True)
    p.add_argument("--output",required=True)
    for g in GCMS:
        p.add_argument("--"+g.lower()+"-source-run-id",type=int)
    a=p.parse_args()
    ids={g:getattr(a,g.lower()+"_source_run_id") for g in GCMS}
    if any(v is not None for v in ids.values()):
        if not all(v is not None for v in ids.values()):
            p.error("All three --*-source-run-id values must be supplied together")
    else:
        ids=None
    out=run(a.audit_v565,
            {g:getattr(a,g.lower()+"_dir") for g in GCMS},a.output,
            source_run_ids=ids)
    print(json.dumps({"status":out["status"],"rows":len(out["rows"]),
                      "calibration_performed":False},indent=2))

if __name__=="__main__":
    main()
