"""E1 v6.00 reproducibility-locked manuscript evidence digest.

Join previously SUCCESSFUL sources; do not re-fit, manufacture uncertainty,
mix old SSP with retrospective Historical as if same validation, or grant
the old 84-row strict replay a false PASS.
"""
from __future__ import annotations
import argparse,csv,json,hashlib
from pathlib import Path

GCMS=("AWI","BCC","CAMS")
CORRECTED="FNO 4x fit-only scalar offset"
OLD_STATUS="v599_AWI_ORIGINAL_3_ROW_P95_FLOAT32_TIE_SENSITIVITY_NOT_STRICT_REPLAY_PASS"
SOURCE_FILES={
"v592":("v592_three_GCM_paired_year_exploratory_manifest.json",
        "v592_1970s_three_GCM_paired_year_24_contrasts.csv"),
"v594":("v594_fit_only_bias_incremental_contrast_manifest.json",
        "v594_three_GCM_12_bias_correction_vs_original_FNO_paired_contrasts.csv"),
"v596":("v596_original_hot_run_failure_taxonomy_manifest.json",
        "v596_84_original_hot_run_failure_category_records.csv"),
"v599":("v599_AWI_P95_float32_tie_forensic_manifest_NOT_84row_PASS.json",
        "v599_original_AWI_all_28_strict_vs_oneULP_tie_rows.csv")
}

def load(root,phase):
    manifest,table=SOURCE_FILES[phase]
    root=Path(root)/phase
    mp=root/manifest;tp=root/table
    m=json.loads(mp.read_text())
    with tp.open(newline="") as f:
        records=list(csv.DictReader(f))
    return m,records,(mp,tp)

def verify(m,records,phase):
    if phase=="v592":
        if not (m.get("status")=="v592_PAIRED_YEAR_BOOTSTRAP_REAL_HISTORICAL_1970S_EXPLORATORY_ONLY"
                and m.get("GCM_count")==3 and m.get("bootstrap_iterations")==2000
                and m.get("original_archived_aggregate_replayed_for_all_three_GCMs") is True
                and m.get("future_SSP_targets_read") is False and len(records)==24):
            raise ValueError("v592 original source / whole-year bootstrap unverified")
    elif phase=="v594":
        if not (m.get("status")=="v594_FROZEN_ORIGINAL_FNO_VS_FIT_ONLY_SCALAR_BIAS_1970S_PAIRED_EXPLORATORY"
                and m.get("GCM_count")==3 and m.get("contrast_count")==12
                and m.get("new_model_or_bias_fitted") is False
                and m.get("future_SSP_targets_opened") is False and len(records)==12):
            raise ValueError("v594 original matched correction evidence unverified")
    elif phase=="v596":
        if not (m.get("status")=="v596_REAL_HISTORICAL_HOT_RUN_FAILURE_TAXONOMY_ORIGINAL_FROZEN"
                and m.get("source_actual_GCM_count")==3
                and m.get("original_7record_missed_and_retained_run_rates_replayed") is True
                and m.get("classification_exclusive") is True
                and m.get("future_SSP_data_opened") is False and len(records)==84):
            raise ValueError("v596 original hot-run source gate unverified")
    elif phase=="v599":
        if not (m.get("status")==OLD_STATUS and
                m.get("original_84row_STRICT_source_replay_verified") is False
                and m.get("strict_AWI_original_replay_matched")==25
                and m.get("strict_AWI_original_replay_failed")==3
                and m.get("underlying_actual_cause_proven") is False
                and len(records)==28):
            raise ValueError("v599 strict old AWI 84-row failure must remain unverified")
    else:raise ValueError("Unsupported source phase")

def build(source_root,outdir):
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite original manuscript evidence digest")
    sources={}
    for phase in SOURCE_FILES:
        m,rec,paths=load(source_root,phase)
        verify(m,rec,phase)
        sources[phase]=(m,rec,paths)
    m592,rows592,_=sources["v592"]
    m594,rows594,_=sources["v594"]
    m596,rows596,_=sources["v596"]
    m599,rows599,_=sources["v599"]
    sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
    if (m594["source_original_v592_manifest_sha256"]!=sha(sources["v592"][2][0])
        or m594["source_original_v592_annual_sha256"]!=sha(
            Path(source_root)/"v592"/"v592_original_1970s_yearwise_frozen_forecast_contingency.csv")):
        raise ValueError("v594 did not consume the exact source-pinned v592 cohort")
    expected_metrics592={"rmse_K","event_recall","event_FPR","event_CSI"}
    expected_metrics594={"RMSE_K","qualified_hot_event_recall","qualified_hot_event_FPR","qualified_hot_event_CSI"}
    compiled=[]
    for gcm in GCMS:
        one592=[r for r in rows592 if r["GCM"]==gcm and r["model"]==CORRECTED]
        one594=[r for r in rows594 if r["GCM"]==gcm]
        if ({r["metric"] for r in one592}!=expected_metrics592
            or {r["metric"] for r in one594}!=expected_metrics594):
            raise ValueError(f"{gcm} incomplete source metrics")
        for metric592,metric594 in zip(
            ("rmse_K","event_recall","event_FPR","event_CSI"),
            ("RMSE_K","qualified_hot_event_recall","qualified_hot_event_FPR","qualified_hot_event_CSI")
        ):
            r592=next(r for r in one592 if r["metric"]==metric592)
            r594=next(r for r in one594 if r["metric"]==metric594)
            for r in (r592,r594):
                if float(r.get("observed_delta",r.get("point_delta")))!=float(
                    r.get("observed_delta",r.get("point_delta"))):
                    raise ValueError("NaN is not original science")
            compiled.append({
                "GCM":gcm,"metric":metric592,
                "corrected_FNO_minus_Persistence":float(r592["observed_delta"]),
                "corrected_minus_Persistence_bootstrap_lower":float(r592["paired_year_bootstrap_lower_2p5"]),
                "corrected_minus_Persistence_bootstrap_upper":float(r592["paired_year_bootstrap_upper_97p5"]),
                "corrected_FNO_minus_original_FNO":float(r594["point_delta"]),
                "corrected_minus_original_bootstrap_lower":float(r594["paired_year_95pct_lower"]),
                "corrected_minus_original_bootstrap_upper":float(r594["paired_year_95pct_upper"]),
                "independent_model_population_significance_claimed":False,
                "future_SSP_skill_inferred_from_1970s":False,
            })
    if len(compiled)!=12:raise ValueError("Missing 3x4 required matched manuscript metrics")
    rows=[]
    for g in GCMS:
        seeds=("11","22","33")
        c=[r for r in rows596 if r["GCM"]==g and
           r["model"]==CORRECTED and r["category"]=="no_interior_exceedance"]
        if len(c)!=3 or {r["seed"] for r in c}!=set(seeds):
            raise ValueError("Original adjusted FNO run classification missing")
        import statistics
        rows.append({
            "GCM":g,
            "corrected_FNO_no_interior_or_nearby_qualified_event_fraction":statistics.mean(
                float(r["fraction_of_original_true_runs"]) for r in c),
            "corrected_FNO_fully_omitted_interior_fraction":statistics.mean(
                float(r["fraction_no_interior_hot_days"]) for r in c),
            "original_frozen_seed_count":3,
            "causal_failure_mechanism_proven":False,
        })
    bad=[r for r in rows599 if r["strict_original_source_replayed"]=="False"]
    if (len(bad)!=3 or
        sum(int(r["exact_pred_equals_P95_pixel_day_count"]) for r in rows599)!=6
        or not all(r["one_ULP_ties_original_reconstructed_match"]=="True" for r in rows599)):
        raise ValueError("Old three strict AWI failures and float32 source ties did not reproduce")
    out.mkdir(parents=True)
    def save(name,records):
        path=out/name
        with path.open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]))
            w.writeheader();w.writerows(records)
    save("v600_12_source_locked_scientific_metric_contrasts.csv",compiled)
    save("v600_three_GCM_original_hot_run_omission_summary.csv",rows)
    sha_info={phase:{"manifest_sha256":sha(p[0]),"table_sha256":sha(p[1])}
              for phase,(_,_,p) in sources.items()}
    report={
        "status":"v600_CROSS_STAGE_SOURCE_LOCKED_MANUSCRIPT_EVIDENCE_NO_NEW_SCIENCE",
        "verified_source_CI_runs":{"v592":47604077600,"v594":47606634224,
                                   "v596":47609665698,"v599":47675645719},
        "same_original_Historical_1970s_cohort_v592_to_v594_sha_verified":True,
        "original_Historical_model_training_years":[1980,2004],
        "original_model_selection_years":[2005,2014],
        "scalar_fit_only_years":[1960,1969],
        "retrospective_holdout_years":[1970,1979],
        "v592_v594_v596_source_GCM_count":3,
        "old_SSP_strict_84row_matched":81,
        "old_SSP_strict_84row_failed":3,
        "legacy_floating_boundary_counterfactual_matches_all_old_AWI":True,
        "legacy_original_strict_84row_replay_verified":False,
        "unarchived_pre_float32_source_cause_proven":False,
        "future_SSP_predictive_generalization_claimed":False,
        "population_statistical_significance_claimed":False,
        "source_artifact_sha256":sha_info,
    }
    (out/"v600_source_locked_manuscript_evidence_manifest.json").write_text(
        json.dumps(report,indent=2)+"\n")
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source-root",required=True)
    p.add_argument("--output-dir",required=True)
    x=p.parse_args()
    print(json.dumps(build(x.source_root,x.output_dir),indent=2))
