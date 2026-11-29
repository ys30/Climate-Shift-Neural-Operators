"""E1 v5.59 verified GCM-level physical hot-episode continuity figures.

Reads only successful v5.56 source-locked 12 paired case artifact.
Display 3 independent GCM units; 4 within-model correlated cases are
jittered descriptive points, NOT independent confidence intervals.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean

STATUS="v559_three_GCM_original_frozen_physical_continuity_manuscript_figures"
SOURCE="v556_three_GCM_physical_temporal_gaps_vs_candidate_links"
RUN=46231434416
GCMS=("AWI","BCC","CAMS")
CONDITIONS=((2040,"ssp245"),(2040,"ssp585"),(2050,"ssp245"),(2050,"ssp585"))
FIELDS=(
 ("physical_strict_split_fraction","Strict qualifying-run split excess (pp)","fig_v559_physical_splits.png"),
 ("physical_internal_gap_fraction","Within-reference-event forecast-cold gap excess (pp)","fig_v559_internal_cold_gaps.png"),
 ("physical_forecast_hot_coverage_on_reference_episode_days","Forecast hot-day coverage difference (pp)","fig_v559_hotday_coverage.png"),
 ("relaxed_candidate_multi_link_fraction","Relaxed candidate multi-link difference (pp)","fig_v559_matching_links_NOT_physical.png"),
)
KEY=lambda metric:"fno_1x_minus_persistence_"+metric

def verified(d):
    if (d.get("status")!=SOURCE or d.get("source_runs")!={
           "AWI":46217927662,"BCC":46220082678,"CAMS":46230631995}
        or d.get("independent_GCM_count")!=3 or d.get("correlated_GCM_year_SSP_cases")!=12
        or d.get("original_frozen_Persistence_and_FNO_seed_rows")!=84
        or d.get("original_historical_only_checkpoint_count")!=54
        or d.get("strict_matching_reproduced_from_v546_v547_v548") is not True
        or d.get("no_future_SSP_fitting") is not True):
        raise ValueError("Three original GCM source-frozen audit identity or checkpoint gate changed")
    rows=d.get("paired_12_physical_gap_cases",[])
    expected={(g,y,s) for g in GCMS for y,s in CONDITIONS}
    if len(rows)!=12 or {(r["gcm"],r["year"],r["scenario"]) for r in rows}!=expected:
        raise ValueError("Require exactly original 12 unique correlated GCM-year-SSP cases")
    for r in rows:
        for metric,_,_ in FIELDS:
            val=r.get(KEY(metric))
            if val is None or isinstance(val,bool) or not isinstance(val,(int,float)) or not math.isfinite(val):
                raise ValueError("Missing or nonfinite original audited signed physical effect")
        if abs(r[KEY("physical_strict_split_fraction")]-
               r[KEY("strict_candidate_multi_link_fraction")])>1e-7:
            raise ValueError("Strict physical splitting must remain assignment invariant")
    for metric,_,_ in FIELDS:
        vals=[r[KEY(metric)] for r in rows]
        signs=d.get("direction_counts",{}).get(KEY(metric),{})
        if (signs.get("positive")!=sum(x>1e-9 for x in vals)
            or signs.get("negative")!=sum(x< -1e-9 for x in vals)
            or signs.get("equal")!=sum(abs(x)<=1e-9 for x in vals)
            or signs.get("undefined")!=0):
            raise ValueError("Effect direction does not reproduce successful source audit")
    return sorted(rows,key=lambda r:(GCMS.index(r["gcm"]),CONDITIONS.index((r["year"],r["scenario"]))))

def make(source,outdir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    rows=verified(source)
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not replace immutable source-verified figures")
    out.mkdir(parents=True)
    with (out/"v559_original_12_GCM_year_SSP_effects.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    styles={ (2040,"ssp245"):("o","2040 SSP245"),(2040,"ssp585"):("s","2040 SSP585"),
             (2050,"ssp245"):("^","2050 SSP245"),(2050,"ssp585"):("D","2050 SSP585")}
    colors={"AWI":"#3776A3","BCC":"#D77D35","CAMS":"#398A68"}
    summaries=[]
    for g in GCMS:
        group=[r for r in rows if r["gcm"]==g]
        item={"gcm":g,"correlated_year_SSP_cases":4}
        for metric,_,_ in FIELDS:
            vals=[r[KEY(metric)] for r in group]
            item[KEY(metric)+"_mean"]=float(mean(vals))
            item[KEY(metric)+"_min"]=min(vals)
            item[KEY(metric)+"_max"]=max(vals)
        summaries.append(item)
    with (out/"v559_three_independent_GCM_summaries.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    for metric,ylabel,filename in FIELDS:
        fig,ax=plt.subplots(figsize=(8.9,5.7))
        ax.axhline(0,color="0.35",linewidth=1)
        for i,g in enumerate(GCMS):
            part=[r for r in rows if r["gcm"]==g]
            vals=[r[KEY(metric)] for r in part]
            avg=mean(vals)
            ax.vlines(i,min(vals),max(vals),color=colors[g],linewidth=4,alpha=.40)
            ax.plot(i,avg,"_",markersize=25,color=colors[g],markeredgewidth=3,zorder=4)
            for j,r in enumerate(part):
                mark,label=styles[(r["year"],r["scenario"])]
                ax.scatter(i+(-.18,-.06,.06,.18)[j],r[KEY(metric)],
                           marker=mark,color=colors[g],s=58,edgecolors="white",linewidth=.5,
                           label=label if i==0 else None,zorder=5)
        ax.set_xticks(range(3),GCMS)
        ax.set_xlim(-.48,2.48)
        ax.set_ylabel(ylabel)
        ax.set_title(ylabel+"\nThree independent CMIP6 source-frozen members")
        ax.grid(axis="y",alpha=.18)
        ax.legend(frameon=False,ncol=2,fontsize=9,loc="best")
        fig.text(.025,.010,
          "Mean tick and case min–max bar within each GCM; 4 symbols = correlated conditions, NOT independent samples or 95% CIs.",
          fontsize=8)
        fig.tight_layout(rect=(0,.05,1,1))
        fig.savefig(out/filename,dpi=200,bbox_inches="tight")
        plt.close(fig)
    manifest={"status":STATUS,"verified_source_run":RUN,"independent_GCM_members":3,
       "correlated_model_year_SSP_cases":12,"original_source_seed_rows":84,
       "frozen_historical_checkpoints":54,
       "plots":[f[2] for f in FIELDS],"no_bootstrap_CIs_or_pvalues":True,
       "no_SSP_model_fitting":True,"matching_candidate_multiplicity_is_NOT_physical_fragmentation":True}
    (out/"v559_source_locked_figure_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    md=["# E1 v5.59 — Verified three GCM forecast temporal continuity figures","",
      "Source: https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46231434416",
      "Three independently simulated GCM members; four *correlated* year/SSP evaluations per member.",
      "Markers are four correlated year–SSP case effects and NOT independent samples; short horizontal tick is within-GCM mean, vertical line is descriptive min–max, never a CI.","",
      "| GCM | Strict qualifying forecast split excess (pp) | Within-true-event cold gap excess (pp) | True-hot-day forecast coverage difference (pp) |",
      "|---|---:|---:|---:|"]
    for r in summaries:
        def fmt(metric):return f"{r[KEY(metric)+'_mean']:.3f}"
        md.append(f"| {r['gcm']} | {fmt('physical_strict_split_fraction')} | {fmt('physical_internal_gap_fraction')} | {fmt('physical_forecast_hot_coverage_on_reference_episode_days')} |")
    md+=["","All three physical diagnostics have the same FNO1×−Persistence direction in all 12 correlated GCM–year–SSP cells (split>0, cold-gap>0, coverage<0).",
         "The fourth plot is deliberately labeled as **matching-only candidate multi-link**, not physical fragmentation; it reverses sign under ±1-day candidate tolerance in 10/12 cells.","",
         "Source-gated 84 original Persistence/FNO seed records, 54 Historical-only frozen checkpoints; no future SSP fitting. No p-values, pseudo-independent CI, observed temperature validation, tasmax or spatial heatwave objects.",""]
    (out/"E1_v559_manuscript_figures_and_caption.md").write_text("\n".join(md))
    return manifest

def main():
    p=argparse.ArgumentParser();p.add_argument("--source",required=True);p.add_argument("--output-dir",required=True)
    a=p.parse_args();out=make(json.loads(Path(a.source).read_text()),a.output_dir)
    print(json.dumps(out,indent=2))
if __name__=="__main__":main()
