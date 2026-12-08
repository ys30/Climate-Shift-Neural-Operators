"""v6.26 preselected 1960s-only FPR policy applied only to 1970s."""
import numpy as np
import pytest
from scripts.evaluate_cmip6_v626_1970s_frozen_selected_offset_internal_assessment import (
    ASSESS,CAL,OFFSETS_K,per_year_event_scores,MONTHS
)

def test_1970s_assessment_and_1960s_selection_disjoint():
    assert ASSESS==tuple(range(1970,1980))
    assert CAL==tuple(range(1960,1970))
    assert set(ASSESS).isdisjoint(CAL)
    assert OFFSETS_K==(-1.,-.5,0.,.5,1.)

def test_preselected_offset_only_and_no_new_P95():
    threshold={m:np.full((1,1),300.) for m in MONTHS}
    observed=np.full((87,5,1,1),299.)
    forecast=observed.copy()
    persistence=observed.copy()
    observed[0,:3]=301.
    forecast[0,:3]=301.
    result=per_year_event_scores(threshold,forecast,persistence,observed,offset=0.)
    assert result["FNO"]["TP"]==3
    assert result["Persistence"]["FN"]==3
    assert result["event_run_between_launches_allowed"] is False

def test_undisclosed_offset_not_on_original_fixed_grid_is_blocked():
    p95={m:np.full((1,1),300.) for m in MONTHS}
    a=np.full((87,5,1,1),300.)
    with pytest.raises(ValueError,match="predeclared"):
        per_year_event_scores(p95,a,a,a,offset=.2)

def test_policy_does_not_hardcode_selected_offset():
    import inspect
    from scripts import evaluate_cmip6_v626_1970s_frozen_selected_offset_internal_assessment as mod
    s=inspect.getsource(mod.run)
    assert 'offset=policy["selected_offset_K"]' in s
    assert "for year in ASSESS" in s
    assert "for year in CAL" not in s
    assert '"other_four_offsets_not_evaluated_on_1970s":True' in s
    assert '"future_SSP_tas_chunks_read":0' in s
