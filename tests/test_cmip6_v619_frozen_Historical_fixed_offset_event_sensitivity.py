"""v6.19 source-locked fixed offset sensitivity, no calibration or SSP target."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity import (
    OFFSETS_K,per_year_event_scores,MONTHS,LAUNCHES
)

def test_fixed_offsets_frozen_and_strict():
    assert OFFSETS_K==(-1.0,-0.5,0.0,0.5,1.0)

def test_zero_offset_exact_replay_and_forecast_only_shift():
    threshold={m:np.full((1,1),300.) for m in MONTHS}
    actual=np.full((LAUNCHES,5,1,1),300.,dtype=float)
    pred=actual.copy()
    base=actual.copy()
    actual[0,:3]=300.6
    pred[0,:3]=300.1
    base[0,:3]=300.4
    r0=per_year_event_scores(threshold,pred,base,actual,offset=0.)
    rplus=per_year_event_scores(threshold,pred,base,actual,offset=.5)
    rminus=per_year_event_scores(threshold,pred,base,actual,offset=-1.)
    assert r0['FNO']['TP']==3
    assert rplus['FNO']['TP']==3
    assert rminus['FNO']['TP']==0
    assert r0['Persistence']==rplus['Persistence']==rminus['Persistence']
    assert r0['observed_qualified_event_days']==rplus['observed_qualified_event_days']==3

def test_missing_or_posthoc_offsets_rejected():
    threshold={m:np.full((1,1),300.) for m in MONTHS}
    x=np.full((LAUNCHES,5,1,1),300.)
    with pytest.raises(ValueError,match='predeclared'):
        per_year_event_scores(threshold,x,x,x,offset=.37)

def test_no_event_runs_joined_between_different_launch_origins():
    threshold={m:np.full((1,1),300.) for m in MONTHS}
    obs=np.full((LAUNCHES,5,1,1),290.)
    obs[0,3:5]=301.
    obs[1,:2]=301.
    r=per_year_event_scores(threshold,obs,obs,obs,offset=0.)
    assert r['observed_qualified_event_days']==0
