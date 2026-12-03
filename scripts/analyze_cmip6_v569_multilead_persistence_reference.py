"""Real h=1/3/5 day-ahead Persistence benchmarks from archived native TAS.

All horizons share exactly the SAME summer target dates (June 6-Aug 31, 87).
The 3-day event definition is applied to the 87-day target/forecast sequence;
3-day event DURATION is not forecast lead time. These are diagnostic Persistence
baselines only, not recursive FNO experiments and not source-verified v5.65 replay.
"""
from __future__ import annotations
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np

RUN_IDS={"AWI":46744129282,"BCC":46737630758,"CAMS":46744129159}
GCM_SOURCE_NAMES={"AWI":"AWI-CM-1-1-MR","BCC":"BCC-CSM2-MR","CAMS":"CAMS-CSM1-0"}
HORIZONS=(1,3,5)
STATUS="v569_EXPLORATORY_COMMON_87_TARGET_DAYS_PERSISTENCE_LEADS_1_3_5"

def digest(file):
    h=hashlib.sha256()
    with Path(file).open("rb") as f:
        for part in iter(lambda:f.read(1024*1024),b""):
            h.update(part)
    return h.hexdigest()

def qualified(hot,min_days=3):
    """At least min_days consecutive TRUE days; no outside-window padding."""
    hot=np.asarray(hot,dtype=bool)
    if hot.ndim!=3 or hot.shape[0]<min_days:
        raise ValueError("Expected [time,lat,lon] and valid episode duration")
    out=np.zeros_like(hot)
    for t in range(hot.shape[0]-min_days+1):
        z=np.all(hot[t:t+min_days],axis=0)
        for j in range(min_days):
            out[t+j]|=z
    return out

def metrics(pred,truth,p95,months,lat):
    if pred.shape!=truth.shape or pred.ndim!=3 or len(months)!=len(pred):
        raise ValueError("Native forecast and reference target geometry mismatch")
    thr=p95[np.asarray(months,dtype=int)-1]
    e=qualified(truth>thr)
    q=qualified(pred>thr)
    w=np.cos(np.deg2rad(lat.astype(float)))
    if not np.all(w>0) or len(w)!=pred.shape[1]:
        raise ValueError("Invalid latitude cosine weights")
    ww=w.reshape(1,-1,1)
    tp=float(np.sum(ww* (e & q)))
    fp=float(np.sum(ww* (~e & q)))
    fn=float(np.sum(ww* (e & ~q)))
    tn=float(np.sum(ww* (~e & ~q)))
    if min(tp+fn,fp+tn)<=0: raise ValueError("Undefined event reference denominator")
    err=pred.astype(np.float64)-truth.astype(np.float64)
    return {"recall":tp/(tp+fn),"fpr":fp/(fp+tn),
            "precision":tp/(tp+fp) if tp+fp else None,
            "rmse_K":float(np.sqrt(np.mean(err**2))),
            "mae_K":float(np.mean(np.abs(err))),
            "bias_K":float(np.mean(err)),
            "TP_area":tp,"FP_area":fp,"FN_area":fn,"TN_area":tn}

def analyze(dirs,outdir):
    if set(dirs)!=set(RUN_IDS):
        raise ValueError("All three original GCM exporters are necessary")
    rows=[]
    for g in RUN_IDS:
        folder=Path(dirs[g])
        pattern=f"{g}_*_original_native_daily_TAS.npz" if g!="BCC" else "BCC_*_original_daily_TAS.npz"
        paths=sorted(folder.glob(pattern))
        if len(paths)!=4:raise ValueError(f"Need exactly four {g} archival source cases")
        seen=set()
        for path in paths:
            t=path.stem.split("_");year=int(t[1]);ssp=t[2]
            if year not in (2040,2050) or ssp not in ("ssp245","ssp585") or (year,ssp) in seen:
                raise ValueError("Original source case grid invalid")
            seen.add((year,ssp))
            with np.load(path,allow_pickle=False) as z:
                x=np.asarray(z["persistence_TAS_K"])
                y=np.asarray(z["reference_TAS_K"])
                m=np.asarray(z["target_month"])
                p95=np.asarray(z["historical_monthly_p95_K"])
                lat=np.asarray(z["native_latitude_degrees"])
                if x.shape!=y.shape or x.ndim!=3 or len(x)!=91 or p95.shape!=(12,*x.shape[1:]):
                    raise ValueError("Original 91-day source geometry invalid")
                if not np.array_equal(x[1:],y[:-1]):
                    raise ValueError("Original one-day persistence lag integrity failed")
                if not np.array_equal(m,np.array([6]*29+[7]*31+[8]*31)):
                    raise ValueError("Original summer date sequence changed")
                if not(np.isfinite(x).all() and np.isfinite(y).all() and np.isfinite(p95).all()):
                    raise ValueError("Nonfinite source tensors")
                series=np.concatenate((x[:1],y),axis=0) # June1..Aug31 = 92 calendar days
                ref=series[5:] # June6..Aug31 = 87 common target dates
                target_month=m[4:] # y[4] = June6
                if len(ref)!=87 or not np.array_equal(ref,y[4:]):
                    raise ValueError("Common target alignment incorrectly derived")
                for lead in HORIZONS:
                    pred=series[5-lead:92-lead] # origin day = target - horizon
                    if len(pred)!=87:
                        raise ValueError("Different target support across forecast leads")
                    score=metrics(pred,ref,p95,target_month,lat)
                    rows.append({"gcm":g,"model":GCM_SOURCE_NAMES[g],
                                 "year":year,"scenario":ssp,"lead_days":lead,
                                 "common_target_days":87,"first_target_day":"June 6",
                                 "last_target_day":"August 31",
                                 "source_export_run_id":RUN_IDS[g],
                                 "source_npz_sha256":digest(path),
                                 **score})
        if seen!={(a,b) for a in (2040,2050) for b in ("ssp245","ssp585")}:
            raise ValueError("Missing original scenario/year source")
    if len(rows)!=36:raise ValueError("Expected 3 GCM×4 cases×3 horizons")
    summary=[]
    for g in RUN_IDS:
        for h in HORIZONS:
            cohort=[x for x in rows if x["gcm"]==g and x["lead_days"]==h]
            if len(cohort)!=4:raise ValueError("Missing correlated conditions")
            def mean(name):return sum(x[name] for x in cohort)/4
            summary.append({"gcm":g,"lead_days":h,"correlated_conditions":4,
                            **{"mean_"+m:mean(m) for m in ("recall","fpr","rmse_K","mae_K","bias_K")}})
    target=Path(outdir)
    if target.exists():raise FileExistsError("Refuse to overwrite earlier analysis")
    target.mkdir(parents=True)
    def write(name,entries):
        with (target/name).open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(entries[0]))
            writer.writeheader();writer.writerows(entries)
    write("common_target_87day_persistence_leads_1_3_5_all_conditions.csv",rows)
    write("three_GCM_persistence_leads_1_3_5_descriptive_means.csv",summary)
    manifest={
        "status":STATUS,"independent_GCM_count":3,
        "original_native_export_runs":RUN_IDS,
        "gcm_year_ssp_source_conditions":12,"data_rows":36,
        "horizons_days":list(HORIZONS),"common_target_days":87,
        "first_target":"June 6","last_target":"August 31",
        "same_original_target_support_every_horizon":True,
        "event_minimum_duration_days":3,
        "event_duration_does_not_equal_lead_time":True,
        "uses_persistence_only_no_multilead_fno":True,
        "fno_rollout_completed":False,
        "source_reconstruction_84row_strict_equivalence_pass":False,
        "original_84row_strict_matching":81,
        "uncertainty_inference_performed":False,
        "models_retrained":False,
        "source_tensors_modified":False,
        "note":"A truly multi-lead persistence benchmark using target-minus-horizon observed simulated TAS at every common target. FNO recursively generated multi-lead predictions are NOT present."
    }
    (target/"multilead_persistence_provenance.json").write_text(json.dumps(manifest,indent=2)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for g in RUN_IDS:p.add_argument("--"+g.lower()+"-dir",required=True)
    p.add_argument("--output-dir",required=True)
    a=p.parse_args()
    print(json.dumps(analyze({g:getattr(a,g.lower()+"_dir") for g in RUN_IDS},a.output_dir),indent=2))
