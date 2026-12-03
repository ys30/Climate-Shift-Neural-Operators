"""Compare frozen FNO weights with SAME-condition Persistence at original 0 K.

Source: CI #46774366850, artifact #15555207262. Descriptive GCM-level
means only; strict historical v5.65 equivalence remains FAILED (81/84).
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math,statistics
from pathlib import Path

GCMS=("AWI","BCC","CAMS")
YEARS=(2040,2050)
SSPS=("ssp245","ssp585")
SEEDS=(11,22,33)
RUN_IDS={"AWI":46744129282,"BCC":46737630758,"CAMS":46744129159}
MEASURES=("recall","fpr","precision")
STATUS="v568_NATIVE_EXPLORATORY_PERSISTENCE_BASELINE_NOT_ORIGINAL_EQUIVALENT"

def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def run(source_csv,output_dir):
    source_csv=Path(source_csv)
    with source_csv.open(newline="") as file:
        rows=list(csv.DictReader(file))
    if len(rows)!=372:
        raise ValueError("Expected exactly 372 CI-reproduced native-source records")
    bykey={}
    for row in rows:
        g=row["gcm"]
        if g not in GCMS or int(row["source_run_id"])!=RUN_IDS[g]:
            raise ValueError("Non-pinned original GCM exporter")
        y=int(row["year"]);ssp=row["scenario"];m=row["model"]
        if y not in YEARS or ssp not in SSPS:
            raise ValueError("Unexpected source future year/SSP")
        o=float(row["offset_K"])
        if m=="persistence":
            if o!=0 or row["seed"] or row["historical_multiplier"]:
                raise ValueError("Persistence must be original unshifted one-per-condition")
            arm="Persistence";seed=None
        elif m=="fno":
            w=int(row["historical_multiplier"]);seed=int(row["seed"])
            if w not in (1,4) or seed not in SEEDS or o not in (-1,-.5,0,.5,1):
                raise ValueError("Unexpected frozen FNO weight/seed/offset")
            arm=f"FNO {w}x"
        else:
            raise ValueError("Unknown frozen model arm")
        for metric in ("recall","fpr"):
            n=float(row[metric])
            if not math.isfinite(n) or not 0<=n<=1:
                raise ValueError(f"Invalid {metric}")
        key=(g,y,ssp,arm,seed,o)
        if key in bykey:
            raise ValueError("Repeated source/condition/arm/seed/offset")
        bykey[key]=row
    if len(bykey)!=372:
        raise ValueError("Duplicated or incomplete source identity grid")

    records=[];pairs=[]
    for g in GCMS:
        for y in YEARS:
            for ssp in SSPS:
                original=bykey.get((g,y,ssp,"Persistence",None,0))
                if original is None:raise ValueError("Missing Persistence native condition")
                for w in (1,4):
                    arms=[]
                    for seed in SEEDS:
                        arms.append(bykey.get((g,y,ssp,f"FNO {w}x",seed,0)))
                        for offset in (-1,-.5,.5,1):
                            if (g,y,ssp,f"FNO {w}x",seed,offset) not in bykey:
                                raise ValueError("Incomplete full original 372-row offset series")
                    if any(a is None for a in arms):
                        raise ValueError("Incomplete seed-averaged zero-offset FNO arm")
                    baseline={metric:float(original[metric]) for metric in MEASURES}
                    fno={metric:statistics.mean(float(a[metric]) for a in arms) for metric in MEASURES}
                    for model,vals,n in (("Persistence",baseline,1),(f"FNO {w}x",fno,3)):
                        records.append({"gcm":g,"year":y,"scenario":ssp,"arm":model,
                                        "seeds_per_condition":n,
                                        **{f"mean_{k}":vals[k] for k in MEASURES}})
                    pairs.append({"gcm":g,"year":y,"scenario":ssp,"weight":w,
                                  **{f"delta_fno_minus_persistence_{k}_pp":
                                     100*(fno[k]-baseline[k]) for k in MEASURES}})
    # Persistence must be reported once for each GCM-year-SSP, not copied twice
    records=[v for v in records if v["arm"]!="Persistence" or v["arm"]=="Persistence" and
             (v["gcm"],v["year"],v["scenario"]) not in
             {(p["gcm"],p["year"],p["scenario"]) for p in records[:records.index(v)] if p["arm"]=="Persistence"}]
    if len(records)!=36 or len(pairs)!=24:
        raise ValueError(f"Unexpected 12 baseline + 24 FNO groups: {len(records)}, {len(pairs)}")
    means=[]
    for g in GCMS:
        for arm in ("Persistence","FNO 1x","FNO 4x"):
            cohort=[v for v in records if v["gcm"]==g and v["arm"]==arm]
            if len(cohort)!=4:raise ValueError("Expected four correlated conditions")
            means.append({"gcm":g,"arm":arm,"correlated_conditions":len(cohort),
                          **{f"mean_{k}":statistics.mean(v[f"mean_{k}"] for v in cohort)
                             for k in MEASURES}})
    deltas=[]
    for g in GCMS:
        for w in (1,4):
            group=[p for p in pairs if p["gcm"]==g and p["weight"]==w]
            if len(group)!=4:raise ValueError("Expected four matched scenarios")
            deltas.append({"gcm":g,"arm":f"FNO {w}x",
                           **{f"delta_{k}_pp":statistics.mean(
                               p[f"delta_fno_minus_persistence_{k}_pp"] for p in group)
                               for k in MEASURES},
                           "condition_count":4,
                           "recall_deficit_in_all_four_conditions":all(
                               p["delta_fno_minus_persistence_recall_pp"]<0 for p in group)})
    # Safety gate: never let a source-population/baseline change silently invert
    # the archived manuscript narrative.
    if not all(v["recall_deficit_in_all_four_conditions"] for v in deltas):
        raise ValueError("Observed FNO/Persistence Recall relationship changed; investigate")

    dest=Path(output_dir)
    if dest.exists():raise FileExistsError("Output path exists; don't overwrite provenance")
    dest.mkdir(parents=True)
    def export(name,data):
        with (dest/name).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]))
            writer.writeheader();writer.writerows(data)
    export("zero_offset_original_persistence_and_fno_case_means.csv",records)
    export("zero_offset_fno_vs_persistence_condition_matched_differences.csv",pairs)
    export("zero_offset_three_GCM_original_baseline_means.csv",means)
    export("zero_offset_FNO_minus_Persistence_GCM_contrasts.csv",deltas)
    manifest={
      "status":STATUS,"source_run_id":46774366850,
      "source_artifact_id":15555207262,"input_sha256":sha256(source_csv),
      "source_records":372,"independent_GCM_count":3,
      "repeated_future_conditions_per_GCM":4,
      "baseline_per_condition_count":1,"FNO_seeds_per_arm_condition":3,
      "zero_offset_condition_arm_means":36,
      "matched_condition_weight_contrasts":24,
      "original_v565_cross_version_84row_exact_equivalence_pass":False,
      "matched_original_source_records":81,
      "offset_calibration_or_optimization_performed":False,
      "source_tensors_modified":False,
      "inferential_CIs_computed":False,
      "interpretation":"Same-condition Persistence vs frozen FNO event-day metrics; independent GCM n=3 only. Descriptive direct-native exploratory analysis.",
    }
    (dest/"baseline_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source-csv",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.source_csv,a.output_dir),indent=2))
