"""Synthetic unit tests only; they are NOT evidence of climate model skill."""
import numpy as np
import pytest
from scripts.cmip6_v568_threshold_kernel import (
    qualifying_event_days, event_confusion, assert_nonoverlapping_dates,
    select_historical_offset, OperatingPoint,
)

def test_qualifying_runs_and_no_day_boundary_wrap():
    x = np.array([1, 1, 0, 1, 1, 1, 1, 0, 1, 1], bool)[:, None, None]
    got = qualifying_event_days(x).ravel().tolist()
    assert got == [False, False, False, True, True, True, True, False, False, False]

def test_shift_must_regenerate_three_day_runs():
    ref = np.full((91, 2, 2), 290.0)
    pred = ref.copy()
    th = np.full_like(ref, 300.0)
    ref[7:10, 0, 0] = 301.0
    pred[7:10, 0, 0] = [301.0, 299.6, 301.0]
    unshifted = event_confusion(ref, pred, th, np.array([0.0, 60.0]))
    shifted = event_confusion(ref, pred, th, np.array([0.0, 60.0]), offset_kelvin=0.5)
    assert unshifted.tp == 0.0 and unshifted.fn == 3.0
    assert shifted.tp == 3.0 and shifted.fn == 0.0
    assert shifted.fpr == 0.0

def test_original_cos_lat_weights():
    ref = np.full((91, 2, 1), 295.0)
    pred = ref.copy()
    th = np.full_like(ref, 300.0)
    ref[5:8, :, 0] = 301.0
    pred[5:8, 0, 0] = 301.0
    op = event_confusion(ref, pred, th, [0.0, 60.0])
    assert np.isclose(op.tp, 3.0)
    assert np.isclose(op.fn, 1.5)
    assert np.isclose(op.recall, 2/3)

def test_fpr_not_false_discovery_rate():
    op = OperatingPoint(tp=3.0, fp=2.0, fn=1.0, tn=94.0)
    assert np.isclose(op.fpr, 2/96)
    assert np.isclose(1-op.precision, 2/5)

def test_partition_overlap_and_chronological_gate():
    assert_nonoverlapping_dates(["1990"], ["1995"], ["2000"], ["2040"])
    with pytest.raises(ValueError, match="LEAKAGE"):
        assert_nonoverlapping_dates(["1990"], ["1995"], ["1995"], ["2040"])
    with pytest.raises(ValueError, match="chronological"):
        assert_nonoverlapping_dates(["2000"], ["1995"], ["2010"], ["2040"])

def test_historical_fpr_budget_and_tie_break():
    offsets = [-0.5, 0.0, 0.5]
    ops = [OperatingPoint(5, 0, 5, 90), OperatingPoint(8, 1, 2, 89),
           OperatingPoint(9, 10, 1, 80)]
    offset, op = select_historical_offset(offsets, ops, fpr_budget=0.05)
    assert offset == 0 and op.tp == 8
    with pytest.raises(ValueError, match="BLOCKED"):
        select_historical_offset([0.5], [ops[-1]], fpr_budget=0.05)

def test_new_event_kernel_matches_original_cams_run_mask_for_random_summers():
    # The original production implementation is the v5.20 CAMS run_mask,
    # reused by AWI v5.34, BCC v5.35 and CAMS v5.36 source audits.
    from scripts.evaluate_cmip6_v520_cams_contiguous_summer import run_mask
    from scripts.cmip6_v568_threshold_kernel import qualifying_event_days
    rng=np.random.default_rng(568)
    for min_days in (2,3,5):
        for probability in (0.03,0.20,0.50,0.95):
            data=rng.random((91,5,7))<probability
            assert np.array_equal(qualifying_event_days(data,min_days),
                                  run_mask(data,min_length=min_days))
    for start in (0,1,87,88):
        data=np.zeros((91,2,2),dtype=bool)
        data[start:start+3,0,0]=True
        assert np.array_equal(qualifying_event_days(data,3),
                              run_mask(data,min_length=3))

def test_original_checkpoint_selection_2005_2014_cannot_be_calibration():
    from scripts.cmip6_v568_threshold_kernel import assert_calibration_not_checkpoint_selected
    train=list(range(1980,2005))
    selected=list(range(2005,2015))
    with pytest.raises(ValueError,match="checkpoint selection"):
        assert_calibration_not_checkpoint_selected([2008],train,selected)
    with pytest.raises(ValueError,match="model training"):
        assert_calibration_not_checkpoint_selected([1999],train,selected)
    assert_calibration_not_checkpoint_selected([1977,1978,1979],train,selected)
    with pytest.raises(ValueError,match="requires explicit"):
        assert_calibration_not_checkpoint_selected([],train,selected)
