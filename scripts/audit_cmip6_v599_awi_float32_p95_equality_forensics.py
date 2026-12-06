"""v5.99 forensic explanation of THREE old v5.65/v5.68 AWI source mismatches.

The archived float32 frozen forecasts contain equality ties at the immutable
original Historical P95. Forensic sensitivity: evaluate STRICT pred>P95 and
a counterfactual with ONLY exact pred==P95 values promoted by one float32 ULP.
This DOES NOT alter original event scoring, approve 84/84 original strict
source replay or establish the unarchived original high-precision forecast.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from scripts.cmip6_v568_threshold_kernel import event_confusion
from scripts.audit_cmip6_v568_zero_offset_against_v565 import (
    gate_original_source, EXPORT_MANIFEST_FILES, digest
)
from scripts.audit_cmip6_v598_legacy_84row_three_awi_discrepancies import (
    EXPECTED_FAILURES, DELTA_FIELDS
)

STATUS="v599_AWI_ORIGINAL_3_ROW_P95_FLOAT32_TIE_SENSITIVITY_NOT_STRICT_REPLAY_PASS"
FIELDS=("TP_area","FP_area","FN_area","TN_area","true_positive_rate","precision","false_positive_rate")
ARMS=[("persistence",None,None,"persistence_TAS_K")]
ARMS.extend(("fno",w,s,f"fno_weight_{w-1}_seed_{s}_TAS_K")
            for w in (1,4) for s in (11,22,33))
CASES={(y,s) for y in (2040,2050) for s in ("ssp245","ssp585")}

def original_and_tied_metrics(pred,truth,threshold,lat):
    if (not np.isfinite(pred).all() or not np.isfinite(truth).all()
        or not np.isfinite(threshold).all() or not np.isfinite(lat).all()):
        raise ValueError("Nonfinite frozen original source")
    strict=event_confusion(truth,pred,threshold,lat)
    ties=(pred==threshold)
    # Diagnostic ONLY: one float32 ULP at EXACT equality. Strict source still unchanged.
    counter=pred.copy()
    if not np.issubdtype(pred.dtype,np.floating):
        raise ValueError("Original frozen forecast must be floating Kelvin")
    counter[ties]=np.nextafter(counter[ties],np.array(np.inf,dtype=pred.dtype))
    altered=int(np.count_nonzero(counter!=pred))
    if altered!=int(ties.sum()):
        raise ValueError("Exactly tied float32 values must be the only changed values")
    alternate=event_confusion(truth,counter,threshold,lat)
    return strict,alternate,np.argwhere(ties)

def metric(op,field):
    d={
       "TP_area":op.tp,"FP_area":op.fp,"FN_area":op.fn,
       "TN_area":op.tn,"true_positive_rate":op.recall,
       "precision":op.precision,"false_positive_rate":op.fpr
    }
    return float(d[field])

def within(old,op,field):
    tol=2e-6 if field in ("true_positive_rate","precision","false_positive_rate") else 5e-3
    return abs(float(old[field])-metric(op,field))<=tol

def run(original_v565,original_v568_diagnostic,awi_export_root,outdir):
    out=Path(outdir)
    if out.exists():raise FileExistsError("Never overwrite original source forensic result")
    audit=gate_original_source(json.loads(Path(original_v565).read_text()))
    with open(original_v568_diagnostic,newline="") as f:
        prior=list(csv.DictReader(f))
    if len(prior)!=84:raise ValueError("Requires pinned 84-row original forensic inventory")
    p={(r["gcm"],int(r["year"]),r["scenario"],r["model"],
        int(r["historical_multiplier"]) if r["historical_multiplier"] else None,
        int(r["seed"]) if r["seed"] else None):r for r in prior}
    if len(p)!=84:raise ValueError("Duplicate original strict replay evidence")
    orig_root=Path(awi_export_root)
    manifest_file=orig_root/EXPORT_MANIFEST_FILES["AWI"]
    manifest=json.loads(manifest_file.read_text())
    if (manifest.get("GCM")!="AWI" or manifest.get("calibration_performed") is not False
        or manifest.get("ssp_fitted") is not False
        or manifest.get("original_historical_only_checkpoints")!=18
        or len(manifest.get("checkpoint_sha",{}))!=18
        or len(manifest.get("cases",[]))!=4
        or {(x["year"],x["scenario"]) for x in manifest["cases"]}!=CASES):
        raise ValueError("Not original AWI verified frozen archive manifest")
    results=[];tied=[];provenance={}
    for item in manifest["cases"]:
        year,scenario=item["year"],item["scenario"]
        archive=orig_root/item["archive"]
        if digest(archive)!=item["sha256"]:
            raise ValueError("Original archived AWI future-SSP forecast SHA mismatch")
        provenance[f"{year}_{scenario}"]=item["sha256"]
        with np.load(archive,allow_pickle=False) as z:
            truth=z["reference_TAS_K"]
            months=z["target_month"].astype(int)
            if (truth.shape!=(91,26,27)
                or not np.array_equal(months,[6]*29+[7]*31+[8]*31)
                or z["historical_monthly_p95_K"].shape!=(12,26,27)
                or z["native_latitude_degrees"].shape!=(26,)):
                raise ValueError("Original AWI 91-day native source geometry changed")
            threshold=z["historical_monthly_p95_K"][months-1]
            lat=z["native_latitude_degrees"]
            for model,w,seed,key in ARMS:
                k=("AWI",year,scenario,model,w,seed)
                if k not in audit or k not in p:
                    raise ValueError("Missing original AWI seed case in audit or failure record")
                pred=z[key]
                if pred.shape!=truth.shape or pred.dtype!=np.float32:
                    raise ValueError("Expected original float32 native frozen forecast")
                strict,inclusive,positions=original_and_tied_metrics(pred,truth,threshold,lat)
                old=audit[k]
                direct_match=all(within(old,strict,field) for field in FIELDS)
                alternate_match=all(within(old,inclusive,field) for field in FIELDS)
                originally_failed=p[k]["strict_original_gate_failed"]=="True"
                if originally_failed==direct_match:
                    raise ValueError(f"Original v5.68 strict failure status not reproduced: {k}")
                if not alternate_match:
                    raise ValueError(f"Counterfactual P95 tie cannot explain original source row {k}")
                for field in FIELDS:
                    delta=metric(strict,field)-float(old[field])
                    if abs(delta-float(p[k]["delta_"+field]))>1e-6:
                        raise ValueError(f"Original forensic source delta failed: {k}/{field}")
                results.append({
                    "GCM":"AWI","year":year,"SSP":scenario,"model":model,
                    "historical_multiplier":"" if w is None else w,
                    "seed":"" if seed is None else seed,
                    "strict_original_source_replayed":direct_match,
                    "one_ULP_ties_original_reconstructed_match":alternate_match,
                    "exact_pred_equals_P95_pixel_day_count":len(positions),
                    "tied_source_event_score_changed":any(abs(metric(strict,f)-metric(inclusive,f))>1e-8 for f in FIELDS[:4]),
                    "archived_forecast_sha256":item["sha256"],
                    "source_forecast_dtype":"float32",
                    "equality_policy_changed_in_original_scoring":False,
                })
                for t,i,j in positions:
                    tied.append({
                        "GCM":"AWI","year":year,"SSP":scenario,"model":model,
                        "historical_multiplier":"" if w is None else w,
                        "seed":"" if seed is None else seed,
                        "target_day_index_0based":int(t),
                        "latitude_index_0based":int(i),
                        "longitude_index_0based":int(j),
                        "original_forecast_K":float(pred[t,i,j]),
                        "original_train_monthly_P95_K":float(threshold[t,i,j]),
                        "cosine_latitude_weight":float(np.cos(np.deg2rad(lat[i]))),
                        "row_strict_source_replay_failed":originally_failed,
                        "one_float32_ULP_counterfactual_only":True,
                    })
    if len(results)!=28:raise ValueError("Expected all 28 old AWI frozen model arms")
    failed=[r for r in results if not r["strict_original_source_replayed"]]
    ties_changed=[r for r in results if r["tied_source_event_score_changed"]]
    if len(failed)!=3 or len(ties_changed)!=3:
        raise ValueError("Expected exactly three original strict source failures affected by ties")
    if {(r["GCM"],r["year"],r["SSP"],r["model"],r["historical_multiplier"],r["seed"]) for r in failed}!=EXPECTED_FAILURES:
        raise ValueError("Original three AWI failure identities changed")
    if len(tied)!=6 or not all(r["one_ULP_ties_original_reconstructed_match"] for r in results):
        raise ValueError("Original forecast ties inventory or alternate source reconstruction failed")
    out.mkdir(parents=True)
    for name,records in (
       ("v599_original_AWI_all_28_strict_vs_oneULP_tie_rows.csv",results),
       ("v599_original_AWI_6_exact_P95_tie_pixel_days.csv",tied)
    ):
        with (out/name).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(records[0]))
            writer.writeheader();writer.writerows(records)
    provenance_report={
       "status":STATUS,"original_v565_run_id":46237399588,
       "original_v568_forensic_run_id":46749310322,
       "original_AWI_export_run_id":46744098211,
       "original_v565_sha256":digest(original_v565),
       "original_v568_84row_differences_sha256":digest(original_v568_diagnostic),
       "original_AWI_manifest_sha256":digest(manifest_file),
       "AWI_four_original_frozen_archive_SHA256":provenance,
       "original_84row_STRICT_source_replay_verified":False,
       "strict_AWI_original_replay_matched":25,
       "strict_AWI_original_replay_failed":3,
       "all_28_AWI_match_when_only_exact_float32_P95_ties_promoted_one_ULP":True,
       "original_AWI_float32_exact_tie_grid_days":len(tied),
       "original_AWI_seed_cases_with_score_affecting_ties":len(ties_changed),
       "tie_sensitivity_mathematically_explains_all_three_residuals":True,
       "old_source_original_greater_than_policy_modified":False,
       "pre_archive_float64_prediction_values_available":False,
       "underlying_actual_cause_proven":False,
       "future_SSP_targets_accessed_for_retroactive_forensics":True,
       "future_SSP_forecast_trained_or_threshold_tuned":False,
       "interpretation":"All three differences match float32 equality-boundary counterfactual to source precision; historical source may have evaluated pre-rounding predictions, not established",
    }
    (out/"v599_AWI_P95_float32_tie_forensic_manifest_NOT_84row_PASS.json").write_text(
        json.dumps(provenance_report,indent=2)+"\n")
    return provenance_report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for key in ("original-v565","original-v568-diagnostic","awi-export-root","output-dir"):
        p.add_argument("--"+key,required=True)
    x=p.parse_args()
    print(json.dumps(run(x.original_v565,x.original_v568_diagnostic,x.awi_export_root,x.output_dir),indent=2))
