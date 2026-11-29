"""E1 v5.65 true area-weighted 3-day event-day confusion / FPR audit.

Cross-reconstruct each source-frozen per-seed TP, FP, FN, TN with:
- original v5.34/35/36 3-day *observed true event-day area weight*;
- original v5.46/47/48 per-seed 3-day Recall & Precision;
- original latitude array and native longitude count from original
  Historical-only NPZ to establish the 91-day *negative denominator*.
Cross-check implied mean predicted event-day area against original
v5.34/35/36 directly archived source; never infer FPR from Precision alone.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
from statistics import mean
import numpy as np

STATUS="v565_three_GCM_frozen_event_day_weighted_confusion_FPR"
SOURCES={
 "AWI":("AWI-CM-1-1-MR",
        "v534_AWI_2040_2050_original_frozen_two_three_five_day_event_sensitivity",
        "v546_AWI_frozen_2040_2050_episode_matching_robustness",
        46109631398,46176510328,26,27),
 "BCC":("BCC-CSM2-MR",
        "v535_BCC_2040_2050_original_frozen_two_three_five_day_event_sensitivity",
        "v547_BCC_frozen_2040_2050_native_noleap_matching_robustness",
        46117110466,46179190363,23,23),
 "CAMS":("CAMS-CSM1-0",
        "v536_CAMS_2040_2050_original_frozen_2_3_5_day_event_sensitivity",
        "v548_CAMS_frozen_2040_2050_native_matching_robustness",
        46117486346,46208969647,None,None),
}
CONDITIONS=((2040,"ssp245"),(2040,"ssp585"),(2050,"ssp245"),(2050,"ssp585"))
MODELS=(( "persistence",None,None),)+tuple(("fno",weight,seed) for weight in (1,4) for seed in (11,22,33))
RATE_FIELDS=("true_positive_rate","precision","false_positive_rate","false_discovery_rate",
             "predicted_positive_prevalence","true_positive_prevalence")

def close(a,b,label,atol=5.e-6):
    if not math.isclose(float(a),float(b),rel_tol=0,abs_tol=atol):
        raise ValueError(f"Source frozen reproduction mismatch for {label}: {a} != {b}")

def input_grid(path,gcm,shape):
    # Original Historical-only arrays, not future forecast target data.
    with np.load(path,allow_pickle=False) as z:
        lat=np.asarray(z["latitude"],dtype=float)
        field=z["y"]
        if field.ndim!=4 or field.shape[1]!=1:
            raise ValueError("Original historical source must have native [time,1,lat,lon] shape")
        nlat,nlon=field.shape[-2:]
    if (lat.ndim!=1 or len(lat)!=nlat or nlat<=0 or nlon<=0
        or not np.isfinite(lat).all() or np.any(np.abs(lat)>=90)):
        raise ValueError("Original native Historical-only latitude geometry invalid")
    if shape[0] is not None and (nlat,nlon)!=shape:
        raise ValueError("Historical grid shape changed for "+gcm)
    weights=np.cos(np.deg2rad(lat))
    full=91*float(nlon)*float(np.sum(weights))
    return {"nlat":nlat,"nlon":nlon,"lat_cos_weight_sum":float(weights.sum()),
            "native_91_day_total_area_weight":full}

def row_counts(observed,forecast_recall,forecast_precision,total):
    """Area-weighted TP/FP/FN/TN from source observed, Recall and Precision.

    This is exact up to stored float precision when both proportions are
    defined and positive and event masks use one common native grid.
    """
    vals=(observed,forecast_recall,forecast_precision,total)
    if any(not isinstance(x,(int,float)) or isinstance(x,bool) or not math.isfinite(x) for x in vals):
        raise ValueError("Undefined original event-day denominator or score")
    if not (total>0 and 0<observed<total and
            0<forecast_recall<=1 and 0<forecast_precision<=1):
        raise ValueError("Original three-day event-day rates/denominators out of support")
    tp=observed*forecast_recall
    predicted=tp/forecast_precision
    fp=predicted-tp
    fn=observed-tp
    tn=total-observed-fp
    if min(tp,fp,fn,tn)< -1.e-7 or predicted>total+1.e-7:
        raise ValueError("Impossible native original 3-day confusion matrix")
    # guard small source floating noise near boundaries
    fp=max(0.,fp);fn=max(0.,fn);tn=max(0.,tn)
    return {"TP_area":tp,"FP_area":fp,"FN_area":fn,"TN_area":tn,
        "observed_positive_area":observed,"predicted_positive_area":predicted,
        "non_event_reference_area":total-observed,"total_area":total,
        "true_positive_rate":tp/observed,
        "precision":tp/predicted,
        "false_positive_rate":fp/(total-observed),
        "false_discovery_rate":fp/predicted,
        "predicted_positive_prevalence":predicted/total,
        "true_positive_prevalence":observed/total}

def audit(durations,matchings,grids):
    if set(durations)!=set(SOURCES) or set(matchings)!=set(SOURCES) or set(grids)!=set(SOURCES):
        raise ValueError("Original AWI, BCC, CAMS three-GCM source archives and grids required")
    original=[];cases=[]
    for g in SOURCES:
        model,status_d,status_m,run_d,run_m,nlat,nlon=SOURCES[g]
        d=durations[g];m=matchings[g];grid=grids[g]
        if (d.get("status")!=status_d or d.get("source_model")!=model
            or d.get("independent_GCM_count")!=1 or d.get("ssp_fitted") is not False
            or d.get("all_original_three_day_reference_scores_reproduced") is not True
            or d.get("n_original_frozen_checkpoints")!=18
            or len(d.get("checkpoint_sha",{}))!=18
            or m.get("status")!=status_m or m.get("source_model")!=model
            or m.get("independent_GCM_count")!=1 or m.get("ssp_fitted") is not False
            or m.get("original_three_day_event_day_metrics_reproduced") is not True
            or m.get("original_frozen_checkpoint_count")!=18
            or len(m.get("original_frozen_checkpoint_sha",{}))!=18
            or d.get("checkpoint_sha")!=m.get("original_frozen_checkpoint_sha")
            or d.get("years")!=[2040,2050] or m.get("years")!=[2040,2050]
            or d.get("scenarios")!=["ssp245","ssp585"] or m.get("scenarios")!=["ssp245","ssp585"]):
            raise ValueError("Original source-gated 3-day duration/matching checkpoint provenance mismatch for "+g)
        if (grid["nlat"],grid["nlon"])!=(nlat,nlon) and nlat is not None:
            raise ValueError("Original fixed native grid changed for "+g)
        total=grid["native_91_day_total_area_weight"]
        drecs={(r["year"],r["scenario"],r["model"],r["historical_multiplier"]):r
               for r in d.get("records",[]) if r["min_days"]==3}
        if len(d.get("records",[]))!=36 or len(drecs)!=12:
            raise ValueError("Original 2/3/5-day duration archive missing original 12 three-day source rows for "+g)
        mrecs={(r["year"],r["scenario"],r["model"],r["historical_multiplier"],r["seed"]):r
               for r in m.get("records",[])}
        if len(m.get("records",[]))!=28 or len(mrecs)!=28:
            raise ValueError("Original one Persistence and 6 frozen FNO seed rows missing for "+g)
        for year,ssp in CONDITIONS:
            arm_rows=[]
            positive=drecs[(year,ssp,"persistence",None)]["observed_event_day_area_weight"]
            for modelclass,weight,seed in MODELS:
                r=mrecs[(year,ssp,modelclass,weight,seed)]
                archived=drecs[(year,ssp,modelclass,weight)]
                close(archived["observed_event_day_area_weight"],positive,f"{g}/{year}/{ssp}/truth")
                val=row_counts(positive,r["three_day_event_day_recall"],r["three_day_event_day_precision"],total)
                close(val["true_positive_rate"],r["three_day_event_day_recall"],"recall",1.e-9)
                close(val["precision"],r["three_day_event_day_precision"],"precision",1.e-9)
                arm_rows.append({"gcm":g,"year":year,"scenario":ssp,
                    "model":modelclass,"historical_multiplier":weight,"seed":seed,**val})
            # Important: source duration's FNO predicted-area is averaged from
            # the actual three seeds. Validate the reconstructed mean, NOT
            # a ratio from seed-averaged precision.
            for weight in (1,4):
                v=[r["predicted_positive_area"] for r in arm_rows
                   if r["model"]=="fno" and r["historical_multiplier"]==weight]
                close(mean(v),drecs[(year,ssp,"fno",weight)]["predicted_event_day_area_weight"],
                      f"{g}/{year}/{ssp}/{weight}/native-predicted-area",atol=3.e-4)
            p=next(r for r in arm_rows if r["model"]=="persistence")
            close(p["predicted_positive_area"],
                  drecs[(year,ssp,"persistence",None)]["predicted_event_day_area_weight"],
                  f"{g}/{year}/{ssp}/Persistence-predicted-area",atol=3.e-4)
            case={"gcm":g,"year":year,"scenario":ssp,
                  "true_event_day_area":positive,
                  "non_event_reference_area":total-positive,
                  "original_native_91_day_area":total}
            for weight in (1,4):
                items=[r for r in arm_rows if r["model"]=="fno" and r["historical_multiplier"]==weight]
                for field in RATE_FIELDS:
                    case[f"fno_{weight}x_"+field]=mean(z[field] for z in items)
                for field in ("TP_area","FP_area","FN_area","TN_area"):
                    case[f"fno_{weight}x_"+field]=mean(z[field] for z in items)
            for field in RATE_FIELDS:
                case["fno_4x_minus_1x_"+field+"_pp"]=100*(case["fno_4x_"+field]-case["fno_1x_"+field])
            for field in ("TP_area","FP_area","FN_area","TN_area"):
                case["fno_4x_minus_1x_"+field]=case["fno_4x_"+field]-case["fno_1x_"+field]
            cases.append(case)
            original.extend(arm_rows)
    if len(original)!=84 or len(cases)!=12:raise ValueError("Original total 84 source frozen arms and 12 paired conditions required")
    return original,cases

def build(durations,matchings,grids,outpath):
    records,cases=audit(durations,matchings,grids)
    p=Path(outpath)
    if p.exists():raise FileExistsError("Original confusion source artifact cannot be overwritten")
    p.mkdir(parents=True)
    summary=[]
    for g in SOURCES:
        cells=[r for r in cases if r["gcm"]==g]
        d={"gcm":g,"correlated_year_SSP_cases":4}
        for f in RATE_FIELDS:
            vals=[r["fno_4x_minus_1x_"+f+"_pp"] for r in cells]
            d["fno_4x_minus_1x_"+f+"_pp_mean"]=mean(vals)
            d["fno_4x_minus_1x_"+f+"_pp_min"]=min(vals)
            d["fno_4x_minus_1x_"+f+"_pp_max"]=max(vals)
            d["fno_4x_minus_1x_"+f+"_pp_positive"]=sum(x>1e-9 for x in vals)
            d["fno_4x_minus_1x_"+f+"_pp_negative"]=sum(x< -1e-9 for x in vals)
        summary.append(d)
    signs={}
    for f in RATE_FIELDS:
        vals=[r["fno_4x_minus_1x_"+f+"_pp"] for r in cases]
        signs[f]={"positive":sum(x>1e-9 for x in vals),"negative":sum(x< -1e-9 for x in vals)}
    report={"status":STATUS,"original_duration_source_runs":{g:v[3] for g,v in SOURCES.items()},
        "original_matching_source_runs":{g:v[4] for g,v in SOURCES.items()},
        "original_historical_only_grid_artifacts":True,
        "native_target_days":91,"event_qualifying_consecutive_days":3,
        "independent_GCM_count":3,"correlated_GCM_year_SSP_cases":12,
        "source_frozen_model_seed_rows":84,
        "original_historical_only_checkpoint_count":54,
        "native_grid_geometry":grids,"all_source_predicted_event_day_weights_reproduced":True,
        "no_future_SSP_fitting":True,"original_source_rows":records,"case_results":cases,
        "three_GCM_summary":summary,"direction_counts":signs,
        "limitations":["Area-weighted confusion counts use cos(latitude), not integer grid-day counts",
          "Precision/Recall and observed true-positive source area yield the per-seed counts when both nonzero",
          "False-positive rate FP/(FP+TN) uses original latitude and native grid for true non-event day denominator",
          "Three independent GCMs, 12 correlated scenarios; no p-values or GCM population inference",
          "Native GCM simulated daily mean TAS three-day qualifying event mask, not all hot P95 days or observed tasmax"]}
    (p/"v565_original_three_GCM_weighted_confusion.json").write_text(json.dumps(report,indent=2,allow_nan=False)+"\n")
    for fname,rows in (("v565_84_weighted_confusion_seed_rows.csv",records),
                      ("v565_12_GCM_year_SSP_false_positive_rate_contrasts.csv",cases),
                      ("v565_three_GCM_false_positive_summary.csv",summary)):
        with (p/fname).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    md=["# E1 v5.65 — Source-locked native event-day false positive rate tradeoff","",
        "Original 3-day qualifying event-day definition and 91-day same-pixel native GCM daily mean TAS; true negative area verified from original Historical grid shape/latitudes. Exactly 3 independent GCMs × 4 correlated scenario-year conditions, original 84 frozen arms/seeds.","",
        "| GCM | FNO4×−1× event-day Recall (pp) | Precision (pp) | False-positive rate (pp) | Predicted positive prevalence (pp) |",
        "|---|---:|---:|---:|---:|"]
    for r in summary:
        def val(f):return f"{r['fno_4x_minus_1x_'+f+'_pp_mean']:+.3f}"
        md.append(f"| {r['gcm']} | {val('true_positive_rate')} | {val('precision')} | {val('false_positive_rate')} | {val('predicted_positive_prevalence')} |")
    md.extend(["","False-positive rate is defined as weighted FP / (weighted FP + TN) over the original 91-day reference *non-event* time×native-cell grid. This is not 1−Precision (false discovery rate), and differs from false alarms relative to ALL raw hot P95 exceedance days. Mean rates across original FNO seeds are reported descriptively.","",
        "Reconstruction is source-gated against 3-day observed true-event area, original source per-seed Recall/Precision and independently archived mean predicted qualifying-event-day area for all 3 GCM×4 cases×2 FNO weights, plus Persistence. No new forecasting or SSP fitting. No statistical significance inference from 12 correlated cases.",""])
    (p/"E1_v565_original_event_day_false_positive_rate_results.md").write_text("\n".join(md))
    print(json.dumps({"status":STATUS,"three_GCM_summary":summary,"direction_counts":signs},indent=2))
    return report

def main():
    parser=argparse.ArgumentParser()
    for g in SOURCES:
        for k in ("duration","matching","historical"):
            parser.add_argument("--"+g.lower()+"-"+k,required=True)
    parser.add_argument("--output-dir",required=True)
    a=parser.parse_args()
    durations={g:json.loads(Path(getattr(a,g.lower()+"_duration")).read_text()) for g in SOURCES}
    matches={g:json.loads(Path(getattr(a,g.lower()+"_matching")).read_text()) for g in SOURCES}
    grids={g:input_grid(getattr(a,g.lower()+"_historical"),g,(SOURCES[g][5],SOURCES[g][6])) for g in SOURCES}
    build(durations,matches,grids,a.output_dir)
if __name__=="__main__":main()
