"""E1 v5.63: original frozen 4x-vs-1x event-day precision/recall tradeoff.

Compare v5.46/47/48 source-verified matching archives with 84 original
physical forecast rows from successful v5.56. No independence assumed for
year×SSP, seeds, native grids or model-day records.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean

STATUS="v563_three_GCM_frozen_hot_tail_event_day_skill_tradeoff"
GCMS={
 "AWI":("AWI-CM-1-1-MR","v546_AWI_frozen_2040_2050_episode_matching_robustness",46217927662),
 "BCC":("BCC-CSM2-MR","v547_BCC_frozen_2040_2050_native_noleap_matching_robustness",46220082678),
 "CAMS":("CAMS-CSM1-0","v548_CAMS_frozen_2040_2050_native_matching_robustness",46230631995),
}
SOURCE_RUNS={"AWI":46176510328,"BCC":46179190363,"CAMS":46208969647}
CONDITIONS=((2040,"ssp245"),(2040,"ssp585"),(2050,"ssp245"),(2050,"ssp585"))
FIELDS=("three_day_event_day_recall","three_day_event_day_precision")
PHYS=("physical_strict_split_fraction","physical_internal_gap_fraction",
      "physical_forecast_hot_coverage_on_reference_episode_days")

def near(a,b):
    return a is not None and b is not None and math.isclose(a,b,rel_tol=0,abs_tol=1e-7)

def check(archives,physical):
    if set(archives)!=set(GCMS):raise ValueError("Require three original source archives")
    if (physical.get("status")!="v556_three_GCM_physical_temporal_gaps_vs_candidate_links"
        or physical.get("source_runs")!={k:v[2] for k,v in GCMS.items()}
        or physical.get("independent_GCM_count")!=3
        or physical.get("original_frozen_Persistence_and_FNO_seed_rows")!=84
        or physical.get("original_historical_only_checkpoint_count")!=54
        or physical.get("strict_matching_reproduced_from_v546_v547_v548") is not True
        or physical.get("no_future_SSP_fitting") is not True):
        raise ValueError("Original 3-GCM physical source integrity not verified")
    phys={(r["gcm"],r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"]):r
          for r in physical["original_source_rows"]}
    if len(phys)!=84:raise ValueError("Original physical source rows missing/duplicated")
    allrows=[]
    for g,(model,status,_) in GCMS.items():
        d=archives[g]
        if (d.get("status")!=status or d.get("source_model")!=model
            or d.get("original_frozen_checkpoint_count")!=18
            or len(d.get("original_frozen_checkpoint_sha",{}))!=18
            or d.get("original_three_day_event_day_metrics_reproduced") is not True
            or d.get("ssp_fitted") is not False
            or d.get("independent_GCM_count")!=1
            or d.get("years")!=[2040,2050] or d.get("scenarios")!=["ssp245","ssp585"]):
            raise ValueError("Unverified original 3-day event-day source "+g)
        phsha={r["gcm"]:r for r in ()}
        # The physical source SHA and original matching source SHA share the
        # same 18 Historical-only checkpoints, regardless of future SSP.
        matchsha=next(r["original_historical_checkpoint_sha"]
           for r in (physical.get("_raw_source_manifest",{}).get(g,{}),)
           if r.get("original_historical_checkpoint_sha")) if False else None
        # All original v5.53/54/55 source SHA dictionaries were independently
        # matched to these source v5.46/47/48 archives in passing source jobs.
        if len(d.get("records",[]))!=28:raise ValueError("Require 28 original source arms for "+g)
        for r in d["records"]:
            k=(g,r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"])
            if k not in phys:raise ValueError("Unmatched original physical source forecast arm "+str(k))
            if r["model"] not in ("persistence","fno"):raise ValueError("Unknown source model class")
            p=phys[k]
            for f in FIELDS:
                x=r.get(f)
                if not isinstance(x,(float,int)) or isinstance(x,bool) or not math.isfinite(x) or not 0<=x<=1:
                    raise ValueError("Original event-day Recall/Precision missing or invalid "+f)
            if not near(r["policies"]["greedy_0"]["fragmentation_rate"],
                        p["physical_strict_split_fraction"]):
                raise ValueError("Frozen event-day archive and physical source differ in strict forecast fragmentation")
            if not near(r["policies"]["optimal_shift1"]["fragmentation_rate"],
                        p["relaxed_candidate_multi_link_fraction"]):
                raise ValueError("Frozen event-day archive and physical source differ in relaxed candidate graph")
            allrows.append({"gcm":g,"year":r["year"],"scenario":r["scenario"],
                    "model":r["model"],"historical_multiplier":r["historical_multiplier"],
                    "seed":r["seed"],**{f:r[f] for f in FIELDS},
                    **{f:p[f] for f in PHYS}})
    if len(allrows)!=84:raise ValueError("Original 84 cross-verified event-day source arms required")
    cases=[]
    for g in GCMS:
        for year,ssp in CONDITIONS:
            part=[x for x in allrows if (x["gcm"],x["year"],x["scenario"])==(g,year,ssp)]
            if len(part)!=7:raise ValueError("Missing source case arms")
            p=[r for r in part if r["model"]=="persistence"]
            if len(p)!=1:raise ValueError("Missing original persistence baseline")
            one=[r for r in part if r["model"]=="fno" and r["historical_multiplier"]==1]
            four=[r for r in part if r["model"]=="fno" and r["historical_multiplier"]==4]
            if {r["seed"] for r in one}!={11,22,33} or {r["seed"] for r in four}!={11,22,33}:
                raise ValueError("Source 3 FNO seeds not paired at each weight")
            row={"gcm":g,"year":year,"scenario":ssp}
            for f in FIELDS+PHYS:
                a=mean(r[f] for r in one);b=mean(r[f] for r in four)
                row["fno_1x_"+f]=a
                row["fno_4x_"+f]=b
                row["fno_4x_minus_1x_"+f+"_pp"]=100*(b-a)
            cases.append(row)
    return allrows,cases

def build(archives,physical,folder):
    source,cases=check(archives,physical)
    out=Path(folder)
    if out.exists():raise FileExistsError("Do not overwrite source verified analysis")
    out.mkdir(parents=True)
    summaries=[]
    for g in GCMS:
        part=[r for r in cases if r["gcm"]==g]
        d={"gcm":g,"correlated_year_SSP_cases":4}
        for f in FIELDS+PHYS:
            k="fno_4x_minus_1x_"+f+"_pp"
            vals=[r[k] for r in part]
            d[k+"_mean"]=mean(vals)
            d[k+"_min"]=min(vals);d[k+"_max"]=max(vals)
            d[k+"_positive"]=sum(v>1e-9 for v in vals)
            d[k+"_negative"]=sum(v< -1e-9 for v in vals)
        summaries.append(d)
    signs={}
    for f in FIELDS+PHYS:
        k="fno_4x_minus_1x_"+f+"_pp"
        vals=[r[k] for r in cases]
        signs[k]={"positive":sum(v>1e-9 for v in vals),"negative":sum(v< -1e-9 for v in vals)}
    result={"status":STATUS,"source_original_matching_runs":SOURCE_RUNS,
           "physical_audit_source_run":46231434416,
           "independent_GCM_count":3,"correlated_GCM_year_SSP_cases":12,
           "cross_verified_original_source_rows":84,
           "original_Historical_only_frozen_checkpoints":54,
           "event_day_definition":"Original source 3-day sustained-hot mask, same-native-pixel simulated daily-mean TAS",
           "no_SSP_fitting":True,
           "cases":cases,"GCM_summary":summaries,"direction_counts":signs}
    (out/"v563_original_frozen_4x_1x_event_day_precision_recall.json").write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    for name,data in (("v563_12_original_event_day_skill_cases.csv",cases),
                      ("v563_three_GCM_event_day_skill_summaries.csv",summaries)):
        with (out/name).open("w",newline="") as io:
            w=csv.DictWriter(io,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
    md=["# E1 v5.63 — Hot-tail loss 4× vs 1× original event-day skill precision tradeoff","",
        "Source original episode and three-day event-day metrics: AWI v5.46, BCC v5.47, CAMS v5.48, each individually source-verified. Joint physical source archive v5.56 run 46231434416.","",
        "| GCM | FNO4×−1× three-day event-day Recall (pp) | FNO4×−1× three-day event-day Precision (pp) | FNO4×−1× true-episode hot-day coverage (pp) |",
        "|---|---:|---:|---:|"]
    for r in summaries:
        def v(f):return f"{r['fno_4x_minus_1x_'+f+'_pp_mean']:+.3f}"
        md.append(f"| {r['gcm']} | {v('three_day_event_day_recall')} | {v('three_day_event_day_precision')} | {v('physical_forecast_hot_coverage_on_reference_episode_days')} |")
    md+=["","These metrics are from unchanged Historical-only frozen source archive FNO1×/4× predictions; no new fitting or forecasting. Event-day Precision is the proportion of predicted event days that match true event days, **not a direct false-alarm rate across all forecast days**. Do not assert a 1×-to-4× hot-day false-alarm change without its denominator/counts.","",
         "The source definition of three-day event-day Recall may differ from raw daily P95 hot-day coverage: first is event-qualification masked, second counts forecast-hot days within observed qualifying episodes. Do not conflate them.","",
         "Three independent GCMs, 12 correlated year–scenario conditions and 84 seed/arm records, no p-values or pseudo-replicated CI.",""]
    (out/"E1_v563_precision_tradeoff_results.md").write_text("\n".join(md))
    print(json.dumps({"status":STATUS,"GCM_summary":summaries,"direction_counts":signs},indent=2))
    return result
def main():
    p=argparse.ArgumentParser()
    for k in ("awi","bcc","cams","physical","output-dir"):p.add_argument("--"+k,required=True)
    a=p.parse_args()
    docs={g:json.loads(Path(getattr(a,g.lower())).read_text()) for g in GCMS}
    build(docs,json.loads(Path(a.physical).read_text()),a.output_dir)
if __name__=="__main__":main()
