"""v6.32 direct v6.19 original scoring parity, synthetic-only."""
import numpy as np
from scripts.audit_cmip6_v632_original_scoring_synthetic_parity import parity_case,run
from scripts.evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity import (
    within_horizon_qualifying_days,per_year_event_scores,LAUNCHES
)
from scripts.smoke_cmip6_v631_synthetic_future_event_scoring import qualified

def test_source_parity_across_month_boundaries_and_offsets():
    for s in (631,632,633):
        for o in (-.5,0.,.5):
            z=parity_case(seed=s,offset=o)
            assert z["source_legacy_exact_count_and_rate_parity"]
            assert z["month_boundaries_present"]

def test_source_run_qualification_exact_for_all_binary_patterns():
    # All 2^5 sequences, multiple independent launches and cells.
    bits=np.array([[bool((x>>k)&1) for k in range(5)] for x in range(32)])
    original=within_horizon_qualifying_days(bits[:,:,None,None])
    candidate=qualified(bits[:,:,None])
    assert np.array_equal(original[:,:,:,0],candidate)

def test_no_link_across_independent_windows():
    mask=np.zeros((LAUNCHES,5,1,1),bool)
    mask[0,-2:]=True
    mask[1,:2]=True
    assert not within_horizon_qualifying_days(mask).any()

def test_reproducible_source_parity_report_is_not_real_data():
    report=run()
    assert len(report["cases"])==9
    assert report["future_SSP_TAS_chunks_read"]==0
    assert report["Historical_TAS_chunks_read"]==0
    assert report["source_original_v626_real_confusion_replayed"] is False
    assert report["new_SSP_skill_established"] is False
