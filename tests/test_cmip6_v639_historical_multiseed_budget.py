"""Contract tests before any new Historical training source read."""
import pytest
from scripts.train_cmip6_v639_historical_multiseed_budget import fixed_plan,SEEDS,EPOCHS
from scripts.train_cmip6_v613_full_historical_jja_fixed_coarse_fno import TRAIN_YEARS,VALID_YEARS

def test_original_years_separate_and_three_seeds_two_budgets():
    assert len(TRAIN_YEARS)==25 and set(TRAIN_YEARS)==set(range(1980,2005))
    assert len(VALID_YEARS)==10 and set(VALID_YEARS)==set(range(2005,2015))
    assert not (set(TRAIN_YEARS)&set(VALID_YEARS))
    assert not (set(TRAIN_YEARS)|set(VALID_YEARS))&set(range(1970,1980))
    assert SEEDS==(11,23,37)
    assert EPOCHS==(2,6)
    assert len(fixed_plan())==6
    assert len(set(fixed_plan()))==6

def test_cannot_posthoc_change_budget_or_seed():
    with pytest.raises(ValueError,match="Predeclared"):
        fixed_plan((11,23,99),EPOCHS)
    with pytest.raises(ValueError,match="Predeclared"):
        fixed_plan(SEEDS,(2,12))
