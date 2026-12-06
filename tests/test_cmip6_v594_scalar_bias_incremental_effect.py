"""v5.94 regression: incremental bias only, same original model seed/year."""
import numpy as np
import pytest
from scripts.analyze_cmip6_v594_scalar_bias_incremental_effect import compare, METRICS
from scripts.sensitivity_cmip6_v593_three_gcm_leave_one_year_out import (
    GCM_CELLS, MODELS
)

def fixture():
    result={}
    for gcm in GCM_CELLS:
        base=np.asarray([[4000.+y*3, 8+y, 2, 14, 550] for y in range(10)],dtype=float)
        result[gcm]={
            MODELS[0]:[base.copy()],
            MODELS[1]:[base.copy()+[50,0,0,0,0] for _ in range(3)],
            MODELS[2]:[base.copy()+[-50,0,0,0,0] for _ in range(3)],
        }
    return result

def test_matching_same_seeds_years_is_required():
    a=fixture()
    rows=compare(a,iterations=120,random_seed=3)
    assert len(rows)==12
    assert set(x["metric"] for x in rows)==set(METRICS)
    assert all(x["fixed_original_seed_count"]==3 for x in rows)
    assert all(x["future_SSP_data_read"] is False for x in rows)
    assert all(x["bias_parameter_refitted_from_1970s"] is False for x in rows)
    assert all(x["point_delta"]<0 for x in rows if x["metric"]=="RMSE_K")
    assert all(x["point_delta"]==pytest.approx(0) for x in rows if x["metric"]!="RMSE_K")

def test_identical_corrected_and_uncorrected_are_exact_zero():
    a=fixture()
    for gcm in a:
        a[gcm][MODELS[2]]=[x.copy() for x in a[gcm][MODELS[1]]]
    rows=compare(a,iterations=120,random_seed=5)
    assert all(r["point_delta"]==pytest.approx(0) for r in rows)
    assert all(r["paired_year_95pct_lower"]==pytest.approx(0) for r in rows)
    assert all(r["paired_year_95pct_upper"]==pytest.approx(0) for r in rows)

def test_three_fixed_seed_pairs_required():
    a=fixture()
    a["CAMS"][MODELS[2]].pop()
    with pytest.raises(ValueError,match="Exactly 3 matched"):
        compare(a,iterations=120)
