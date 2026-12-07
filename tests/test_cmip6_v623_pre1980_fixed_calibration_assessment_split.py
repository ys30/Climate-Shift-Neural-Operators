"""v6.23 immutable original pre1980 disjoint calibration and assessment cohort checks."""
import pytest
from scripts.audit_cmip6_v623_pre1980_fixed_calibration_assessment_split import (
    CALIBRATION,ASSESSMENT,TRAINING,INSPECTED,audit
)
def test_fixed_1960s_1970s_and_later_windows_are_disjoint():
    assert CALIBRATION==tuple(range(1960,1970))
    assert ASSESSMENT==tuple(range(1970,1980))
    assert TRAINING==tuple(range(1980,2005))
    assert INSPECTED==tuple(range(2005,2015))
    spans=[set(a) for a in (CALIBRATION,ASSESSMENT,TRAINING,INSPECTED)]
    assert all(not a&b for i,a in enumerate(spans) for b in spans[i+1:])
def test_prior_source_must_be_source_authenticated():
    with pytest.raises(ValueError,match="source-only"):
        audit({}, {})
def test_pretrained_past_assessment_is_not_untouched_prospective_future_validation():
    import inspect
    from scripts import audit_cmip6_v623_pre1980_fixed_calibration_assessment_split as mod
    s=inspect.getsource(mod.audit)
    assert '"independent_prospective_validation_claim":False' in s
    assert '"offset_selected":False' in s
    assert '"temperature_chunks_read_in_this_audit":0' in s
    assert '"SSP_future_temperature_chunks_read":0' in s
