"""v6.47 source-only conditional temperature statistics tests."""
import json
import numpy as np
import pytest
from scripts.audit_cmip6_v647_conditional_bias import rate_ci,validate,audit

def test_bootstrap_reproducible_calendar_year_mean_and_undefined_guard():
    ids=np.random.default_rng(47).integers(0,10,size=(200,10))
    a=rate_ci([2]*10,[2]*10,ids)
    assert a[0]==1 and a[1]==1 and a[2]==1 and a[3]==200
    assert rate_ci([0]*10,[0]*10,ids)==(None,None,None,0)
    with pytest.raises(ValueError):
        rate_ci([1]+[0]*9,[1]+[0]*9,np.full((200,10),1))

def test_reject_missing_original_science_claims():
    with pytest.raises(ValueError):
        validate(json.dumps({"status":"v647_ORIGINAL_HISTORICAL_CONDITIONAL_EVENT_TEMPERATURE_MARGIN_DIAGNOSTICS_NOT_BLIND","rows":[]}).encode())
    with pytest.raises(ValueError):
        audit(b"{}",reps=200)
