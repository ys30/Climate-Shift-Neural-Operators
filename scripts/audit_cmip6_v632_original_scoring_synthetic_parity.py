"""v6.32 synthetic parity check against original v6.19/v6.26 scoring functions.

No climate data, checkpoint, SSP values or archived inference opened.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity import (
    per_year_event_scores,MONTH_DAY_LABEL,LAUNCHES,MAX_LEAD,MONTHS
)
from scripts.smoke_cmip6_v631_synthetic_future_event_scoring import score

def parity_case(seed=631,offset=0.0):
    rng=np.random.default_rng(seed)
    shape=(LAUNCHES,MAX_LEAD,2,3)
    # Multiple month-specific P95 levels ensure June->July and July->Aug crossings checked.
    p95={6:np.full((2,3),298.),7:np.full((2,3),301.),8:np.full((2,3),304.)}
    month=MONTH_DAY_LABEL[np.arange(LAUNCHES)[:,None]+np.arange(1,MAX_LEAD+1)[None,:]]
    threshold=np.empty(shape,dtype=np.float64)
    for m in MONTHS:threshold[month==m]=p95[m]
    actual=threshold+rng.choice([-2.,-0.1,0.,0.1,2.],size=shape)
    prediction=actual+rng.choice([-1.,-.2,0.,.2,1.],size=shape)
    persistence=actual+rng.choice([-1.,-.2,0.,.2,1.],size=shape)
    legacy=per_year_event_scores(p95,prediction,persistence,actual,offset=offset)
    # Binary exceedance indicators preserve the literal comparison of v6.19:
    # conversion to 0 or 1, then a constant threshold 0.5; never subtract floats
    # near an exactly equal P95 boundary.
    ref=(actual>threshold).reshape(LAUNCHES,MAX_LEAD,-1).astype(float)
    fno=(prediction.astype(np.float64)+offset>threshold).reshape(LAUNCHES,MAX_LEAD,-1).astype(float)
    base=(persistence>threshold).reshape(LAUNCHES,MAX_LEAD,-1).astype(float)
    candidate=score(ref,fno,base,np.full(6,.5))
    for model in ("FNO","Persistence"):
        for count in ("TP","FP","FN","TN"):
            if legacy[model][count]!=candidate[model][count]:
                raise ValueError(f"Source parity failed {model} {count}")
        for old,new in (("recall","Recall"),("precision","Precision"),("false_positive_rate","FPR")):
            if legacy[model][old]!=candidate[model][new]:
                raise ValueError(f"Source parity failed rate {model} {old}")
    return {"offset_K":offset,"synthetic_seed":seed,"source_legacy_exact_count_and_rate_parity":True,
            "month_boundaries_present":bool((month[:,:-1]!=month[:,1:]).any()),
            "rows_per_GCM_year":LAUNCHES*MAX_LEAD*6,
            "FNO_qualified_event_days":legacy["FNO_qualified_event_days"],
            "Persistence_qualified_event_days":legacy["Persistence_qualified_event_days"]}

def run():
    results=[parity_case(seed=s,offset=o) for s in (631,632,633)
             for o in (0.,.5,-.5)]
    return {"status":"v632_SYNTHETIC_ONLY_EXACT_ORIGINAL_V619_EVENT_SCORING_PARITY",
            "synthetic_data_only":True,"future_SSP_TAS_chunks_read":0,
            "Historical_TAS_chunks_read":0,"source_original_v626_real_confusion_replayed":False,
            "new_SSP_skill_established":False,"cases":results}

def main():
    p=argparse.ArgumentParser();p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    d=run();a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(d,indent=2)+"\n")
    print(d["status"],len(d["cases"]),"source-original synthetic parity cases")
if __name__=="__main__":main()
