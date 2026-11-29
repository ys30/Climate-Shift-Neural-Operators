"""E1 v5.67 — true frozen event-day TPR/FPR operating point shift figures.

Immutable source: successful original v5.65 84 per-seed area-weighted
confusion matrix audit. Only 3 independent GCMs; 12 repeated scenario
points are correlated and no error bars are statistical intervals.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean

STATUS="v567_three_GCM_source_frozen_TPR_FPR_operating_shift_figures"
PARENT="v565_three_GCM_frozen_event_day_weighted_confusion_FPR"
RUN=46237399588
GCM=("AWI","BCC","CAMS")
CONDS=((2040,"ssp245"),(2040,"ssp585"),(2050,"ssp245"),(2050,"ssp585"))

def verified(d):
    if (d.get("status")!=PARENT or d.get("independent_GCM_count")!=3
        or d.get("correlated_GCM_year_SSP_cases")!=12 or d.get("source_frozen_model_seed_rows")!=84
        or d.get("original_historical_only_checkpoint_count")!=54
        or d.get("all_source_predicted_event_day_weights_reproduced") is not True
        or d.get("no_future_SSP_fitting") is not True
        or d.get("original_duration_source_runs")!={"AWI":46109631398,
           "BCC":46117110466,"CAMS":46117486346}
        or d.get("original_matching_source_runs")!={"AWI":46176510328,
           "BCC":46179190363,"CAMS":46208969647}):
        raise ValueError("Require original exact successful three-GCM v5.65 FPR audit")
    rows=d.get("case_results",[])
    expected={(g,y,s) for g in GCM for y,s in CONDS}
    if len(rows)!=12 or {(r["gcm"],r["year"],r["scenario"]) for r in rows}!=expected:
        raise ValueError("Original source 12 GCM×year×SSP cases missing or duplicated")
    for r in rows:
        for k in ("true_positive_rate","false_positive_rate","precision",
                  "predicted_positive_prevalence"):
            a=r.get("fno_1x_"+k);b=r.get("fno_4x_"+k)
            diff=r.get("fno_4x_minus_1x_"+k+"_pp")
            if any(v is None or not math.isfinite(v) or not isinstance(v,(int,float))
                   for v in (a,b,diff)) or not 0<=a<=1 or not 0<=b<=1:
                raise ValueError("Original raw operating-point measure invalid: "+k)
            if not math.isclose(100*(b-a),diff,rel_tol=0,abs_tol=1e-7):
                raise ValueError("Original signed operating-point delta changed")
        for w in (1,4):
            for k in ("TP_area","FP_area","FN_area","TN_area"):
                if r[f"fno_{w}x_{k}"]< -1e-7:
                    raise ValueError("Original negative confusion count")
            fp=r[f"fno_{w}x_FP_area"]
            tn=r[f"fno_{w}x_TN_area"]
            if not math.isclose(r[f"fno_{w}x_false_positive_rate"],fp/(fp+tn),rel_tol=0,abs_tol=1e-9):
                raise ValueError("FPR failed independent original FP/(FP+TN) check")
    return sorted(rows,key=lambda r:(GCM.index(r["gcm"]),CONDS.index((r["year"],r["scenario"]))))

def render(d,outdir):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    original=verified(d)
    out=Path(outdir)
    if out.exists():raise FileExistsError("Refuse to overwrite verified source operating point figures")
    out.mkdir(parents=True)
    colors={"AWI":"#367BA8","BCC":"#DF8538","CAMS":"#3B9778"}
    markers={CONDS[0]:"o",CONDS[1]:"s",CONDS[2]:"^",CONDS[3]:"D"}
    fig,ax=plt.subplots(figsize=(9,6.5))
    for g in GCM:
        for r in [z for z in original if z["gcm"]==g]:
            a=(100*r["fno_1x_false_positive_rate"],100*r["fno_1x_true_positive_rate"])
            b=(100*r["fno_4x_false_positive_rate"],100*r["fno_4x_true_positive_rate"])
            ax.annotate("",xy=b,xytext=a,
                        arrowprops={"arrowstyle":"->","color":colors[g],"lw":1.45,"alpha":.72})
            mark=markers[(r["year"],r["scenario"])]
            ax.scatter(*a,s=45,marker=mark,facecolors="none",edgecolors=colors[g],linewidth=1.5,zorder=3)
            ax.scatter(*b,s=60,marker=mark,color=colors[g],edgecolors="white",linewidth=.4,zorder=4)
    for g in GCM:
        ax.plot([],[],color=colors[g],marker="o",label=g,lw=1.5)
    ax.plot([],[],marker="o",color="0.2",lw=0,markersize=7,
            markerfacecolor="none",label="1× (outline)")
    ax.plot([],[],marker="o",color="0.2",lw=0,markersize=7,
            label="4× (filled)")
    ax.set_xlabel("Original qualified three-day event false-positive rate (%)")
    ax.set_ylabel("Original qualified three-day event-day Recall / TPR (%)")
    ax.set_title("Frozen FNO 1× to 4× detection / false-alarm operating-point shift")
    ax.grid(alpha=.15)
    ax.legend(frameon=False,ncol=2,fontsize=9)
    fig.text(.03,.015,"Each arrow = one correlated year–SSP condition; 3 GCMs independent. No statistical confidence intervals.",fontsize=8)
    fig.tight_layout(rect=(0,.05,1,1))
    p1="fig_v567_original_event_day_TPR_FPR_operating_shift.png"
    fig.savefig(out/p1,dpi=200,bbox_inches="tight");plt.close(fig)

    fig,ax=plt.subplots(figsize=(8,6))
    for g in GCM:
        rows=[r for r in original if r["gcm"]==g]
        for r in rows:
            ax.scatter(r["fno_4x_minus_1x_false_positive_rate_pp"],
                       r["fno_4x_minus_1x_true_positive_rate_pp"],
                       marker=markers[(r["year"],r["scenario"])],color=colors[g],
                       s=72,alpha=.78,edgecolors="white",linewidth=.6)
        ax.scatter(mean(r["fno_4x_minus_1x_false_positive_rate_pp"] for r in rows),
                   mean(r["fno_4x_minus_1x_true_positive_rate_pp"] for r in rows),
                   color=colors[g],marker="X",s=165,edgecolors="black",linewidth=.5,zorder=5,label=g+" mean")
    ax.axhline(0,color="0.35",lw=1);ax.axvline(0,color="0.35",lw=1)
    ax.set_xlabel("4×−1× false-positive rate change (percentage points)")
    ax.set_ylabel("4×−1× qualified event-day Recall change (percentage points)")
    ax.set_title("Detection gain versus extra false-positive rate\nIndependent GCMs with four correlated conditions each")
    ax.grid(alpha=.15)
    ax.legend(frameon=False)
    fig.text(.03,.01,"Large X = within-GCM descriptive 4-condition mean; smaller markers = correlated conditions, not n=12 independent models.",fontsize=8)
    fig.tight_layout(rect=(0,.05,1,1))
    p2="fig_v567_FPR_cost_vs_Recall_gain.png"
    fig.savefig(out/p2,dpi=200,bbox_inches="tight");plt.close(fig)
    with (out/"v567_12_original_3day_TPR_FPR_operating_pairs.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(original[0]));w.writeheader();w.writerows(original)
    manifest={"status":STATUS,"original_source_FPR_audit_run":RUN,"independent_GCMs":3,
       "correlated_GCM_year_SSP_cases":12,"original_confusion_source_rows":84,
       "original_Historical_only_checkpoints":54,
       "figures":[p1,p2],"no_new_SSP_fitting":True,
       "no_CI_or_pvalue_from_correlated_cases":True,
       "original_weighted_denominator_FPR_not_1_minus_Precision":True}
    (out/"v567_source_frozen_plot_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    means=[]
    for g in GCM:
        rows=[r for r in original if r["gcm"]==g]
        means.append({"gcm":g,"correlated_conditions":4,
            "recall_gain_pp":mean(r["fno_4x_minus_1x_true_positive_rate_pp"] for r in rows),
            "false_positive_rate_cost_pp":mean(r["fno_4x_minus_1x_false_positive_rate_pp"] for r in rows),
            "precision_change_pp":mean(r["fno_4x_minus_1x_precision_pp"] for r in rows)})
    md=["# E1 v5.67 — Original source-frozen detection / false-alarm tradeoff figures","",
        "Source: https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46237399588",
        "FPR is original cosine-latitude weighted FP/(FP+TN) for the **native 91-day three-day-qualified event mask**, not 1−Precision.","",
        "| GCM | FNO4×−1× event-day Recall (pp) | FPR (pp) | Precision (pp) |",
        "|---|---:|---:|---:|"]
    for r in means:
        md.append(f"| {r['gcm']} | {r['recall_gain_pp']:+.3f} | {r['false_positive_rate_cost_pp']:+.3f} | {r['precision_change_pp']:+.3f} |")
    md+=["","Figure 1 displays two original frozen operating points per correlated year–SSP case (1× outline and 4× filled) connected by arrows; Figure 2 directly compares gain in event-day Recall with extra FPR. Markers are four *correlated* evaluations per independent GCM; means are descriptive, without CI, hypothesis test, independence of seeds or operational observed-weather interpretation.",""]
    (out/"E1_v567_operating_point_figure_captions.md").write_text("\n".join(md))
    print(json.dumps({"status":STATUS,"means":means,"figures":manifest["figures"]},indent=2))
    return manifest

def main():
    p=argparse.ArgumentParser();p.add_argument("--source",required=True);p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    render(json.loads(Path(a.source).read_text()),a.output_dir)
if __name__=="__main__":main()
