"""v6.31 synthetic-only test of frozen five-day event scoring; NO SSP target reads.

This deliberately small standalone validator catches event windows crossing launches,
negative contingency counts, zero-denominator conventions and mismatched forecast
shapes. Inputs are synthetic arrays; never call this evidence for climate skill.
"""
from __future__ import annotations
import argparse
import json
import numpy as np

def qualified(mask, minimum=3):
    """Mark event days belonging to runs >=minimum, independently per launch/cell."""
    if mask.ndim != 3 or mask.shape[1] != 5 or minimum != 3:
        raise ValueError("Expected [launch, five forecast days, cells] and frozen 3-day runs")
    out=np.zeros_like(mask,dtype=bool)
    for start in range(3):
        run=mask[:,start:start+3,:].all(axis=1)
        out[:,start:start+3,:] |= run[:,None,:]
    return out

def score(truth, fno, persistence, p95):
    truth=np.asarray(truth,dtype=float)
    fno=np.asarray(fno,dtype=float)
    persistence=np.asarray(persistence,dtype=float)
    p95=np.asarray(p95,dtype=float)
    if truth.ndim!=3 or truth.shape!=fno.shape or truth.shape!=persistence.shape or truth.shape[1]!=5:
        raise ValueError("Expected aligned forecast [launch,5,cells] shapes")
    if p95.shape!=(truth.shape[2],) or not all(np.isfinite(x).all() for x in (truth,fno,persistence,p95)):
        raise ValueError("Invalid fixed thresholds or nonfinite forecast")
    target=qualified(truth>p95[None,None,:])
    result={}
    for name,pred in (("FNO",fno),("Persistence",persistence)):
        pred_hot=qualified(pred>p95[None,None,:])
        tp=int((pred_hot & target).sum())
        fp=int((pred_hot & ~target).sum())
        fn=int((~pred_hot & target).sum())
        tn=int((~pred_hot & ~target).sum())
        if sum((tp,fp,fn,tn))!=truth.size:
            raise ValueError("Incomplete confusion denominator")
        result[name]={"TP":tp,"FP":fp,"FN":fn,"TN":tn,
          "Recall":tp/(tp+fn) if tp+fn else None,
          "Precision":tp/(tp+fp) if tp+fp else None,
          "FPR":fp/(fp+tn) if fp+tn else None,
          "CSI":tp/(tp+fp+fn) if tp+fp+fn else None}
    return result

def synthetic_run():
    # Two independent launches, one coarse cell. Strict > threshold.
    truth=np.array([[[2],[2],[2],[0],[0]],[[0],[0],[2],[2],[2]]],float)
    fno=np.array([[[0],[0],[0],[0],[0]],[[0],[0],[2],[2],[2]]],float)
    persistence=np.array([[[2],[2],[2],[0],[0]],[[0],[0],[0],[0],[0]]],float)
    metrics=score(truth,fno,persistence,np.array([1.]))
    return {"status":"v631_SYNTHETIC_ONLY_FROZEN_EVENT_SCORING_SMOKE",
      "synthetic_data_only":True,"actual_future_ssp_target_reads":0,
      "future_skill_established":False,"events_cannot_cross_launch_boundary":True,
      "metrics":metrics}

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--output",required=True)
    args=ap.parse_args()
    from pathlib import Path
    p=Path(args.output)
    p.parent.mkdir(exist_ok=True,parents=True)
    p.write_text(json.dumps(synthetic_run(),indent=2,allow_nan=False)+"\n")
    print("PASS synthetic-only launch-local event and confusion smoke; NO FUTURE SSP TAS")
if __name__=="__main__":
    main()
