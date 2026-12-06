"""E1 v5.96: real three-GCM original Historical hot-run failure taxonomy.

All forecasts, scalar offsets, years, native grids and monthly historical P95
are unchanged. A run-level observational diagnostic only, not causal attribution,
future SSP validation or tuning on untouched 1970s truth.
"""
from __future__ import annotations
import argparse,csv,json
from pathlib import Path
import numpy as np
from scripts.diagnose_cmip6_v595_three_gcm_fixed_p95_margins import (
    original_inputs,each_model,YEAR_RANGE
)
from scripts.synthesize_cmip6_v591_three_gcm_real_historical_holdouts import (
    validate_source, GCM_CONFIG, MODELS,sha
)

STATUS="v596_REAL_HISTORICAL_HOT_RUN_FAILURE_TAXONOMY_ORIGINAL_FROZEN"
LABELS=("interior_3day_retained",
        "qualified_forecast_nearby_or_boundary_shift",
        "partial_unqualified_interior_exceedance",
        "no_interior_exceedance")
HALO=2
RUN_MIN=3

def segments(hot):
    """Half-open intervals, one native grid-cell summer, no artificial year join."""
    x=np.asarray(hot,dtype=bool)
    if x.ndim!=1:raise ValueError("Require a single time-series native pixel")
    starts=np.flatnonzero(x & ~np.r_[False,x[:-1]])
    ends=np.flatnonzero(x & ~np.r_[x[1:],False])+1
    return list(zip(starts.tolist(),ends.tolist()))

def run_categories(true,pred,months,p95,lat):
    """Four exclusive observed-run bins, weighted by cosine of native latitude.

    A 'nearby shift' means at least one *qualified* forecast hot day in a
    fixed ±2 day halo of the observed run, without three consecutive
    above-threshold predicted days *inside* that observed run. This does not
    establish a physical or causal timing-displacement mechanism.
    """
    if true.shape!=pred.shape or true.ndim!=3 or true.shape[0]!=87:
        raise ValueError("Require one unbroken 87-day native summer")
    if months.shape!=(87,) or not np.array_equal(months,[6]*25+[7]*31+[8]*31):
        raise ValueError("Historical target months incorrect")
    if p95.shape!=(12,*true.shape[1:]) or lat.shape!=(true.shape[1],):
        raise ValueError("Original native reference threshold geometry changed")
    if not all(np.isfinite(v).all() for v in (true,pred,p95,lat)):
        raise ValueError("Nonfinite source Kelvin or native latitude")
    w=np.cos(np.deg2rad(lat.astype(np.float64)))
    if not np.all(w>0):raise ValueError("Latitude weights invalid")
    th=p95[months-1]
    obs=true>th; fcast=pred>th
    counts=np.zeros(len(LABELS),dtype=np.float64)
    lengths=np.zeros(len(LABELS),dtype=np.float64)
    raw_runs=omitted=retained=0.
    for i in range(true.shape[1]):
        for j in range(true.shape[2]):
            p=fcast[:,i,j]
            qualified_forecast=np.zeros(87,dtype=bool)
            for a,b in segments(p):
                if b-a>=RUN_MIN:qualified_forecast[a:b]=True
            for a,b in segments(obs[:,i,j]):
                if b-a<RUN_MIN:continue
                weight=float(w[i]);raw_runs+=weight
                inside=p[a:b]
                has_inside=bool(np.any(inside))
                if not has_inside:omitted+=weight
                longest=max((e-s for s,e in segments(inside)),default=0)
                if longest>=RUN_MIN:
                    retained+=weight
                    index=0
                elif np.any(qualified_forecast[max(0,a-HALO):min(87,b+HALO)]):
                    index=1
                elif has_inside:
                    index=2
                else:
                    index=3
                counts[index]+=weight
                lengths[index]+=(b-a)*weight
    if raw_runs<=0:raise ValueError("No duration-qualified real hot event run")
    if not np.isclose(sum(counts),raw_runs,rtol=1e-10,atol=1e-7):
        raise ValueError("Exclusive run categories failed total observed runs")
    if not np.isclose(counts[0],retained,rtol=1e-10,atol=1e-7):
        raise ValueError("Retained run replay failed")
    return counts,lengths,raw_runs,omitted,retained

def run(source_root,forecast_root,output_dir):
    sources,forecasts,out=Path(source_root),Path(forecast_root),Path(output_dir)
    if out.exists():raise FileExistsError("Do not overwrite original hot-run evidence")
    rows=[];annual=[];evidence={}
    for gcm in ("AWI","BCC","CAMS"):
        validate_source(gcm,sources/gcm.lower())
        z,offsets,proof=original_inputs(gcm,forecasts/gcm.lower(),sources/gcm.lower())
        # Replay the published original omitted/retained event-run fractions.
        detail_path=sources/gcm.lower()/GCM_CONFIG[gcm][1]
        with detail_path.open(newline="") as f:
            archived=list(csv.DictReader(f))
        if len(archived)!=7:raise ValueError(gcm+" original seven seed/model rows missing")
        archive_index={(x["model"],x["seed"]):x for x in archived}
        if len(archive_index)!=7:raise ValueError(gcm+" duplicate seed/model")
        evidence[gcm]={**proof,"original_7_record_sha256":sha(detail_path)}
        for model,seed,pred in each_model(z,offsets):
            totals=np.zeros(len(LABELS))
            total_days=np.zeros(len(LABELS))
            n_runs=omitted=retained=0.
            for k,year in enumerate(YEAR_RANGE):
                c,d,n,o,r=run_categories(
                    z["reference_TAS_K"][k],pred[k],
                    z["target_month"][k],
                    z["historical_train_only_monthly_P95_K"],
                    z["native_latitude_degrees"])
                totals+=c;total_days+=d;n_runs+=n;omitted+=o;retained+=r
                for i,label in enumerate(LABELS):
                    annual.append({
                        "GCM":gcm,"model":model,"seed":seed,"year":year,
                        "observed_true_run_category":label,
                        "weighted_run_count":float(c[i]),
                        "weighted_true_run_days":float(d[i]),
                        "total_weighted_true_runs_this_year":float(n),
                        "weighted_entirely_missed_runs_this_year":float(o),
                        "weighted_interior_3day_retained_runs_this_year":float(r),
                    })
            for i,label in enumerate(LABELS):
                rows.append({
                    "GCM":gcm,"model":model,"seed":seed,"category":label,
                    "weighted_runs":float(totals[i]),
                    "weighted_true_run_days":float(total_days[i]),
                    "fraction_of_original_true_runs":float(totals[i]/n_runs),
                    "total_weighted_true_runs":float(n_runs),
                    "weighted_no_interior_hot_days_runs":float(omitted),
                    "fraction_no_interior_hot_days":float(omitted/n_runs),
                    "fraction_interior_3day_retained":float(retained/n_runs),
                    "classification_halo_days":HALO,
                    "1970s_threshold_or_model_tuned":False,
                })
            rec=archive_index.get((model,seed))
            if rec is None:raise ValueError(gcm+" missing original run metric row")
            for actual,field in (
                (omitted/n_runs,"weighted_true_run_fully_omitted_fraction"),
                (retained/n_runs,"weighted_true_run_interior_3day_retention_fraction")
            ):
                expected=float(rec[field])
                if not np.isclose(actual,expected,rtol=0,atol=2e-5):
                    raise ValueError(gcm+"/"+model+"/"+seed+
                                     " original historical run-score replay failed "+field)
            if not np.isclose(totals.sum(),n_runs,rtol=1e-9,atol=1e-5):
                raise ValueError(f"{gcm} weighted original run inventory failed")
            if not np.isclose(rows[-1]["fraction_interior_3day_retained"],
                              totals[0]/n_runs,rtol=1e-9,atol=1e-6):
                raise ValueError(f"{gcm} retained original event-run inventory failed")
    if len(rows)!=84 or len(annual)!=840:
        raise ValueError("Expect 3 real GCM x 7 original model-seeds x 4 run classes x 10 years")
    out.mkdir(parents=True)
    for name,data in (
        ("v596_84_original_hot_run_failure_category_records.csv",rows),
        ("v596_840_original_yearwise_hot_run_failure_records.csv",annual),
    ):
        with (out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(data[0]))
            w.writeheader();w.writerows(data)
    manifest={
        "status":STATUS,"source_actual_GCM_count":3,
        "original_years":list(YEAR_RANGE),
        "original_frozen_seed_ids":["11","22","33"],
        "event_run_min_duration_days":RUN_MIN,"timing_halo_days":HALO,
        "run_categories":list(LABELS),
        "classification_exclusive":True,"original_true_run_inventory_preserved":True,
        "original_7record_missed_and_retained_run_rates_replayed":True,
        "observed_truth_to_define_bins_only":True,
        "timing_shift_class_is_operational_not_causal":True,
        "new_model_fitted":False,"new_threshold_selected":False,
        "future_SSP_data_opened":False,
        "source_frozen_forecast_archive_SHA256_by_GCM":evidence,
        "output_rows":len(rows),"yearwise_rows":len(annual),
        "note":"No outside-window padding; run fragments are separated at summer boundaries. Hot-run semantics differ from model lead 5 days.",
    }
    (out/"v596_original_hot_run_failure_taxonomy_manifest.json").write_text(
        json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for x in ("source-root","forecast-root","output-dir"):
        p.add_argument("--"+x,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.source_root,a.forecast_root,a.output_dir),indent=2))
