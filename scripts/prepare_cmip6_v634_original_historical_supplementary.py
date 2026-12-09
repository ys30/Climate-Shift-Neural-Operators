"""v6.34 manuscript-ready Historical supplementary tables from authenticated source JSON.

Use v6.33 exact deterministic replay first. Never reopen TAS or claim SSP skill.
"""
from __future__ import annotations
import argparse
import csv
import hashlib
import json
from pathlib import Path
from scripts.audit_cmip6_v633_original_v626_v627_archive_replay import audit

METRICS=(("recall","Recall"),("precision","Precision"),("FPR","False-positive rate"))
GCMS=("CESM2","CNRM-CM6-1")

def prepare(raw626:bytes,raw627:bytes,reps=10000):
    verified=audit(raw626,raw627,reps=reps)
    if verified["status"]!="v633_AUTHENTIC_ORIGINAL_V626_V627_STATISTICAL_JSON_REPLAY_VERIFIED":
        raise ValueError("No source-authenticated Historical audit")
    if verified["GCM_year_rows"]!=20 or verified["future_SSP_TAS_chunks_read"]!=0:
        raise ValueError("Historical year provenance or SSP isolation invalid")
    groups=verified["original_GCM_summary"]
    if {g["GCM"] for g in groups}!=set(GCMS) or len(groups)!=2:
        raise ValueError("Unexpected original model sources")
    rows=[]
    for name in GCMS:
        group=next(g for g in groups if g["GCM"]==name)
        measures=group["original_FNO_vs_Persistence_event_metrics"]
        for key,label in METRICS:
            x=measures[key]
            low,high=x["paired_calendar_year_95_CI_percentage_points"]
            delta=x["FNO_minus_Persistence_percentage_points"]
            if not low<=high or not all(abs(y)<1000 for y in (low,high,delta)):
                raise ValueError("Unreasonable CI or point estimate")
            if abs(x["FNO_pooled_percent"]-x["Persistence_pooled_percent"]-delta)>1e-8:
                raise ValueError("Published percentage points inconsistent")
            if x["years_FNO_lower"]+x["years_FNO_higher"]+x["years_equal"]+x["years_undefined"]!=10:
                raise ValueError("Per-year sign accounting incomplete")
            rows.append({"GCM":name,"metric":label,
                "FNO_percent":x["FNO_pooled_percent"],
                "Persistence_percent":x["Persistence_pooled_percent"],
                "difference_pp":delta,"bootstrap_CI_low_pp":low,"bootstrap_CI_high_pp":high,
                "years_FNO_higher":x["years_FNO_higher"],
                "years_FNO_lower":x["years_FNO_lower"],
                "years_equal":x["years_equal"],
                "years_undefined":x["years_undefined"]})
    if not all(next(r for r in rows if r["GCM"]==g and r["metric"]=="Recall")["years_FNO_lower"]==10 for g in GCMS):
        raise ValueError("Original 10/10 negative Recall is missing")
    return verified,rows

def write_tables(source,rows,out:Path):
    if out.exists():raise FileExistsError("Refuse to overwrite frozen supplementary export")
    out.mkdir(parents=True)
    fields=list(rows[0])
    with (out/"S1_1970s_Historical_event_rates_source_verified.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields)
        w.writeheader();w.writerows(rows)
    yearrows=source["per_year_counts_and_rates"]
    with (out/"S2_1970s_Historical_each_year_original_confusion.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(yearrows[0]))
        w.writeheader();w.writerows(yearrows)
    provenance={k:source[k] for k in (
       "status","original_v626_SHA256","original_v627_SHA256",
       "GCM_year_rows","bootstrap_replicates_per_GCM",
       "published_v627_exact_deterministic_recomputation",
       "source_original_forecast_arrays_replayed",
       "future_SSP_TAS_chunks_read","new_SSP_generalization_established")}
    (out/"supplementary_source_manifest.json").write_text(json.dumps(provenance,indent=2)+"\n")
    lines=[
      "# Supplementary Results: original 1970–1979 Historical source-locked assessment",
      "",
      "**Source:** archived successful v6.26 / v6.27 GitHub Actions JSON, byte-SHA-checked and deterministically recalculated by v6.33 source auditor.",
      "",
      "| GCM | Metric | FNO % | Persistence % | FNO − Persistence (pp) | 95% paired-year bootstrap CI (pp) | FNO lower years / 10 |",
      "|---|---|---:|---:|---:|---|---:|",
    ]
    for r in rows:
        lines.append("| {GCM} | {metric} | {FNO_percent:.2f} | {Persistence_percent:.2f} | {difference_pp:+.2f} | [{bootstrap_CI_low_pp:+.2f}, {bootstrap_CI_high_pp:+.2f}] | {years_FNO_lower} |".format(**r))
    lines.extend(["",
      "**Protocol:** Two original GCM members; fixed 1960s-selected 0 K FNO offset; 1970–1979 summers; 87 overlapping five-day launches/year; unweighted coarse cells; strict training-only monthly P95 and three-consecutive-day-qualified event-day scores. Whole calendar years paired within each GCM, 10,000 bootstrap replicates. These uncertainty intervals do not account for serial dependence, multiplicity, or inter-GCM sampling uncertainty.",
      "",
      "**Interpretation:** The v6.26 assessment is retrospective early-Historical transfer, *not* a blind or prospective 2060s SSP test. Historical sources were previously inspected for QC. Counts are overlapping launch-day/cell scores, not independent physical episodes; the older 81/84 cross-version equivalence audit remains unresolved.",
      "",
      "**Reproduction limits:** Original archived per-year confusion counts and v6.27 bootstrap results are reproduced, but full original forecast arrays and new SSP temperature values are not opened. No future generalization conclusion can be drawn from this table.",
      "",
      "Source files: `S1_1970s_Historical_event_rates_source_verified.csv`, `S2_1970s_Historical_each_year_original_confusion.csv`, and `supplementary_source_manifest.json`."
    ])
    (out/"SUPPLEMENTARY_RESULTS_HISTORICAL_1970S.md").write_text("\n".join(lines)+"\n")
    return provenance

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--v626",type=Path,required=True)
    parser.add_argument("--v627",type=Path,required=True)
    parser.add_argument("--output-dir",type=Path,required=True)
    args=parser.parse_args()
    source,rows=prepare(args.v626.read_bytes(),args.v627.read_bytes())
    result=write_tables(source,rows,args.output_dir)
    print("PASS: six source-verified Historical supplementary metrics; no SSP")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
