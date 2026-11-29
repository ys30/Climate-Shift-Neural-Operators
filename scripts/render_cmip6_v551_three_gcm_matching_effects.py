"""E1 v5.51: source-locked, descriptive GCM-level manuscript effect-size panels.

Only v5.49 audited original frozen results; 3 independent GCMs.
No confidence intervals or p-values from correlated years, SSPs, pixels or seeds.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean
from scripts.audit_cmip6_v549_three_gcm_matching_robustness import POLICIES,SOURCES,YEARS,SCENARIOS,summarize_sign

STATUS="v551_three_GCM_policy_absolute_episode_effects"
EFFECTS=(
 ("persistence_minus_fno_1x_recall_pp","Persistence − FNO 1× episode Recall (pp)","fig_v551_recall_gap.png"),
 ("fno_4x_minus_1x_recall_pp","FNO 4× − FNO 1× episode Recall (pp)","fig_v551_tailweight_gain.png"),
 ("fno_1x_minus_persistence_fragmentation_pp","FNO 1× − Persistence candidate fragmentation (pp)","fig_v551_fragmentation.png"),
 ("fno_1x_minus_persistence_duration_bias_days","FNO 1× − Persistence conditional duration bias (days)","fig_v551_duration_gap.png"),
 ("fno_4x_minus_1x_duration_bias_days","FNO 4× − 1× conditional duration bias (days)","fig_v551_duration_tailweight.png"),
)
GCM=("AWI","BCC","CAMS")

def validate(d):
    if (d.get("status")!="v549_three_GCM_matching_robustness_original_frozen"
        or d.get("independent_GCM_members")!=3
        or d.get("correlated_GCM_year_SSP_cells")!=12
        or d.get("paired_policy_comparisons")!=36
        or d.get("original_seed_and_persistence_source_rows")!=84
        or d.get("original_Historical_frozen_checkpoints")!=54
        or d.get("original_episode_greedy_reference_reproduced_for_all_GCMs") is not True
        or d.get("no_SSP_refitting") is not True
        or d.get("source_runs")!={g:SOURCES[g][2] for g in SOURCES}
        or d.get("policies")!=list(POLICIES)):
        raise ValueError("Require successful and immutable three-GCM original-frozen v5.49 audit")
    rows=d.get("paired_36_policy_cells",[])
    expected={(g,y,s,p) for g in GCM for y in YEARS for s in SCENARIOS for p in POLICIES}
    if len(rows)!=36 or {(r["gcm"],r["year"],r["scenario"],r["policy"]) for r in rows}!=expected:
        raise ValueError("Original 36 correlated case-policy cells incomplete or duplicated")
    for r in rows:
        # Prevent a corrupted stored contrast from driving the graphic.
        direct=r["persistence_episode_recall"]
        one=r["fno_1x_episode_recall"];four=r["fno_4x_episode_recall"]
        for val in (direct,one,four):
            if val is not None and (not isinstance(val,(float,int)) or not math.isfinite(val) or not 0<=val<=1):
                raise ValueError("Invalid original episode Recall")
        for key,label,_ in EFFECTS:
            v=r.get(key)
            if v is not None and (not isinstance(v,(float,int)) or isinstance(v,bool) or not math.isfinite(v)):
                raise ValueError("Invalid case-level signed effect "+key)
        for key,calc in (("persistence_minus_fno_1x_recall_pp",None if direct is None or one is None else 100*(direct-one)),
                         ("fno_4x_minus_1x_recall_pp",None if four is None or one is None else 100*(four-one))):
            got=r[key]
            if (calc is None)!=(got is None) or calc is not None and not math.isclose(got,calc,abs_tol=1e-7):
                raise ValueError("Tampered source-verified Recall contrast")
        for seed_key in ("fno_1x_interior_matched_seeds_defined","fno_4x_interior_matched_seeds_defined"):
            if r[seed_key] not in (0,1,2,3):
                raise ValueError("Invalid original seed support")
    for p in POLICIES:
        subset=[r for r in rows if r["policy"]==p]
        for key,_,_ in EFFECTS:
            expected_sign=summarize_sign(subset,key)
            if expected_sign!=d.get("policy_direction_counts",{}).get(p,{}).get(key):
                raise ValueError("v5.49 original direction counts disagree with signed case values")
    return sorted(rows,key=lambda r:(GCM.index(r["gcm"]),r["year"],r["scenario"],POLICIES.index(r["policy"])))

def summarize(rows):
    result=[]
    for g in GCM:
        for p in POLICIES:
            part=[r for r in rows if r["gcm"]==g and r["policy"]==p]
            rec={"gcm":g,"policy":p,"correlated_year_SSP_cases":4}
            for key,_,_ in EFFECTS:
                vals=[r[key] for r in part if r[key] is not None]
                rec[key+"_mean_of_4_cases"]=float(mean(vals)) if vals else None
                rec[key+"_min_of_4_cases"]=min(vals) if vals else None
                rec[key+"_max_of_4_cases"]=max(vals) if vals else None
                rec[key+"_cases_defined"]=len(vals)
            result.append(rec)
    return result

def render(rows,source,output):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out=Path(output)
    if out.exists():raise FileExistsError("Refuse to overwrite manuscript evidence files")
    out.mkdir(parents=True)
    summaries=summarize(rows)
    with (out/"v551_36_original_matched_policy_cases.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    with (out/"v551_9_GCM_policy_absolute_effects.csv").open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(summaries[0]));w.writeheader();w.writerows(summaries)
    from matplotlib.lines import Line2D
    colors={"AWI":"#3274A1","BCC":"#DA7A34","CAMS":"#448D68"}
    figlist=[]
    for field,label,filename in EFFECTS:
        fig,ax=plt.subplots(figsize=(9.4,5.8))
        for g in GCM:
            s=[next(r for r in summaries if r["gcm"]==g and r["policy"]==p) for p in POLICIES]
            means=[v[field+"_mean_of_4_cases"] for v in s]
            lows=[v[field+"_min_of_4_cases"] for v in s]
            highs=[v[field+"_max_of_4_cases"] for v in s]
            x=[i+{"AWI":-0.10,"BCC":0.0,"CAMS":0.10}[g] for i in range(3)]
            for i,(m,lo,hi) in enumerate(zip(means,lows,highs)):
                if m is None:continue
                ax.plot([x[i],x[i]],[lo,hi],color=colors[g],alpha=.5,lw=3)
                ax.scatter(x[i],m,color=colors[g],s=65,zorder=3)
            ax.plot(x,means,color=colors[g],lw=1.4,alpha=.65,label=g)
        ax.axhline(0,color="#444444",lw=1)
        ax.set_xticks(range(3),("Greedy overlap","Optimal overlap","Optimal ±1-day candidates"))
        ax.set_ylabel(label)
        ax.set_title(label+"\nGCM-wise means of four correlated year–SSP cases")
        ax.grid(axis="y",alpha=.2)
        ax.legend(ncol=3,frameon=False)
        fig.text(.02,.012,"Markers: within-GCM 4-case descriptive mean; vertical bars: min–max, NOT confidence intervals. Three independent GCMs.",fontsize=8)
        fig.tight_layout(rect=(0,.055,1,1))
        fig.savefig(out/filename,dpi=180,bbox_inches="tight")
        plt.close(fig)
        figlist.append(filename)
    result={"status":STATUS,"independent_GCM_members":3,
            "correlated_scenario_cases":12,"matching_policy_cases":36,
            "original_frozen_checkpoints":54,"original_source_run":46209148067,
            "figures":figlist,"GCM_policy_summary_rows":9,
            "fragmentation_candidate_definition_changes_under_shift1":True,
            "no_inferential_CI_or_p_values":True}
    (out/"v551_effect_size_manifest.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    lines=["# E1 v5.51 — Source-locked GCM-level episode effects","",
     "Figures and the 9-row GCM-policy summary use **descriptive means of four correlated year–SSP conditions within each one of three independently simulated GCM members**. Each plotted vertical interval is the case minimum–maximum, **not a confidence interval**. The 36 individual paired rows remain available unchanged.","",
     "| Model | Policy | Recall advantage (pp), descriptive 4-case mean | FNO 4× Recall gain (pp) | Standard FNO fragmentation excess (pp) | Standard FNO conditional duration difference (days) |",
     "|---|---|---:|---:|---:|---:|"]
    for r in summaries:
        def fmt(k):
            v=r[k+"_mean_of_4_cases"]
            return f"{v:.3f}" if v is not None else "NA"
        lines.append(f"| {r['gcm']} | {r['policy']} | {fmt('persistence_minus_fno_1x_recall_pp')} | {fmt('fno_4x_minus_1x_recall_pp')} | {fmt('fno_1x_minus_persistence_fragmentation_pp')} | {fmt('fno_1x_minus_persistence_duration_bias_days')} |")
    lines+=["",
      "## Interpretation guardrails","",
      "- Recall advantage and 4× hot-tail Recall improvement persist under all three event-matching conventions across all 12 correlated cases.",
      "- Strict fragmentation excess is not a matching-invariant property: ±1 day changes candidate-edge multiplicity, not the actual physical predicted episodes. It is not evidence of a causal architecture effect.",
      "- Conditional duration bias is calculated only on uncensored one-to-one matched events, not fully missed or window-edge events. A negative *difference* need not mean the FNO absolute duration bias itself is negative.",
      "- The min–max bars are across 2040/2050 and SSP245/585 *within a GCM*. Do not treat the 36 rows, 84 seeded outcomes, pixel observations or days as independent replications. Only 3 GCM members are independent.","",
      "Full provenance: https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46209148067",""]
    (out/"E1_v551_manuscript_effect_sizes.md").write_text("\n".join(lines))
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True);p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    original=json.loads(Path(args.input).read_text())
    rows=validate(original)
    print(json.dumps(render(rows,original,args.output_dir),indent=2))
if __name__=="__main__":main()
