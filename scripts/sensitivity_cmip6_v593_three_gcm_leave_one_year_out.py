"""v5.93 leave-one-Historical-year-out sensitivity of already-verified v5.92 data.

All original models, 1960s seed-specific fit biases, and native thresholds stay
frozen. Leave out one 1970-1979 year from BOTH Persistence and FNO metrics;
do not refit the 1960s calibration, inflate N with pixels, or infer p-values.
"""
from __future__ import annotations
import argparse,csv,json,math
from pathlib import Path
import numpy as np

STATUS="v593_THREE_GCM_ORIGINAL_HISTORICAL_1970S_LEAVE_ONE_YEAR_OUT_DIAGNOSTIC"
GCM_CELLS={"AWI":26*27,"BCC":23*23,"CAMS":23*23}
MODELS=("Persistence","FNO 4x original","FNO 4x fit-only scalar offset")
METRIC_NAMES=("RMSE_K","event_recall","event_FPR","event_CSI")
YEARS=tuple(range(1970,1980))
SEEDS=("11","22","33")

def verified_annual(path,manifest):
    m=json.loads(Path(manifest).read_text())
    if (m.get("status")!="v592_PAIRED_YEAR_BOOTSTRAP_REAL_HISTORICAL_1970S_EXPLORATORY_ONLY"
        or m.get("GCM_count")!=3 or m.get("original_years")!=list(YEARS)
        or m.get("original_archived_aggregate_replayed_for_all_three_GCMs") is not True
        or m.get("future_SSP_targets_read") is not False):
        raise ValueError("Unverified original v5.92 source replay manifest")
    with open(path,newline="") as f:
        records=list(csv.DictReader(f))
    if len(records)!=210:raise ValueError("Need all 3 GCM x 7 models x 10 summers")
    out={}
    for gcm in GCM_CELLS:
        out[gcm]={}
        for model in MODELS:
            expected_seeds=("",) if model=="Persistence" else SEEDS
            out[gcm][model]=[]
            for seed in expected_seeds:
                ss=[r for r in records if r["GCM"]==gcm and r["model"]==model and r["seed"]==seed]
                if sorted(int(r["year"]) for r in ss)!=list(YEARS):
                    raise ValueError(f"{gcm}: incomplete or duplicate year/model/seed")
                ss.sort(key=lambda r:int(r["year"]))
                a=np.array([[float(r[k]) for k in ("SSE_K2","event_TP","event_FP","event_FN","event_TN")]
                            for r in ss],dtype=float)
                if not np.isfinite(a).all() or np.any(a<0):
                    raise ValueError("Original annual SSE and event counts must be finite nonnegative")
                out[gcm][model].append(a)
    return out

def metrics(yearly,idx,cells):
    sse,tp,fp,fn,tn=yearly[idx].sum(axis=0)
    if tp+fn<=0 or fp+tn<=0 or tp+fp+fn<=0:
        raise ValueError("Undefined event denominator after excluding a year")
    return np.array([np.sqrt(sse/(len(idx)*87*cells)),
                     tp/(tp+fn),fp/(fp+tn),tp/(tp+fp+fn)],dtype=float)

def leave_one_out(data):
    result=[];summary=[]
    for gcm,cells in GCM_CELLS.items():
        original=data[gcm]
        for model in MODELS[1:]:
            by_metric={metric:[] for metric in METRIC_NAMES}
            for omitted in YEARS:
                keep=np.asarray([i for i,y in enumerate(YEARS) if y!=omitted])
                baseline=metrics(original["Persistence"][0],keep,cells)
                focal=np.mean([metrics(c,keep,cells) for c in original[model]],axis=0)
                delta=focal-baseline
                for idx,metric in enumerate(METRIC_NAMES):
                    rec={
                        "GCM":gcm,"model":model,"metric":metric,
                        "omitted_year":omitted,"years_scored":9,
                        "contrast":"FNO method minus Persistence",
                        "delta":float(delta[idx]),
                        "model_or_bias_refitted":False,
                        "significance_claimed":False,
                    }
                    result.append(rec)
                    by_metric[metric].append(float(delta[idx]))
            for metric,vals in by_metric.items():
                summary.append({
                    "GCM":gcm,"model":model,"metric":metric,
                    "leave_one_year_out_trials":10,
                    "min_delta":min(vals),"max_delta":max(vals),
                    "all_ten_negative":all(x<0 for x in vals),
                    "all_ten_positive":all(x>0 for x in vals),
                    "same_sign_across_all_ten":all(x<0 for x in vals) or all(x>0 for x in vals),
                    "formal_inference":False,
                })
    if len(result)!=240 or len(summary)!=24:
        raise ValueError("Missing 3 GCM x 2 FNO x 4 metrics x 10 omit trials")
    return result,summary

def run(annual,manifest,outdir):
    out=Path(outdir)
    if out.exists():raise FileExistsError("Never overwrite source-pinned LOYO sensitivity")
    data=verified_annual(annual,manifest)
    individual,summary=leave_one_out(data)
    out.mkdir(parents=True)
    for name,records in (
        ("v593_all_240_year_omission_metric_contrasts.csv",individual),
        ("v593_24_model_metric_omission_sensitivity_summary.csv",summary),
    ):
        with (out/name).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(records[0]))
            w.writeheader();w.writerows(records)
    from hashlib import sha256
    proof={
        "status":STATUS,"GCM_count":3,"original_validation_years":list(YEARS),
        "metric_names":list(METRIC_NAMES),
        "original_v592_annual_csv_sha256":sha256(Path(annual).read_bytes()).hexdigest(),
        "original_v592_manifest_sha256":sha256(Path(manifest).read_bytes()).hexdigest(),
        "individual_omission_contrasts":240,"summary_records":24,
        "fully_frozen_original_model_seed_set":list(SEEDS),
        "no_bias_or_model_refitting":True,
        "year_as_entire_resampling_unit":True,
        "no_independent_GCM_population_significance":True,
        "future_SSP_data_accessed":False,
        "interpretation":"LOYO is sensitivity only, not a replacement for paired bootstrap or an inferential p-value",
    }
    (out/"v593_three_GCM_1970s_LOYO_manifest.json").write_text(json.dumps(proof,indent=2)+"\n")
    return proof

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for x in ("annual","manifest","output-dir"):p.add_argument("--"+x,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.annual,a.manifest,a.output_dir),indent=2))
