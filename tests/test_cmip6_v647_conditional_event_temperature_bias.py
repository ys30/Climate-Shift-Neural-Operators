"""Conditional event error/margin measurements preserve original FNO FN categories."""
import numpy as np
from scripts.evaluate_cmip6_v647_conditional_event_temperature_bias import summarize,reconcile

def test_true_qualified_event_conditional_temperature_means_and_FN_partition():
    t=np.full((87,5,2,2),300.,dtype=np.float32)
    t[:,:,0,0]=307.
    t[:,:,0,1]=307.
    f=t.copy()
    f[:,:,0,0]=304.
    f[:,:,0,1]=307.
    f[:,0:2,0,1]=304.
    p=t.copy()
    q={month:np.full((2,2),305.) for month in (6,7,8)}
    rows=summarize(f,p,t,q)
    assert len(rows)==5
    assert sum(r["cond_event_count"] for r in rows)==2*87*5
    assert sum(r["cond_FN_count"] for r in rows)>0
    for r in rows:
        assert r["cond_event_count"]==r["truth_event_positive"]
        assert r["cond_FN_count"]==r["FNO_FN"]
        assert r["cond_FN_below_count"]==r["FNO_FN_same_day_at_or_below_P95"]
        assert r["cond_FN_run_break_count"]==r["FNO_FN_same_day_above_P95_run_break"]
        assert r["cond_FN_below_count"]+r["cond_FN_run_break_count"]==r["FNO_FN"]
        assert np.isfinite(r["cond_event_FNO_error_sum_K"])
        assert np.isfinite(r["cond_event_FNO_margin_sum_K"])
    d={"denominator":87*5*4,"truth_event_days":sum(r["truth_event_positive"] for r in rows)}
    for model in ("FNO","Persistence"):
        d[model]={k:sum(r[f"{model}_{k}"] for r in rows) for k in ("TP","FP","FN","TN")}
        d[f"five_day_mean_RMSE_{model}_K"]=float(np.sqrt(np.mean([r[f"{model}_RMSE_K"]**2 for r in rows])))
    reconcile(rows,d)

def test_condition_only_on_truth_qualified_not_all_hot_individual_days():
    t=np.full((87,5,1,1),300.,dtype=np.float32)
    t[:,2,0,0]=310.
    f=t.copy()
    q={month:np.full((1,1),305.) for month in (6,7,8)}
    rows=summarize(f,f,t,q)
    assert sum(r["cond_event_count"] for r in rows)==0
    assert sum(r["cond_FN_count"] for r in rows)==0
