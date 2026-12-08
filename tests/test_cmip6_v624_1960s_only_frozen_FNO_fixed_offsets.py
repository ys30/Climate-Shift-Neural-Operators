"""v6.24: 1960s only, source locked fixed-offset event forecast tests."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v624_1960s_only_frozen_FNO_fixed_offsets import (
    CALIBRATION_YEARS,ASSESSMENT_SEALED,OFFSETS_K,
    per_year_event_scores,MONTHS,LAUNCHES
)

def test_1960s_only_and_reserved_1970s_are_disjoint():
    assert CALIBRATION_YEARS==tuple(range(1960,1970))
    assert ASSESSMENT_SEALED==tuple(range(1970,1980))
    assert not set(CALIBRATION_YEARS)&set(ASSESSMENT_SEALED)
    assert OFFSETS_K==(-1.,-.5,0.,.5,1.)

def test_frozen_original_threshold_and_persistence_unchanged():
    p95={month:np.full((1,1),300.) for month in MONTHS}
    target=np.full((LAUNCHES,5,1,1),299.)
    forecast=target.copy()
    persist=target.copy()
    target[0,:3]=301.
    forecast[0,:3]=300.4
    a=per_year_event_scores(p95,forecast,persist,target,offset=0.)
    b=per_year_event_scores(p95,forecast,persist,target,offset=+.5)
    assert a['FNO']['TP']==3
    assert b['FNO']['TP']==3
    assert a['Persistence']==b['Persistence']
    assert a['observed_qualified_event_days']==b['observed_qualified_event_days']==3

def test_posthoc_offset_not_in_fixed_grid_is_refused():
    p95={month:np.full((1,1),300.) for month in MONTHS}
    fields=np.full((LAUNCHES,5,1,1),300.)
    with pytest.raises(ValueError,match="predeclared"):
        per_year_event_scores(p95,fields,fields,fields,offset=.15)
