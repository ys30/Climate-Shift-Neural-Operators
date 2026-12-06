"""E1 v5.95: fixed-P95 event-margin audit on real 1970s Historical GCM forecasts.

Descriptive diagnostics only: do NOT fit event thresholds to the 1970s.
Bin by observed signed temperature distance to the original 1980-2004
Historical training-only local monthly P95, in predeclared Kelvin bands.
Within each bin, compare the same native duration-qualified event indicators
and native area-weighted confusion counts against SHA-verified v5.92 annual rows.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.synthesize_cmip6_v591_three_gcm_real_historical_holdouts import (
    GCM_CONFIG, MODELS, validate_source, sha
)
from scripts.uncertainty_cmip6_v592_three_gcm_paired_year_bootstrap import (
    ARCHIVES, SEEDS, native_year_counts
)
from scripts.analyze_cmip6_v569_multilead_persistence_reference import qualified

STATUS="v595_ORIGINAL_HISTORICAL_FIXED_P95_MARGINS_NO_THRESHOLD_TUNING"
# Fixed before any 1970s margin read. Half-open except last band.
EDGES=(-float("inf"),-2.,-1.,-0.5,0.,0.5,1.,2.,float("inf"))
BAND_LABELS=("below_minus2","minus2_to_minus1","minus1_to_minus0p5",
             "minus0p5_to_0","0_to_plus0p5","plus0p5_to_plus1",
             "plus1_to_plus2","above_plus2")
COUNTS=("TP","FP","FN","TN")
YEAR_RANGE=tuple(range(1970,1980))

def weighted_margin_year(pred,truth,p95,months,lat):
    """All weighted TP/FP/FN/TN partitioned by TRUE temperature margin."""
    if pred.shape!=truth.shape or pred.ndim!=3 or pred.shape[0]!=87:
        raise ValueError("Missing original 87-day native true forecasts")
    if months.shape!=(87,) or not np.array_equal(months,[6]*25+[7]*31+[8]*31):
        raise ValueError("Original target months changed")
    if p95.shape!=(12,*pred.shape[1:]) or lat.shape!=(pred.shape[1],):
        raise ValueError("Native original threshold or grid changed")
    if not np.isfinite(pred).all() or not np.isfinite(truth).all() or not np.isfinite(p95).all():
        raise ValueError("Nonfinite Historical Kelvin input")
    weights=np.cos(np.deg2rad(np.asarray(lat,dtype=np.float64)))[None,:,None]
    if not np.all(weights>0):
        raise ValueError("Invalid native cosine latitude")
    t=truth.astype(np.float64)
    local=p95[months-1].astype(np.float64)
    margin=t-local
    truth_event=qualified(t>local)
    predicted_event=qualified(pred.astype(np.float64)>local)
    masks=(truth_event & predicted_event, ~truth_event & predicted_event,
           truth_event & ~predicted_event, ~truth_event & ~predicted_event)
    out=np.zeros((len(BAND_LABELS),4),dtype=np.float64)
    for i in range(len(BAND_LABELS)):
        band=(margin>=EDGES[i])&(margin<EDGES[i+1])
        for j,m in enumerate(masks):
            out[i,j]=np.sum(weights*(band&m),dtype=np.float64)
    # Critical: all bands must partition SAME original unbinned native source scores.
    expected=native_year_counts(pred,truth,p95,months,lat)[1:]
    if not np.allclose(out.sum(axis=0),expected,atol=1e-6,rtol=1e-12):
        raise ValueError("Binned confusion does not recover original year score")
    return out

def original_inputs(gcm,forecast_dir,source_dir):
    file,manifest_name,key,ny,nx=ARCHIVES[gcm]
    path=forecast_dir/("v584_bcc" if gcm=="BCC" else "")/file
    manifest_file=forecast_dir/("v584_bcc" if gcm=="BCC" else "")/manifest_name
    m=json.loads(manifest_file.read_text())
    if sha(path)!=m[key]["untouched_validation"]:
        raise ValueError(gcm+" frozen original forecast archive SHA mismatch")
    bias_file=source_dir/GCM_CONFIG[gcm][2]
    offsets=json.loads(bias_file.read_text())["fitted_scalar_additive_bias_K_by_seed"]
    if set(offsets)!=set(SEEDS):
        raise ValueError("Missing original 1960s correction for source frozen seeds")
    with np.load(path,allow_pickle=False) as z:
        x={key:np.asarray(z[key]) for key in z.files}
    if (x["reference_TAS_K"].shape!=(10,87,ny,nx)
        or not np.array_equal(x["year_ids"],YEAR_RANGE)
        or x["historical_train_only_monthly_P95_K"].shape!=(12,ny,nx)
        or x["native_latitude_degrees"].shape!=(ny,)):
        raise ValueError("Historical 1970s original source cohort altered")
    return x,offsets,{"original_forecast_sha256":sha(path),
                      "original_forecast_manifest_sha256":sha(manifest_file),
                      "original_1960s_bias_manifest_sha256":sha(bias_file)}

def each_model(x,offsets):
    yield MODELS[0],"",x["persistence_TAS_K"]
    for model in MODELS[1:]:
        for seed in SEEDS:
            raw=x[f"fno4_seed_{seed}_TAS_K"]
            pred=(raw if model==MODELS[1]
                  else (raw.astype(np.float64)+float(offsets[seed])).astype(np.float32))
            yield model,seed,pred

def run(source_root,forecast_root,annual_file,annual_manifest,output_dir):
    source_root,forecast_root=Path(source_root),Path(forecast_root)
    output_dir=Path(output_dir)
    if output_dir.exists():raise FileExistsError("Do not overwrite immutable margin audit")
    a=json.loads(Path(annual_manifest).read_text())
    if (a.get("status")!="v592_PAIRED_YEAR_BOOTSTRAP_REAL_HISTORICAL_1970S_EXPLORATORY_ONLY"
        or a.get("GCM_count")!=3
        or a.get("original_archived_aggregate_replayed_for_all_three_GCMs") is not True
        or a.get("future_SSP_targets_read") is not False):
        raise ValueError("Requires successfully replayed original v5.92 Historical source")
    with open(annual_file,newline="") as f:
        original=list(csv.DictReader(f))
    if len(original)!=210:raise ValueError("Expected 210 original real native source-year records")
    index={(r["GCM"],r["model"],r["seed"],int(r["year"])):r for r in original}
    if len(index)!=210:raise ValueError("Duplicate source-year records in v5.92")
    rows=[];annual=[];proof={}
    for gcm in ("AWI","BCC","CAMS"):
        validate_source(gcm,source_root/gcm.lower())
        x,offsets,proof[gcm]=original_inputs(gcm,forecast_root/gcm.lower(),source_root/gcm.lower())
        for model,seed,pred in each_model(x,offsets):
            band_sum=np.zeros((len(BAND_LABELS),4),dtype=float)
            for iy,year in enumerate(YEAR_RANGE):
                breakdown=weighted_margin_year(
                    pred[iy],x["reference_TAS_K"][iy],
                    x["historical_train_only_monthly_P95_K"],
                    x["target_month"][iy],x["native_latitude_degrees"])
                original_key=(gcm,model,seed,year)
                if original_key not in index:
                    raise ValueError(f"Missing matching original source-year {original_key}")
                src=index[original_key]
                ref=np.array([float(src["event_"+key]) for key in COUNTS])
                if not np.allclose(breakdown.sum(axis=0),ref,atol=2e-5,rtol=1e-11):
                    raise ValueError(f"{original_key} does not reproduce original TP FP FN TN")
                band_sum+=breakdown
                for ib,name in enumerate(BAND_LABELS):
                    annual.append({"GCM":gcm,"model":model,"seed":seed,
                                   "year":year,"truth_margin_band":name,
                                   **{key:float(breakdown[ib,j]) for j,key in enumerate(COUNTS)}})
            for ib,name in enumerate(BAND_LABELS):
                tp,fp,fn,tn=band_sum[ib]
                rows.append({
                    "GCM":gcm,"model":model,"seed":seed,
                    "truth_margin_band":name,
                    "margin_lower_K":str(EDGES[ib]),"margin_upper_K":str(EDGES[ib+1]),
                    "true_event_weighted":float(tp+fn),
                    "non_event_weighted":float(fp+tn),
                    "TP":float(tp),"FP":float(fp),"FN":float(fn),"TN":float(tn),
                    "qualified_event_recall_given_true_margin":float(tp/(tp+fn)) if tp+fn>0 else "",
                    "false_positive_rate_given_true_margin":float(fp/(fp+tn)) if fp+tn>0 else "",
                    "bin_fraction_of_all_weighted_days":float((tp+fp+fn+tn)/
                            sum((v["event_TP"] and float(v["event_TP"])+float(v["event_FP"])+
                                 float(v["event_FN"])+float(v["event_TN"]))
                                for k,v in index.items() if k[0]==gcm and k[1]==model and k[2]==seed)),
                    "original_P95_threshold_modified":False,
                    "validation_1970s_threshold_optimized":False,
                })
    if len(rows)!=168 or len(annual)!=1680:
        raise ValueError("Require 3 GCM × 7 seed/model combinations × 8 margin bins × 10 years")
    output_dir.mkdir(parents=True)
    for name,data in (("v595_168_native_margin_model_band_records.csv",rows),
                      ("v595_1680_native_margin_yearwise_confusion_records.csv",annual)):
        with (output_dir/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]))
            w.writeheader();w.writerows(data)
    manifest={
        "status":STATUS,"GCM_count":3,
        "fixed_truth_margin_edges_K":[str(x) for x in EDGES],
        "native_calendar_years":list(YEAR_RANGE),
        "model_seed_path_count_per_GCM":7,
        "binned_model_rows":len(rows),"binned_original_year_rows":len(annual),
        "v592_original_annual_sha256":sha(annual_file),
        "v592_original_manifest_sha256":sha(annual_manifest),
        "original_frozen_forecast_provenance_SHA256":proof,
        "source_year_TP_FP_FN_TN_replayed_exactly":True,
        "truth_margin_binning_not_predicted_margin_binning":True,
        "thresholds_source":"original 1980-2004 train-only monthly local TAS P95",
        "bias_fit_years":[1960,1969],"untouched_holdout_years":[1970,1979],
        "SSP_targets_read":False,"holdout_threshold_selected":False,
        "population_level_inference_claimed":False,
        "interpretation":"Descriptive model decision margins, not a calibrated operating-point optimization",
    }
    (output_dir/"v595_three_GCM_fixed_P95_margin_audit_manifest.json").write_text(
        json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("source-root","forecast-root","annual-file","annual-manifest","output-dir"):
        p.add_argument("--"+arg,required=True)
    z=p.parse_args()
    print(json.dumps(run(z.source_root,z.forecast_root,z.annual_file,z.annual_manifest,z.output_dir),indent=2))
