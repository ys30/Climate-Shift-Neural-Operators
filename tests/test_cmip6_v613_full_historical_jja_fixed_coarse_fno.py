"""v6.13: full 1980–2004 JJA training and fixed Historical validation gates."""
import pytest
from scripts.train_cmip6_v613_full_historical_jja_fixed_coarse_fno import (
    TRAIN_YEARS,VALID_YEARS,fit_from_coarse
)
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    EPOCHS,SEED,GRID_TARGETS
)

def test_full_period_and_year_boundary_disjoint():
    assert TRAIN_YEARS==tuple(range(1980,2005))
    assert VALID_YEARS==tuple(range(2005,2015))
    assert len(TRAIN_YEARS)==25 and len(VALID_YEARS)==10
    assert set(TRAIN_YEARS).isdisjoint(VALID_YEARS)
    assert EPOCHS==2 and SEED==11

def test_each_model_has_original_fixed_coarse_grid():
    assert GRID_TARGETS=={"CESM2":(24,36),"CNRM-CM6-1":(16,32)}

def test_no_acceptance_of_partial_years_as_full_train(tmp_path):
    torch=pytest.importorskip("torch")
    import torch
    x=torch.full((24,93,1,16,32),280.)
    y=torch.full((10,93,1,16,32),280.)
    with pytest.raises(ValueError,match="25 training"):
        fit_from_coarse("CNRM-CM6-1",x,y,tmp_path)

def test_no_acceptance_of_missing_validation_summer(tmp_path):
    torch=pytest.importorskip("torch")
    import torch
    x=torch.full((25,93,1,16,32),280.)
    y=torch.full((9,93,1,16,32),280.)
    with pytest.raises(ValueError,match="10 validation"):
        fit_from_coarse("CNRM-CM6-1",x,y,tmp_path)

def test_prior_Historical_validation_not_called_blind():
    # This is a regression on the source-declared research design,
    # and must not imply that 2005 is an untouched holdout.
    import inspect
    from scripts import train_cmip6_v613_full_historical_jja_fixed_coarse_fno as mod
    code=inspect.getsource(mod.run)
    assert '"blind_Historical_validation_claim":False' in code
    assert '"SSP_future_TAS_chunks_read":0' in code
    assert '"validation_2005_already_seen_in_earlier_pilots":True' in code
