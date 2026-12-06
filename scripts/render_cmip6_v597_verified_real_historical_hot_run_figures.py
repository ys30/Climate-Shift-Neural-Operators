"""v5.97 publication-ready figures from *successful* real v5.96 hot-run source.

This only renders pre-computed original 1970s Historical descriptive rates.
Does not recompute experiments, train models, tune P95, or access SSP targets.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np

GCM=("AWI","BCC","CAMS")
METHODS=("Persistence","FNO 4x original","FNO 4x fit-only scalar offset")
CLASS=("interior_3day_retained","qualified_forecast_nearby_or_boundary_shift",
       "partial_unqualified_interior_exceedance","no_interior_exceedance")
STATUS="v597_ORIGINAL_V596_THREE_GCM_PUBLICATION_FIGURES_DESCRIPTIVE_ONLY"

def read_and_verify(root):
    root=Path(root)
    mfile=root/"v596_original_hot_run_failure_taxonomy_manifest.json"
    m=json.loads(mfile.read_text())
    if (m.get("status")!="v596_REAL_HISTORICAL_HOT_RUN_FAILURE_TAXONOMY_ORIGINAL_FROZEN"
        or m.get("source_actual_GCM_count")!=3
        or m.get("original_7record_missed_and_retained_run_rates_replayed") is not True
        or m.get("classification_exclusive") is not True
        or m.get("new_model_fitted") is not False
        or m.get("new_threshold_selected") is not False
        or m.get("future_SSP_data_opened") is not False):
        raise ValueError("No verified original v5.96 provenance/score replay")
    file=root/"v596_84_original_hot_run_failure_category_records.csv"
    with file.open(newline="") as f:
        rows=list(csv.DictReader(f))
    if len(rows)!=84:raise ValueError("Expected 84 original source-category records")
    seen={(r["GCM"],r["model"],r["seed"],r["category"]) for r in rows}
    if len(seen)!=84:raise ValueError("Duplicate original model/seed/category")
    data={}
    for gcm in GCM:
        for model in METHODS:
            seeds=("",) if model==METHODS[0] else ("11","22","33")
            for seed in seeds:
                ss=[r for r in rows if
                    (r["GCM"],r["model"],r["seed"])==(gcm,model,seed)]
                if {r["category"] for r in ss}!=set(CLASS):
                    raise ValueError("Missing original run taxonomy class")
                ss.sort(key=lambda r:CLASS.index(r["category"]))
                fractions=np.array([float(r["fraction_of_original_true_runs"]) for r in ss])
                if not (np.isfinite(fractions).all()
                        and np.all(fractions>=0)
                        and np.isclose(fractions.sum(),1,rtol=0,atol=1e-9)):
                    raise ValueError("Original run category fractions do not partition one")
                omit=np.array([float(r["fraction_no_interior_hot_days"]) for r in ss])
                retain=np.array([float(r["fraction_interior_3day_retained"]) for r in ss])
                if not (np.max(omit)-np.min(omit)<1e-9 and
                        np.max(retain)-np.min(retain)<1e-9 and
                        np.isclose(retain[0],fractions[0],rtol=0,atol=1e-9)):
                    raise ValueError("Original fully omitted or retained run ratio mutated")
                data[(gcm,model,seed)]=(fractions,omit[0])
    if len(data)!=21:raise ValueError("Original 21 GCM/model/seed trajectories missing")
    return data,m,file,mfile

def rows_for_plot(data):
    rows=[]
    for g in GCM:
        for model in METHODS:
            keys=[(g,model,s) for s in (("",) if model==METHODS[0] else ("11","22","33"))]
            vals=np.mean([data[key][0] for key in keys],axis=0)
            omitted=float(np.mean([data[key][1] for key in keys]))
            row={"GCM":g,"method":model,
                 **{c:float(vals[k]*100) for k,c in enumerate(CLASS)},
                 "fully_omitted_original_run_pct":omitted*100,
                 "original_seed_count":len(keys)}
            rows.append(row)
    return rows

def run(source,outdir):
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite original v5.97 figure archive")
    data,m,csvfile,mfile=read_and_verify(source)
    rows=rows_for_plot(data)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out.mkdir(parents=True)
    labels={"Persistence":"Persistence",
            "FNO 4x original":"Original FNO4×",
            "FNO 4x fit-only scalar offset":"1960s fit-only offset FNO4×"}
    fig,axes=plt.subplots(1,3,figsize=(14.2,5.1),sharey=True,layout="constrained")
    cmap=plt.get_cmap("tab20c")
    colors=[cmap(x) for x in [0,4,8,12]]
    for ax,g in zip(axes,GCM):
        mine=[r for r in rows if r["GCM"]==g]
        positions=np.arange(3)
        base=np.zeros(3)
        for i,key in enumerate(CLASS):
            values=np.asarray([r[key] for r in mine])
            ax.bar(positions,values,bottom=base,color=colors[i],label=key)
            base+=values
        ax.set_xticks(positions,["Persistence","Original FNO4×","Adjusted FNO4×"],
                      rotation=29,ha="right")
        ax.set_title(g,fontweight="bold")
        ax.set_ylim(0,100)
        ax.grid(axis="y",alpha=.2)
    axes[0].set_ylabel("Observed ≥3-day hot-run fraction (%)")
    fig.legend([x for x in axes[0].containers],
               ["Interior 3-day run retained","Qualified forecast nearby (±2 days)",
                "Partial interior exceedance","No interior or nearby qualified forecast"],
               loc="outside lower center",ncols=2,frameon=False)
    fig.suptitle("Original Historical 1970–1979: frozen FNO hot-run outcomes")
    fig.savefig(out/"v597_three_GCM_original_hot_run_failure_taxonomy.png",dpi=200)
    fig.savefig(out/"v597_three_GCM_original_hot_run_failure_taxonomy.pdf")
    plt.close(fig)

    fig,ax=plt.subplots(figsize=(8.8,4.8),layout="constrained")
    xx=np.arange(3)
    width=.25
    for i,model in enumerate(METHODS):
        vals=[next(r for r in rows if r["GCM"]==g and r["method"]==model)
              ["fully_omitted_original_run_pct"] for g in GCM]
        ax.bar(xx+(i-1)*width,vals,width,label=labels[model])
    ax.set_xticks(xx,GCM)
    ax.set_ylim(0,100)
    ax.set_ylabel("True hot runs with zero forecast hot days in interior (%)")
    ax.set_title("Complete interior hot-run omission: original native lead-five forecasts")
    ax.legend(frameon=False)
    ax.grid(axis="y",alpha=.2)
    fig.savefig(out/"v597_three_GCM_original_fully_omitted_run_fraction.png",dpi=200)
    fig.savefig(out/"v597_three_GCM_original_fully_omitted_run_fraction.pdf")
    plt.close(fig)

    table=out/"v597_3GCM_9method_paper_figure_source_table.csv"
    with table.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    manifest={"status":STATUS,"GCM_count":3,"source_v596_success_run_id":47609665698,
              "source_v596_84_rows_sha256":sha(csvfile),
              "source_v596_manifest_sha256":sha(mfile),
              "source_original_84_taxonomy_rows_verified":True,
              "original_fully_omitted_and_retained_rates_replayed":True,
              "source_original_model_seeds_fixed":[11,22,33],
              "output_9_method_rows":9,
              "plots_generated_without_new_thresholds_or_fit":True,
              "future_SSP_targets_opened":False,
              "population_significance_claimed":False,
              "source_table_SHA256":sha(table)}
    (out/"v597_source_verified_figure_manifest.json").write_text(
        json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--source-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(run(a.source_dir,a.output_dir),indent=2))
