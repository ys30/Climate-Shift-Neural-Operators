"""Event false-negative decomposition: local nonexceedance versus run break."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v646_event_fn_partition import summarize,decompose_fno_false_negatives,reconcile

def test_partition_two_distinct_miss_types_and_exact_annual_replay():
    shape=(87,5,2,2)
    t=np.full(shape,300.,dtype=np.float32)
    t[:,:,0,0]=306.
    t[:,:,0,1]=306.
    f=t.copy()
    # Lead 2 at cell 0 below P95; truth event misses local exceedance.
    f[:,1,0,0]=304.
    # Cell 1: only forecast lead 3 hot (streak length=1).
    f[:,0,0,1]=304.;f[:,1,0,1]=304.;f[:,3,0,1]=304.;f[:,4,0,1]=304.
    p=t.copy()
    q={m:np.full((2,2),305.) for m in (6,7,8)}
    rows=summarize(f,p,t,q)
    assert sum(x["FNO_FN_same_day_at_or_below_P95"] for x in rows)>0
    assert sum(x["FNO_FN_same_day_above_P95_run_break"] for x in rows)>0
    assert sum(x["FNO_FN_run_break_streak_length_1"] for x in rows)>0
    for x in rows:
        assert x["FNO_FN"]==x["FNO_FN_same_day_at_or_below_P95"]+x["FNO_FN_same_day_above_P95_run_break"]
        assert x["FNO_FN_same_day_above_P95_run_break"]==x["FNO_FN_run_break_streak_length_1"]+x["FNO_FN_run_break_streak_length_2"]
        for b in range(4):
            assert x[f"event_margin_bin{b}_FNO_missed"]==x[f"event_margin_bin{b}_FNO_FN_below"]+x[f"event_margin_bin{b}_FNO_FN_run_break"]
    original={"denominator":87*5*4,"truth_event_days":sum(x["truth_event_positive"] for x in rows)}
    for m in ("FNO","Persistence"):
        original[m]={k:sum(x[f"{m}_{k}"] for x in rows) for k in ("TP","FP","FN","TN")}
        original[f"five_day_mean_RMSE_{m}_K"]=float(np.sqrt(np.mean([z[f"{m}_RMSE_K"]**2 for z in rows])))
    reconcile(rows,original)

def test_strict_equal_P95_and_no_cross_origin_joining():
    t=np.full((87,5,1,1),306.,dtype=np.float32)
    f=np.full_like(t,305.)
    f[:,0:2]=306.
    q=np.full_like(t,305.,dtype=np.float64)
    obs,pred,miss,below,broken,length=decompose_fno_false_negatives(t,f,q)
    assert np.all(obs)
    assert int(broken.sum())==87*2
    assert int(below.sum())==87*3
    assert np.all(length[:,0:2]==2)
    assert not pred.any()
    with pytest.raises(ValueError):
        decompose_fno_false_negatives(t[:86],f,q)
