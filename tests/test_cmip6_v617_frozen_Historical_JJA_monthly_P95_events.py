"""E1 v6.17 training-only P95 and independent per-launch event run tests."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v617_frozen_Historical_JJA_monthly_P95_events import (
    training_monthly_p95,within_horizon_qualifying_days,
    per_year_event_scores,confusion_for_hotdays,LAUNCHES,TRAIN_YEARS,MONTHS
)

def test_train_only_monthly_p95_distinguishes_months_and_rejects_missing_year():
    vals={}
    for y in TRAIN_YEARS:
        v=np.stack([np.full((2,3),float(m),dtype=np.float32)
                    for m in ([270]*30+[280]*31+[290]*31)])
        vals[y]=v
    p=training_monthly_p95(vals)
    assert set(p)==set(MONTHS)
    assert all(np.allclose(p[m],t) for m,t in ((6,270),(7,280),(8,290)))
    vals.pop(1980)
    with pytest.raises(ValueError,match="1980-2004"):
        training_monthly_p95(vals)

def test_three_consecutive_exceedance_qualifies_all_three_days_no_cross_launch():
    ex=np.zeros((2,5,1,1),dtype=bool)
    ex[0,2:5,0,0]=True
    ex[1,0:2,0,0]=True
    out=within_horizon_qualifying_days(ex)
    assert out[0,:,0,0].tolist()==[False,False,True,True,True]
    assert out[1,:,0,0].tolist()==[False]*5

def test_strict_greater_than_p95_no_tie_false_event():
    p95={m:np.full((1,1),300.) for m in MONTHS}
    actual=np.full((LAUNCHES,5,1,1),300.)
    fno=actual.copy()
    persistent=actual.copy()
    r=per_year_event_scores(p95,fno,persistent,actual)
    assert r["observed_qualified_event_days"]==0
    assert r["FNO"]["TP"]==0 and r["FNO"]["FP"]==0
    assert r["FNO"]["recall"] is None
    assert r["FNO"]["precision"] is None
    assert r["FNO"]["TN"]==LAUNCHES*5

def test_true_three_day_hot_run_and_predicted_event_recall():
    p95={m:np.full((1,2),300.) for m in MONTHS}
    actual=np.full((LAUNCHES,5,1,2),280.)
    fno=actual.copy()
    persistence=actual.copy()
    actual[0,0:3,0,0]=301.
    fno[0,0:3,0,0]=302.
    r=per_year_event_scores(p95,fno,persistence,actual)
    assert r["observed_qualified_event_days"]==3
    assert r["FNO"]["TP"]==3 and r["FNO"]["FN"]==0
    assert r["FNO"]["recall"]==1.
    assert r["Persistence"]["TP"]==0 and r["Persistence"]["FN"]==3

def test_confusion_cannot_misalign():
    with pytest.raises(ValueError,match="mismatch"):
        confusion_for_hotdays(np.zeros((2,3,1,1),dtype=bool),
                              np.zeros((3,3,1,1),dtype=bool))

def test_incomplete_launch_horizon_rejected():
    p95={m:np.full((1,1),300.) for m in MONTHS}
    invalid=np.full((LAUNCHES-1,5,1,1),300.)
    with pytest.raises(ValueError,match="origins"):
        per_year_event_scores(p95,invalid,invalid,invalid)
