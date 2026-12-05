import pytest
from scripts.evaluate_cmip6_v581_leave_one_gcm_out_fixed_policy import choose_policy

def record(r,f,e):
    return {"recall":r,"fpr":f,"rmse_K":e}

def test_select_only_from_two_training_sources_and_holdout_untouched():
    a={"untouched":record(.50,.10,3.0),
       "fixed_plus_0p5K":record(.65,.18,3.03),
       "fixed_historical_amp_1p1x":record(.84,.40,3.5),
       "fixed_plus_0p5K_and_amp_1p1x":record(.88,.49,3.8)}
    train={"a":a,"b":a}
    result,all_options=choose_policy(train)
    assert result["arm"]=="fixed_plus_0p5K"
    assert len(all_options)==4
    assert sum(x["feasible"] for x in all_options)==2

def test_strict_train_rmse_cap_and_tiebreak_prefer_untouched():
    a={"untouched":record(.50,.10,3.),
       "fixed_plus_0p5K":record(.55,.15,3.),
       "fixed_historical_amp_1p1x":record(.9,.05,3.10001),
       "fixed_plus_0p5K_and_amp_1p1x":record(.99,.05,4.)}
    selected,options=choose_policy({"a":a,"b":a})
    assert selected["arm"]=="untouched"
    assert options[2]["feasible"] is False

def test_requires_exactly_two_selection_gcms():
    a={"untouched":record(.5,.1,3.)}
    with pytest.raises(ValueError):
        choose_policy({"a":a})
