"""E1 v5.91 independent three-GCM v5.85/v5.88/v5.90 actual source synthesis.

Summarize frozen Historical-only pre-1980 1970s holdouts WITHOUT GCM pooling,
significance testing, re-estimating corrections, or checkpoint tuning.
"""
from __future__ import annotations
import argparse, csv, hashlib, json, math
from pathlib import Path

GCM_CONFIG = {
    "AWI": ("v588_AWI_1970s_real_Historical_3_model_means.csv",
            "v588_AWI_1970s_real_Historical_7_heldout_records.csv",
            "v588_AWI_fit_only_bias_Historical_holdout_manifest.json"),
    "BCC": ("v585_BCC_1970s_real_Historical_3_model_means.csv",
            "v585_BCC_1970s_real_Historical_7_heldout_records.csv",
            "v585_BCC_fit_only_bias_Historical_holdout_manifest.json"),
    "CAMS": ("v590_CAMS_1970s_real_Historical_3_model_means.csv",
             "v590_CAMS_1970s_real_Historical_7_heldout_records.csv",
             "v590_CAMS_fit_only_bias_Historical_holdout_manifest.json"),
}
MODELS = ("Persistence", "FNO 4x original", "FNO 4x fit-only scalar offset")
METRICS = (
    "RMSE_across_all_10years_K", "weighted_qualified_event_recall",
    "weighted_qualified_event_FPR", "weighted_qualified_event_CSI",
    "weighted_true_run_fully_omitted_fraction",
    "weighted_true_run_interior_3day_retention_fraction",
)
RUN_IDS = {"AWI": 47594666188, "BCC": 47555746233, "CAMS": 47594707235}

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))

def validate_source(gcm, root):
    mean_path, individual_path, manifest_path = [
        root / name for name in GCM_CONFIG[gcm]
    ]
    m = json.loads(manifest_path.read_text())
    if (m.get("GCM") != gcm or m.get("historical_fit_years") != [1960,1969]
        or m.get("independent_Historical_holdout_years") != [1970,1979]
        or m.get("calibration_parameters_selected_without_1970s_truth") is not True
        or m.get("validation_set_used_for_parameter_selection") is not False
        or m.get("holdout_evaluated_once") is not True
        or m.get("all_event_runs_scored_separately_by_year") is not True
        or m.get("future_SSP_test_data_opened") is not False
        or m.get("independent_future_SSP_generalization_established") is not False
        or set(m.get("fitted_scalar_additive_bias_K_by_seed", {})) != {"11","22","33"}
        or any(not math.isfinite(float(x)) for x in
               m["fitted_scalar_additive_bias_K_by_seed"].values())):
        raise ValueError(f"{gcm}: original historical split or no-SSP contract failed")
    lines = read_csv(mean_path)
    seeds = read_csv(individual_path)
    if (len(lines) != 3 or len(seeds) != 7
        or [x["model"] for x in lines] != list(MODELS)
        or [x["model"] for x in seeds].count("Persistence") != 1
        or any([x["model"] for x in seeds].count(model) != 3 for model in MODELS[1:])
        or any(x["GCM"] != gcm for x in lines+seeds)):
        raise ValueError(f"{gcm}: noncanonical original 3-model/7-record cohort")
    for model in MODELS[1:]:
        found={x["seed"] for x in seeds if x["model"] == model}
        if found != {"11","22","33"}:
            raise ValueError(f"{gcm}: missing original frozen FNO seeds")
    output = {}
    for line in lines:
        model = line["model"]
        group = [x for x in seeds if x["model"] == model]
        if int(line["heldout_Historical_years"]) != 10:
            raise ValueError(f"{gcm}: holdout year count mutated")
        for k in METRICS:
            v = float(line[k])
            vals = [float(x[k]) for x in group]
            if not all(math.isfinite(t) for t in vals+[v]):
                raise ValueError(f"{gcm}: nonfinite {k}")
            mean = sum(vals)/len(vals)
            if not math.isclose(v, mean, rel_tol=1e-8, abs_tol=1e-8):
                raise ValueError(f"{gcm}: source model mean does not match individual seeds for {k}")
            if k != "RMSE_across_all_10years_K" and not 0 <= v <= 1:
                raise ValueError(f"{gcm}: invalid event metric {k}")
            output.setdefault(model, {})[k] = v
    return output, {"GCM":gcm,"run_id":RUN_IDS[gcm],
                    "mean_csv_sha256":sha(mean_path),
                    "individual_csv_sha256":sha(individual_path),
                    "manifest_sha256":sha(manifest_path),
                    "original_frozen_prediction_archive_SHA256":m.get(
                        f"original_verified_v{ {'AWI':'587','BCC':'584','CAMS':'589'}[gcm] }_predictions_SHA256")}

def compare(data):
    rows=[]
    for gcm in ("AWI","BCC","CAMS"):
        means=data[gcm]
        base=means["Persistence"]
        for model in MODELS:
            z=means[model]
            row={"GCM":gcm,"method":model}
            row.update({k:z[k] for k in METRICS})
            row["RMSE_improvement_vs_persistence_K"]=base[METRICS[0]]-z[METRICS[0]]
            row["event_recall_change_vs_persistence_pp"]=100*(z[METRICS[1]]-base[METRICS[1]])
            row["event_CSI_change_vs_persistence_pp"]=100*(z[METRICS[3]]-base[METRICS[3]])
            row["full_true_hot_run_omission_change_vs_persistence_pp"]=100*(z[METRICS[4]]-base[METRICS[4]])
            rows.append(row)
    if len(rows) != 9:
        raise ValueError("Three real GCMs times three fixed model policies required")
    return rows

def render_report(rows, evidence):
    table = [
        "| GCM | Model | RMSE (K) ↓ | Recall (%) ↑ | FPR (%) ↓ | CSI (%) ↑ | True hot-run omissions (%) ↓ |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        f=lambda key:100*row[key]
        table.append(
            f"| {row['GCM']} | {row['method']} | {row['RMSE_across_all_10years_K']:.4f} "
            f"| {f('weighted_qualified_event_recall'):.2f} "
            f"| {f('weighted_qualified_event_FPR'):.2f} "
            f"| {f('weighted_qualified_event_CSI'):.2f} "
            f"| {f('weighted_true_run_fully_omitted_fraction'):.2f} |"
        )
    corrected=[r for r in rows if r["method"]==MODELS[2]]
    if len(corrected)!=3:raise ValueError("Unvalidated GCM count")
    rmse=sum(r["RMSE_improvement_vs_persistence_K"]>0 for r in corrected)
    recall=sum(r["event_recall_change_vs_persistence_pp"]<0 for r in corrected)
    csi=sum(r["event_CSI_change_vs_persistence_pp"]<0 for r in corrected)
    txt=[
        "# E1 v5.91 — Three-GCM independent original Historical lead-5 holdouts",
        "",
        "**Result:** original AWI, BCC, CAMS actual native Historical source, frozen",
        "FNO4× forecasts, source-separated 1960s one-scalar bias fit and untouched",
        "1970s evaluation. Original FNO trained in 1980–2004 and model selected",
        "using 2005–2014: these earlier periods are **backward-in-Historical** tests,",
        "**NOT** prospective climate-shift, future-SSP generalization, or mediation.",
        "",
        "## Frozen 1970–1979 source-backed metrics",
        *table, "",
        "Definitions: original frozen FNO seed means average the three equal-weight",
        "seeds (11, 22, 33); Persistence is evaluated once per GCM. Event days",
        "are a per-pixel ≥3-consecutive-day exceedance of each GCM's own fixed",
        "1980–2004 Historical training-only monthly P95 of daily mean TAS (not TASMAX).",
        "Events never connect across yearly summer boundaries; spatial weights",
        "use cosine latitude. Do not pool pixels, models or seeds as independent GCMs.",
        "",
        "## Descriptive, NOT inferential, agreement",
        f"- Corrected FNO improves plain RMSE versus Persistence in **{rmse}/3** GCMs.",
        f"- Corrected FNO has lower qualified-hot-day Recall in **{recall}/3** GCMs.",
        f"- Corrected FNO has lower qualified-hot-day CSI in **{csi}/3** GCMs.",
        "- These are three already-explored GCM members, NOT a preregistered",
        "  randomly sampled GCM population; a 3/3 pattern does not prove generality.",
        "- A single scalar offset is not optimized for event CSI/Recall.",
        "- The three GCMs have different native geographic grids and climate",
        "  distributions, so absolute temperature RMSE should NOT be averaged across",
        "  models to claim an ensemble skill score.",
        "- Cross-version original 84-row replay still matches **81/84**, not full",
        "  source-level equivalence. Resolve before saying exact complete replay.",
        "",
        "## Immutable GitHub original run and artifact evidence",
    ]
    for gcm in ("AWI","BCC","CAMS"):
        e=evidence[gcm]
        txt.extend([f"- **{gcm}** source CI [#{e['run_id']}](https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/{e['run_id']})",
                    f"  - mean CSV SHA256: `{e['mean_csv_sha256']}`",
                    f"  - 7-individual CSV SHA256: `{e['individual_csv_sha256']}`",
                    f"  - split/fit manifest SHA256: `{e['manifest_sha256']}`"])
    txt.extend(["", "## Pending scientific validation",
                "Use per-year paired uncertainty and multiple GCM bootstrap/leave-one-GCM-out",
                "sensitivity as explicitly exploratory; no unwarranted p-values.",
                "Assess event rarity, grid differences, precision/recall trade-off,",
                "and bias-correction sensitivity. No raw future SSP targets were",
                "opened in this v5.91 cross-source synthesis.", ""])
    return "\n".join(txt)

def run(root, output):
    root,output=Path(root),Path(output)
    if output.exists():raise FileExistsError("Do not overwrite a frozen three-source synthesis")
    source={}; evidence={}
    for gcm in ("AWI","BCC","CAMS"):
        source[gcm],evidence[gcm]=validate_source(gcm,root/gcm.lower())
    rows=compare(source)
    output.mkdir(parents=True)
    with (output/"v591_1970s_three_GCM_9_methods.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    (output/"E1_V591_THREE_GCM_REAL_HISTORICAL_HOLDOUT_RESULTS.md").write_text(
        render_report(rows,evidence))
    m={"status":"v591_THREE_GCM_REAL_HISTORICAL_ONLY_DESCRIPTIVE_AUDIT",
       "GCM_count":3,"GCMs":["AWI","BCC","CAMS"],
       "historical_fit_years":[1960,1969],
       "historical_holdout_years":[1970,1979],
       "original_training_years":[1980,2004],
       "original_checkpoint_selection_years":[2005,2014],
       "source_manifests_and_csv_sha256":evidence,
       "future_SSP_data_opened":False,
       "posthoc_GCM_significance_claimed":False,
       "independent_future_GCM_generalization_established":False,
       "cross_version_original_84row_replay_fully_equivalent":False,
       "source_files_sha256":{
           name:sha(output/name) for name in (
               "v591_1970s_three_GCM_9_methods.csv",
               "E1_V591_THREE_GCM_REAL_HISTORICAL_HOLDOUT_RESULTS.md")},
       }
    (output/"v591_three_GCM_real_Historical_source_manifest.json").write_text(
        json.dumps(m,indent=2)+"\n")
    return m

if __name__=="__main__":
    a=argparse.ArgumentParser()
    a.add_argument("--source-root",required=True)
    a.add_argument("--output-dir",required=True)
    args=a.parse_args()
    print(json.dumps(run(args.source_root,args.output_dir),indent=2))
