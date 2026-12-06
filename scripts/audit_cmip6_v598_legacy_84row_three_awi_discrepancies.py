"""v5.98 forensic inventory of old v5.65 versus v5.68 84-row direct source replay.

Read ONLY exact pinned original v5.68 diagnostic artifact. Distinguish 81
strictly matching records from 3 AWI failures. Never relax original
source gate, never label source verification as passed, and do not infer
why the differing predicted event areas arose.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path
from collections import Counter

EXPECTED_FAILURES={
 ("AWI",2040,"ssp245","fno",4,11),
 ("AWI",2040,"ssp585","fno",1,33),
 ("AWI",2050,"ssp245","fno",1,33),
}
IDENTITY=("gcm","year","scenario","model","historical_multiplier","seed")
DELTA_FIELDS=("delta_TP_area","delta_FP_area","delta_FN_area",
              "delta_TN_area","delta_true_positive_rate",
              "delta_precision","delta_false_positive_rate",
              "delta_observed_positive_area","delta_non_event_reference_area")
STATUS="v598_LEGACY_84ROW_FORENSIC_3_AWI_DIFFERENCES_UNRESOLVED_NO_GATE_RELAXATION"

def identity(r):
    return (r["gcm"],int(r["year"]),r["scenario"],r["model"],
            int(r["historical_multiplier"]) if r["historical_multiplier"] else None,
            int(r["seed"]) if r["seed"] else None)

def run(source_dir,output_dir):
    root,out=Path(source_dir),Path(output_dir)
    if out.exists():raise FileExistsError("Never overwrite original 84-row forensic inventory")
    source=root/"v568_full_84row_direct_vs_reconstructed_differences.csv"
    prior=root/"v568_84row_source_mismatch_diagnostics.json"
    previous=json.loads(prior.read_text())
    if (previous.get("status")!="DIAGNOSTIC_ONLY_NOT_SOURCE_VERIFIED"
        or previous.get("original_frozen_source_rows_examined")!=84
        or previous.get("strict_original_84row_gate_verified") is not False
        or previous.get("strict_failed_rows")!=3):
        raise ValueError("Original failure evidence is not the strict v5.68 source audit")
    with source.open(newline="") as f:rows=list(csv.DictReader(f))
    if len(rows)!=84 or len({identity(r) for r in rows})!=84:
        raise ValueError("Missing or duplicate immutable original source rows")
    failures=[r for r in rows if r["strict_original_gate_failed"]=="True"]
    passed=[r for r in rows if r["strict_original_gate_failed"]=="False"]
    if (len(failures)!=3 or len(passed)!=81
        or {identity(r) for r in failures}!=EXPECTED_FAILURES):
        raise ValueError("Legacy original 3-row discrepancy identity differs")
    by_gcm=Counter(x["gcm"] for x in rows)
    if by_gcm!={"AWI":28,"BCC":28,"CAMS":28}:
        raise ValueError("Expected exactly 28 original source records per GCM")
    for row in rows:
        diff=[float(row[key]) for key in DELTA_FIELDS]
        if not all(math.isfinite(x) for x in diff):
            raise ValueError("Missing original native event-count differences")
        if abs(float(row["delta_observed_positive_area"]))>1e-7 or abs(float(row["delta_non_event_reference_area"]))>1e-7:
            raise ValueError("Original reference event denominator unexpectedly changed")
        # For fixed truth and total native summer area, each TP mismatch
        # must be canceled by FN and FP by TN. It doesn't establish cause.
        if abs(diff[0]+diff[2])>1e-7 or abs(diff[1]+diff[3])>1e-7:
            raise ValueError("Observed source original native confusion identity broken")
    export=[]
    for r in sorted(failures,key=identity):
        export.append({"GCM":r["gcm"],"year":int(r["year"]),
           "SSP":r["scenario"],"model":r["model"],
           "multiplier":int(r["historical_multiplier"]),
           "seed":int(r["seed"]),"archive_sha256":r["archive_sha256"],
           **{k:float(r[k]) for k in DELTA_FIELDS},
           "original_strict_replay_match":False,
           "cause_proven":False})
    out.mkdir(parents=True)
    table=out/"v598_exact_three_AWI_source_discrepancies.csv"
    with table.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(export[0]))
        writer.writeheader();writer.writerows(export)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    report={
        "status":STATUS,"original_v568_diagnostic_run_id":46749310322,
        "source_diagnostic_artifact_id":15543720000,
        "original_v565_84row_source_sha256":previous["source_sha256_v565"],
        "original_v568_84row_diagnostic_csv_sha256":sha(source),
        "original_v568_diagnostic_manifest_sha256":sha(prior),
        "original_rows":84,"matched_rows":81,"failed_rows":3,
        "rows_by_GCM":dict(by_gcm),
        "failed_rows_all_AWI":True,
        "truth_positive_and_negative_area_denominators_unchanged":True,
        "three_failures_source":export,
        "predicted_positive_qualifying_event_area_changed":True,
        "original_strict_source_gate_verified":False,
        "source_mismatch_resolved":False,
        "replay_tolerances_relaxed":False,
        "old_SSP_forecast_targets_refitted":False,
        "future_SSP_skill_inferred":False,
        "cause_hypotheses_not_established":"Potential threshold-rounding, prediction dtype/replay, and source precision differences must be tested using original frozen data",
        "discrepancy_table_sha256":sha(table),
    }
    (out/"v598_legacy_84row_forensic_status_NOT_REPLAY_PASS.json").write_text(
        json.dumps(report,indent=2,allow_nan=False)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.source_dir,a.output_dir),indent=2))
