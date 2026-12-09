"""v6.48 publication figure bundle from original audited v6.47 Historical source.

Only pre-existing authenticated archive (no TAS, model inference, 1970s,
future SSP). Fixed styles are not part of the science; curves show separately
each GCM and fixed seed/epoch arm rather than pooling them as independent runs.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from scripts.audit_cmip6_v647_conditional_bias import (
    STATUS as V647_STATUS,GCMS,SEEDS,EPOCHS
)
STATUS="v648_VERIFIED_HISTORICAL_CONDITIONAL_BIAS_FIGURES_NONPROSPECTIVE"
LEADS=(1,2,3,4,5)
BINS=(0,1,2,3)

def audit(d):
    if (d.get("status")!=V647_STATUS or d.get("original_600_source_lead_rows_validated") is not True
        or d.get("bootstrap_reps")!=10000
        or d.get("paired_resampling_by_whole_calendar_year_and_GCM") is not True
        or d.get("source_Historical_previously_inspected_not_blind") is not True
        or d.get("future_SSP_TAS_chunks_read")!=0
        or d.get("no_1970s_Historical_TAS_read") is not True
        or d.get("new_inference") is not False
        or d.get("causal_forecast_smoothing_claim") is not False
        or len(d.get("per_arm_conditioned_event_error",[]))!=48
        or len(d.get("per_lead_conditioned_event_error",[]))!=240
        or len(d.get("per_intensity_conditioned_error",[]))!=192):
        raise ValueError("Original authenticated v6.47 conditional event source not intact")
    expected={(g,s,e) for g in GCMS for s in SEEDS for e in EPOCHS}
    arm={};lead={};margin={}
    for x in d["per_arm_conditioned_event_error"]:
        key=(x["GCM"],x["seed"],x["epochs"],x["stratum"])
        if key in arm:raise ValueError("Duplicate v647 arm")
        arm[key]=x
    for x in d["per_lead_conditioned_event_error"]:
        key=(x["GCM"],x["seed"],x["epochs"],x["lead"],x["stratum"])
        if key in lead:raise ValueError("Duplicate v647 lead stratum")
        lead[key]=x
    for x in d["per_intensity_conditioned_error"]:
        key=(x["GCM"],x["seed"],x["epochs"],x["margin_bin"],x["conditional"])
        if key in margin:raise ValueError("Duplicate v647 intensity")
        margin[key]=x
    if set(arm)!={(g,s,e,k) for g,s,e in expected for k in ("event","FN","FN_below","FN_run_break")}:
        raise ValueError("Incomplete v647 arm strata")
    if set(lead)!={(g,s,e,str(l),k) for g,s,e in expected for l in LEADS for k in ("event","FN","FN_below","FN_run_break")}:
        raise ValueError("Incomplete v647 lead strata")
    if set(margin)!={(g,s,e,b,k) for g,s,e in expected for b in BINS
       for k in ("event_FNO_error_sum_K","event_FNO_margin_sum_K",
                 "event_Persistence_error_sum_K","FN_FNO_margin_sum_K")}:
        raise ValueError("Incomplete v647 temperature intensity strata")
    for g,s,e in expected:
        r=arm[(g,s,e,"event")]
        if r["qualified_event_unit_count"]<=0:raise ValueError("Undefined original event cohort")
        for metric in ("FNO_error_mean_K","Persistence_error_mean_K",
                       "FNO_margin_mean_K","true_margin_mean_K"):
            if r.get(metric) is None or not np.isfinite(r[metric]):
                raise ValueError("Nonfinite event source statistic")
    for key,x in lead.items():
        if x["qualified_event_unit_count"]<0:raise ValueError("Negative original lead denominator")
        if key[-1]=="event" and not x["qualified_event_unit_count"]:
            raise ValueError("Undefined original event-positive lead")
    return arm,lead,margin

def build(raw,out):
    source=json.loads(raw)
    arm,lead,margin=audit(source)
    out=Path(out)
    if out.exists():raise FileExistsError("No overwriting original figure artifacts")
    out.mkdir(parents=True)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    # Figure 2: signed temperature errors on true event days by horizon.
    fig,axs=plt.subplots(1,2,figsize=(12.2,4.4),sharey=True)
    for i,g in enumerate(GCMS):
        ax=axs[i]
        for seed in SEEDS:
            for epoch in EPOCHS:
                z=[lead[(g,seed,epoch,str(l),"event")] for l in LEADS]
                ax.plot(LEADS,[x["FNO_error_mean_K"] for x in z],
                        marker="o" if epoch==2 else "s",markersize=3,linewidth=1.25,
                        alpha=.80,label=f"FNO seed {seed}, {epoch} epochs")
        p=[lead[(g,11,2,str(l),"event")]["Persistence_error_mean_K"] for l in LEADS]
        for seed in SEEDS:
            for epoch in EPOCHS:
                alt=[lead[(g,seed,epoch,str(l),"event")]["Persistence_error_mean_K"] for l in LEADS]
                if max(abs(x-y) for x,y in zip(p,alt))>1e-8:
                    raise ValueError("Same source cohort Persistence changes across fixed arms")
        ax.plot(LEADS,p,color="black",linestyle="--",linewidth=2.2,label="Persistence (same truth)")
        ax.set_title(g);ax.set_xticks(LEADS)
        ax.set_xlabel("Forecast lead (days)")
        ax.axhline(0,color="gray",linewidth=.6)
        ax.grid(alpha=.17)
        if i==0:ax.set_ylabel("Bias on truth-qualified event days (K)")
    axs[1].legend(fontsize=7,loc="lower left",ncol=2)
    fig.suptitle("Historical 2005–2014: conditional temperature bias (exploratory)")
    fig.tight_layout()
    fig.savefig(out/"Fig2_event_day_bias_by_forecast_lead.png",dpi=180,bbox_inches="tight")
    fig.savefig(out/"Fig2_event_day_bias_by_forecast_lead.svg",bbox_inches="tight")
    plt.close(fig)

    # Figure 3: intensity-resolved conditional bias, six fixed configurations as lines.
    fig,axs=plt.subplots(1,2,figsize=(12.2,4.4),sharey=True)
    names=["0–0.5","0.5–1","1–2","≥2"]
    for i,g in enumerate(GCMS):
        ax=axs[i]
        for seed in SEEDS:
            for epoch in EPOCHS:
                rr=[margin[(g,seed,epoch,b,"event_FNO_error_sum_K")] for b in BINS]
                vals=[q["conditional_mean_K"] for q in rr]
                if any(x is None or not np.isfinite(x) for x in vals):
                    raise ValueError("No original event cases in a plotted P95 margin bin")
                ax.plot(range(4),vals,marker="o" if epoch==2 else "s",
                        markersize=3,linewidth=1.25,alpha=.80,
                        label=f"FNO seed {seed}, {epoch} epochs")
        p=[margin[(g,11,2,b,"event_Persistence_error_sum_K")]["conditional_mean_K"] for b in BINS]
        ax.plot(range(4),p,color="black",linestyle="--",linewidth=2.2,label="Persistence (same truth)")
        ax.axhline(0,color="gray",linewidth=.6);ax.grid(alpha=.17)
        ax.set_title(g);ax.set_xticks(range(4),names);ax.set_xlabel("Observed temperature above monthly P95 (K)")
        if i==0:ax.set_ylabel("Bias on truth-qualified event days (K)")
    axs[1].legend(fontsize=7,loc="lower left",ncol=2)
    fig.suptitle("Historical 2005–2014: event-day bias by observed heat intensity")
    fig.tight_layout()
    fig.savefig(out/"Fig3_event_day_bias_by_P95_intensity.png",dpi=180,bbox_inches="tight")
    fig.savefig(out/"Fig3_event_day_bias_by_P95_intensity.svg",bbox_inches="tight")
    plt.close(fig)
    summary=[]
    for g in GCMS:
        for l in LEADS:
            q=[lead[(g,s,e,str(l),"event")] for s in SEEDS for e in EPOCHS]
            diff=[x["FNO_error_mean_K"]-x["Persistence_error_mean_K"] for x in q]
            summary.append({"GCM":g,"lead":l,
              "FNO_bias_min_K":min(x["FNO_error_mean_K"] for x in q),
              "FNO_bias_max_K":max(x["FNO_error_mean_K"] for x in q),
              "same_source_Persistence_bias_K":q[0]["Persistence_error_mean_K"],
              "FNO_minus_Persistence_conditional_bias_min_K":min(diff),
              "FNO_minus_Persistence_conditional_bias_max_K":max(diff),
              "all_six_FNO_more_negative_than_Persistence":all(x<0 for x in diff)})
    report={"status":STATUS,
      "original_v647_authenticated_summary_sha256":hashlib.sha256(raw).hexdigest(),
      "original_v647_raw_TAS_read":False,"historical_1970s_TAS_read":False,
      "future_SSP_TAS_read":False,"previously_inspected_2005_2014_not_blind":True,
      "six_fixed_model_arms_not_independent_GCM_realizations":True,
      "one_year_bootstrap_intervals_descriptive":True,
      "conditional_event_bias_not_causal_model_mechanism":True,
      "lead_result_rows":summary,
      "figures":["Fig2_event_day_bias_by_forecast_lead.png","Fig3_event_day_bias_by_P95_intensity.png"]}
    (out/"v648_source_verified_figure_manifest.json").write_text(json.dumps(report,indent=2)+"\n")
    with (out/"v648_10lead_conditional_bias_ranges.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
    print(STATUS,report["original_v647_authenticated_summary_sha256"])
    for x in summary:
        print("LEAD",x["GCM"],x["lead"],"bias_FNO_range",x["FNO_bias_min_K"],x["FNO_bias_max_K"],
              "Persistence",x["same_source_Persistence_bias_K"],
              "all_six_FNO_more_negative",x["all_six_FNO_more_negative_than_Persistence"])
    return report

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v647-summary",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    args=p.parse_args()
    build(args.v647_summary.read_bytes(),args.output_dir)
if __name__=="__main__":main()
