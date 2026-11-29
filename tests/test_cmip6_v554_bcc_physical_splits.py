"""E1 v5.54 native BCC physical forecast gaps independent of episode assignment."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v554_bcc_physical_splits import (
    run_stats,diagnostic,analyze,STATUS)
from scripts.evaluate_cmip6_v547_bcc_matching_robustness import diagnostic_robust

def test_bcc_native_no_leap_gap_and_matching_edge_separation():
    y=np.full((91,1,23,23),290.,dtype=np.float32);p=y.copy()
    y[10:20,0,7,7]=310.
    p[10:14,0,7,7]=310.;p[15:20,0,7,7]=310.
    lat=np.linspace(25,50,23);months=np.full(91,6,dtype=int)
    p95=np.full((12,23,23),300.,dtype=float)
    d=diagnostic(p,y,months,p95,lat)
    assert d['physical_internal_gap_fraction']==pytest.approx(1)
    assert d['physical_strict_split_fraction']==pytest.approx(1)
    for policy,key in (("optimal_0","strict_candidate_multi_link_fraction"),
                       ("optimal_shift1","relaxed_candidate_multi_link_fraction")):
        z=diagnostic_robust(p,y,months,p95,lat,policy)
        assert d[key]==pytest.approx(z['fragmentation_rate'])

def test_original_bcc_frozen_inventory_gate():
    with pytest.raises(ValueError,match="18 original BCC"):
        analyze({"checkpoints":{},"checkpoint_sha_by_model":{}},{},{},{})

def test_bcc_status_and_cold_gap_facts():
    assert "BCC" in STATUS and "physical" in STATUS
    t=np.zeros(91,bool);f=t.copy();t[10:20]=1;f[11:13]=1;f[17:19]=1
    r=run_stats(t,f)
    assert r["internal_gap_days"]==4 and r["strict_split"]==0
