"""E1 v5.44: source-locked manuscript panels for matched-pixel heat episodes.

Consumes verified v5.43 only. Never use original independent pixel/seed
observations as independent climate models. Plot each of the 12 correlated
GCM-year-SSP cells with explicit nulls, and retain all exceptions.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path

STATUS="v544_three_GCM_episodes_manuscript_figures"
FIELDS=(
 ("persistence_minus_fno_1x_episode_recall_pp",
  "Persistence minus standard FNO episode Recall (pp)","fig_v544_episode_recall_gap.png"),
 ("fno_4x_minus_1x_episode_recall_pp",
  "4× minus 1× FNO episode Recall (pp)","fig_v544_episode_hotweight_gain.png"),
 ("fno_1x_minus_persistence_fragmentation_pp",
  "Standard FNO minus Persistence fragmentation (pp)","fig_v544_episode_fragmentation.png"),
 ("fno_1x_minus_persistence_duration_bias_days",
  "Standard FNO minus Persistence matched duration bias (days)","fig_v544_episode_duration_bias.png"),
)
GCMS=("AWI","BCC","CAMS")
YEARS=(2040,2050)
SSPS=("ssp245","ssp585")
COLORS={"AWI":"#3F78A6","BCC":"#BB7342","CAMS":"#418C74"}

def validate(source):
    if (source.get("status")!="v543_three_GCM_two_year_frozen_native_episode_audit"
        or source.get("independent_GCM_count")!=3
        or source.get("GCM_year_SSP_cells")!=12
        or source.get("original_seed_and_persistence_episode_rows")!=84
        or source.get("original_historical_frozen_checkpoints")!=54
        or source.get("original_three_day_event_day_metrics_reproduced_for_all_GCMs") is not True
        or source.get("future_SSP_used_for_training") is not False):
        raise ValueError("v5.43 original GCM frozen evidence gate missing")
    rows=source.get("paired_12_GCM_year_SSP_episode_findings",[])
    expected={(g,y,s) for g in GCMS for y in YEARS for s in SSPS}
    if len(rows)!=12 or {(r["gcm"],r["year"],r["scenario"]) for r in rows}!=expected:
        raise ValueError("Missing/duplicated GCM year SSP cells")
    for r in rows:
        for key,_,_ in FIELDS:
            v=r.get(key)
            if v is not None and (isinstance(v,bool) or not isinstance(v,(int,float)) or not math.isfinite(v)):
                raise ValueError("Nonfinite source episode contrast "+key)
        for field in ("episode_recall","fragmentation_rate",
                      "mean_matched_interior_duration_bias_days"):
            p=r["persistence_"+field];f=r["fno_1x_"+field]
            key=("persistence_minus_fno_1x_episode_recall_pp" if field=="episode_recall" else
                 "fno_1x_minus_persistence_fragmentation_pp" if field=="fragmentation_rate" else
                 "fno_1x_minus_persistence_duration_bias_days")
            expected_value=(None if p is None or f is None else
                (100*(p-f) if field=="episode_recall" else
                 100*(f-p) if field=="fragmentation_rate" else f-p))
            actual=r[key]
            if (expected_value is None)!=(actual is None) or expected_value is not None and not math.isclose(
                expected_value,actual,abs_tol=1e-7,rel_tol=0):
                raise ValueError("Source episode contrast disagrees with arm means "+field)
        f1=r["fno_1x_episode_recall"];f4=r["fno_4x_episode_recall"]
        expected_gain=None if f1 is None or f4 is None else 100*(f4-f1)
        got=r["fno_4x_minus_1x_episode_recall_pp"]
        if (expected_gain is None)!=(got is None) or expected_gain is not None and not math.isclose(
            expected_gain,got,abs_tol=1e-7,rel_tol=0):
            raise ValueError("Source 4x event episode Recall gain changed")
    for key,_,_ in FIELDS:
        summary={
            "defined":sum(r[key] is not None for r in rows),
            "positive":sum(r[key] is not None and r[key]>1e-9 for r in rows),
            "negative":sum(r[key] is not None and r[key]<-1e-9 for r in rows),
            "equal":sum(r[key] is not None and abs(r[key])<=1e-9 for r in rows),
            "undefined":sum(r[key] is None for r in rows),
        }
        source_name=next((name for name,metric in {
            "persistence_recall_advantage":FIELDS[0][0],
            "fno_4x_recall_gain":FIELDS[1][0],
            "fno_1x_fragmentation_increase_vs_persistence":FIELDS[2][0],
            "fno_1x_duration_bias_change_vs_persistence":FIELDS[3][0],
            }.items() if metric==key),None)
        old=source.get("direction_counts",{}).get(source_name)
        if old is None or any(summary[k]!=old[k] for k in summary):
            raise ValueError("Original episode direction counts do not match source rows")
    return sorted(rows,key=lambda r:(GCMS.index(r["gcm"]),r["year"],r["scenario"]))

def render(rows,source,out):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    out=Path(out)
    if out.exists():raise FileExistsError("Do not overwrite manuscript figures")
    out.mkdir(parents=True)
    count={}
    for key,label,name in FIELDS:
        fig,ax=plt.subplots(figsize=(10,5.6))
        series=[]
        for g in GCMS:
            for year in YEARS:
                r=[next(x for x in rows if (x["gcm"],x["year"],x["scenario"])==(g,year,ssp))
                   for ssp in SSPS]
                y=[x[key] if x[key] is not None else float("nan") for x in r]
                ax.plot((0,1),y,color=COLORS[g],linestyle="-" if year==2040 else "--",
                        marker="o",markersize=6,label=f"{g} {year}")
                series.extend(y)
        ax.axhline(0,color="#555555",linewidth=0.8)
        ax.set_xticks((0,1),("SSP245","SSP585"))
        ax.set_ylabel(label)
        ax.set_title(label+"\nPaired native GCM-year SSP episode outcomes")
        ax.grid(alpha=0.15)
        ax.legend(frameon=False,ncol=3,fontsize=8)
        fig.text(.01,.01,"3 independent GCM members; two years and two SSPs correlated within each GCM. Episode durations conditional on fully interior matched runs.",fontsize=7.5)
        fig.tight_layout(rect=(0,.045,1,1))
        fig.savefig(out/name,dpi=190,bbox_inches="tight")
        plt.close(fig)
        count[key]={"positive":sum(r[key] is not None and r[key]>1e-9 for r in rows),
                    "negative":sum(r[key] is not None and r[key]<-1e-9 for r in rows),
                    "equal":sum(r[key] is not None and abs(r[key])<=1e-9 for r in rows),
                    "undefined":sum(r[key] is None for r in rows)}
    with (out/"table_v544_12_GCM_episode_paired_cases.csv").open("w",newline="",encoding="utf-8") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    result={"status":STATUS,"independent_GCM_count":3,
            "correlated_GCM_year_SSP_cells":12,"original_source_rows":84,
            "original_frozen_checkpoints":54,"direction_counts":count,
            "not_derived_from_spatial_or_seed_independence":True}
    (out/"v544_episode_figure_summary.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    lines=["# E1 v5.44 — Three-GCM matched-episode manuscript results","",
      "Four figure panels and full 12-cell CSV generated solely from successful v5.43 archived results. Event-*episode* metrics concern maximal ≥3-day same-grid-cell native daily mean TAS runs above the Historical local monthly P95, with exact one-to-one positive-overlap matching. These are not tracked spatial heatwave objects.","",
      "| Metric | Positive | Negative | Equal | Undefined |",
      "|---|---:|---:|---:|---:|"]
    for key,_,_ in FIELDS:
        r=count[key]
        lines.append(f"| {key} | {r['positive']} | {r['negative']} | {r['equal']} | {r['undefined']} |")
    lines+=["","**Interpretation warning:** The episode Recall gap and fragmentation are distinct from event-day Recall. The duration bias is computed only for matched, interior, uncensored forecast/target episode pairs, and excludes all completely missed episodes; its sign does not establish total missed-event durations. No inference based on treating 12 scenarios, 84 seeds/rows or native pixel observations as independent GCMs. Only three GCM members are independent; two years and two SSPs remain correlated within each.","",
      "Source: https://github.com/ys30/Climate-Shift-Neural-Operators/actions/runs/46169623862",""]
    (out/"E1_v544_matched_episode_manuscript_results.md").write_text("\n".join(lines))
    return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--input",required=True);p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    source=json.loads(Path(a.input).read_text())
    rows=validate(source)
    print(json.dumps(render(rows,source,a.output_dir),indent=2))
if __name__=="__main__":main()
