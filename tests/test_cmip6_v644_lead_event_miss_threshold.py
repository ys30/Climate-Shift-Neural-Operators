"""Synthetic five-day forecasts verify lead metrics and archived reconciliation."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v644_lead_event_miss_threshold import summarize,reconcile,threshold_for_targets

def test_leadwise_replay_and_margin_partition():
    shape=(87,5,2,2)
    true=np.full(shape,301.,dtype=np.float32)
    true[:,0:3,0,0]=306.
    fno=true.copy();fno[:,1,0,0]=304.
    persist=true.copy()
    p95={6:np.full((2,2),305.),7:np.full((2,2),305.),8:np.full((2,2),305.)}
    rows=summarize(fno,persist,true,p95)
    assert len(rows)==5
    assert sum(r["FNO_FN"] for r in rows)>0
    assert sum(r["truth_event_positive"] for r in rows)==87*3
    assert sum(r["event_margin_bin2_positive"] for r in rows)==87*3
    assert sum(r["event_margin_bin2_FNO_missed"] for r in rows)>0
    original={"denominator":87*5*4,"truth_event_days":sum(x["truth_event_positive"] for x in rows)}
    for model in ("FNO","Persistence"):
        original[model]={k:sum(x[f"{model}_{k}"] for x in rows) for k in ("TP","FP","FN","TN")}
        original[f"five_day_mean_RMSE_{model}_K"]=float(np.sqrt(np.mean([r[f"{model}_RMSE_K"]**2 for r in rows])))
    reconcile(rows,original)
    original["FNO"]["FN"]+=1
    with pytest.raises(ValueError,match="confusion"):
        reconcile(rows,original)

def test_no_wrong_shapes():
    with pytest.raises(ValueError):
        threshold_for_targets({6:np.ones((2,2)),7:np.ones((2,2)),8:np.ones((2,2))},(86,5,2,2))
