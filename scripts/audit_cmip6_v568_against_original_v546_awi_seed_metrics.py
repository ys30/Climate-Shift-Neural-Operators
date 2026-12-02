"""Read-only v5.46 AWI original seed metrics vs v5.68 native 0 K source.

v5.46 and v5.68 original archives come from distinct completed GitHub Actions
runs. Never fix a failed v5.65 84-row zero-offset source-equivalence gate by
altering a prediction, widening a tolerance, or claiming this comparative audit
is independent observational validation.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path

STATUS="v568_AWI_v546_original_per_seed_metric_comparison_25_of_28"
OLD_STATUS="v546_AWI_frozen_2040_2050_episode_matching_robustness"
FIELDS=("year","scenario","model","historical_multiplier","seed")
EXPECTED={(year,ssp,model,weight,seed)
          for year in (2040,2050) for ssp in ("ssp245","ssp585")
          for model,weight,seed in
          [("persistence",None,None)]+[("fno",w,seed)
                                         for w in (1,4) for seed in (11,22,33)]}
EXPECTED_DIFF={(2040,"ssp245","fno",4,11),
               (2040,"ssp585","fno",1,33),
               (2050,"ssp245","fno",1,33)}
TOL=1e-10

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def key(row,source):
    if source=="old":
        return (int(row["year"]),row["scenario"],row["model"],
                row["historical_multiplier"],row["seed"])
    def optional_int(value):
        if value in (None,"","None"):
            return None
        return int(value)
    return (int(row["year"]),row["scenario"],row["model"],
            optional_int(row["historical_multiplier"]),optional_int(row["seed"]))

def audit(original_json, direct_csv, destination):
    original_json,direct_csv=Path(original_json),Path(direct_csv)
    original=json.loads(original_json.read_text())
    if (original.get("status")!=OLD_STATUS
        or original.get("original_three_day_event_day_metrics_reproduced") is not True
        or original.get("ssp_fitted") is not False
        or len(original.get("records",[]))!=28):
        raise ValueError("Unexpected original historical source AWI v5.46 archive")
    old={}
    for row in original["records"]:
        k=key(row,"old")
        if k in old:
            raise ValueError("Duplicated original AWI v5.46 seed")
        old[k]=row
    if set(old)!=EXPECTED:
        raise ValueError("Missing historical 28 original AWI seed records")
    with direct_csv.open(newline="") as f:
        all_new=list(csv.DictReader(f))
    if len(all_new)!=372:
        raise ValueError("Expected exact 372-row source-native experimental archive")
    current={}
    for row in all_new:
        if row["gcm"]!="AWI" or float(row["offset_K"])!=0:
            continue
        if int(row["source_run_id"])!=46744129282:
            raise ValueError("Native source exporter run does not match original pinned AWI archive")
        k=key(row,"new")
        if k in current:
            raise ValueError("Duplicated v5.68 AWI unshifted frozen seed")
        current[k]=row
    if set(current)!=EXPECTED:
        raise ValueError("Missing v5.68 original AWI 28-arm 0 K source grid")
    results=[]
    for k in sorted(EXPECTED,key=str):
        before=old[k];after=current[k]
        r0=float(before["three_day_event_day_recall"])
        p0=float(before["three_day_event_day_precision"])
        r1=float(after["recall"])
        p1=float(after["precision"])
        if not all(math.isfinite(v) and 0<=v<=1 for v in (r0,p0,r1,p1)):
            raise ValueError("Nonfinite or out-of-range original event metric")
        dr=r1-r0;dp=p1-p0
        results.append({
            "year":k[0],"scenario":k[1],"model":k[2],
            "historical_multiplier":k[3],"seed":k[4],
            "original_v546_recall":r0,"direct_v568_recall":r1,
            "delta_direct_minus_original_recall":dr,
            "original_v546_precision":p0,"direct_v568_precision":p1,
            "delta_direct_minus_original_precision":dp,
            "metrics_match_strict":abs(dr)<=TOL and abs(dp)<=TOL,
        })
    mismatch={key(row,"old") for row in results if not row["metrics_match_strict"]}
    if mismatch!=EXPECTED_DIFF:
        raise ValueError("Unexpected original v5.46↔v5.68 AWI mismatch pattern; manual review")
    target=Path(destination)
    if target.exists():
        raise FileExistsError("Refuse to overwrite original source discrepancy audit")
    target.mkdir(parents=True)
    with (target/"v546_vs_v568_28_original_AWI_seed_metrics.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    meta={
        "status":STATUS,"AWI_source_arms":28,
        "strict_matching_source_arms":28-len(mismatch),
        "strict_mismatching_source_arms":len(mismatch),
        "matched_source_rows_are_original_v546_not_only_v565_reconstruction":True,
        "original_v546_run_id":46176510328,
        "original_v546_artifact_id":15275947475,
        "direct_native_v568_experiment_run_id":46774366850,
        "direct_native_v568_experiment_artifact_id":15555207262,
        "AWI_direct_source_export_run_id":46744129282,
        "old_json_sha256":digest(original_json),
        "new_csv_sha256":digest(direct_csv),
        "metric_strict_absolute_tolerance":TOL,
        "unexpected_mismatch_count":0,
        "mismatching_source_identities":[list(k) for k in sorted(mismatch,key=str)],
        "conclusion":"The same three AWI arm/seed anomalies are present in the v5.46 original direct evaluation metrics, not created solely by the v5.65 reconstructed weighted confusion audit. Historical Kelvin tensors remain unarchived; causal numerical origin unresolved; 84-row original-equivalence gate remains FAILED.",
        "strict_84row_equivalence_pass":False,
        "models_retrained":False,"source_values_modified":False,
    }
    (target/"v546_vs_v568_AWI_original_metric_audit_manifest.json").write_text(
        json.dumps(meta,indent=2,allow_nan=False)+"\n")
    return meta

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--original-v546",required=True)
    p.add_argument("--direct-native-v568",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(audit(a.original_v546,a.direct_native_v568,a.output_dir),indent=2))
if __name__=="__main__":
    main()
