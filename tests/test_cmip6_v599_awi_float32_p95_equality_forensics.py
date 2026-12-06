"""v5.99 float32 P95 equality diagnosis must not change source policy."""
import numpy as np
import pytest
from scripts.audit_cmip6_v599_awi_float32_p95_equality_forensics import (
    original_and_tied_metrics,within
)

def source():
    actual=np.full((91,2,3),299.,dtype=np.float32)
    pred=np.full_like(actual,299.)
    p95=np.full_like(actual,300.)
    lat=np.asarray([33.,44.])
    actual[10:15,0,0]=301.
    pred[10:15,0,0]=301.
    # A single exact float32 P95 equality in a long predicted-hot run;
    # one ULP up can add this day to the qualified event-day mask.
    pred[20:23,1,1]=301.
    pred[21,1,1]=300.
    return pred,actual,p95,lat

def test_float32_exact_equality_is_not_hot_in_strict_original():
    pred,actual,th,lat=source()
    before=pred.copy()
    strict,alternate,ties=original_and_tied_metrics(pred,actual,th,lat)
    assert len(ties)==1
    assert strict.fp < alternate.fp
    np.testing.assert_array_equal(pred,before)
    assert strict.tp==pytest.approx(alternate.tp)
    assert strict.fn==pytest.approx(alternate.fn)

def test_one_float32_ulp_does_not_relabel_non_tied_or_change_threshold():
    pred,actual,th,lat=source()
    orig_pred=pred.copy()
    orig_p95=th.copy()
    strict,other,tied=original_and_tied_metrics(pred,actual,th,lat)
    assert strict.fp<other.fp
    np.testing.assert_array_equal(orig_pred,pred)
    np.testing.assert_array_equal(orig_p95,th)
    assert np.nextafter(np.float32(300.),np.float32("inf"))>np.float32(300.)

def test_nonfinite_source_rejected():
    pred,actual,th,lat=source()
    pred[0,0,0]=np.nan
    with pytest.raises(ValueError,match="Nonfinite"):
        original_and_tied_metrics(pred,actual,th,lat)

def test_abs_tolerance_never_increases_for_legacy_source_gate():
    pred,actual,th,lat=source()
    _,alternate,_=original_and_tied_metrics(pred,actual,th,lat)
    old={"TP_area":alternate.tp,"FP_area":alternate.fp,"FN_area":alternate.fn,
         "TN_area":alternate.tn,"true_positive_rate":alternate.recall,
         "precision":alternate.precision,"false_positive_rate":alternate.fpr}
    assert within(old,alternate,"FP_area")
    old["FP_area"]+=0.1
    assert not within(old,alternate,"FP_area")
