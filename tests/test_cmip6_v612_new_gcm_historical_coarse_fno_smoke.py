"""v6.12: exact Historical-only source gating, train-only FNO fixed smoke."""
import numpy as np
import pytest
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    SEED,EPOCHS,GRID_TARGETS,TRAIN_YEAR,VALIDATION_YEAR,
    refuse_future_and_verify,downsample_fields
)

def test_frozen_Historical_training_contract():
    assert TRAIN_YEAR==1980 and VALIDATION_YEAR==2005
    assert SEED==11 and EPOCHS==2
    assert GRID_TARGETS=={"CESM2":(24,36),"CNRM-CM6-1":(16,32)}

def test_source_gate_fails_without_original_70_JJA_cohorts():
    with pytest.raises(ValueError,match="source-only"):
        refuse_future_and_verify({}, {}, {})

def test_future_source_exposure_cannot_be_silent():
    src={"status":"v603_BOUNDED_ZARR_CONSOLIDATED_METADATA_SCREEN_ONLY",
         "future_target_values_read":False}
    time={"status":"v604_PUBLIC_ZARR_TIME_COORDINATES_ONLY_NO_TAS_CHUNKS",
          "future_tas_values_read":False}
    hist={"status":"v611_TWO_GCM_ALL_70_HISTORICAL_JJA_COHORTS_NO_FNO",
          "original_full_Historical_JJA_cohorts":70,
          "full_Historical_35_year_JJA_temperature_validated":True,
          "future_SSP_temperature_values_opened":True,
          "new_FNO_trained":False}
    with pytest.raises(ValueError,match="source-only"):
        refuse_future_and_verify(src,time,hist)

def test_real_native_grids_downsample_to_predeclared_coarse():
    pytest.importorskip("torch")
    import torch
    for native,coarse in (((192,288),(24,36)),((128,256),(16,32))):
        x=np.full((93,*native),282,dtype="float32")
        r=downsample_fields(x,coarse)
        assert r.shape==(93,1,*coarse)
        assert torch.allclose(r,torch.full_like(r,282))

def test_coarse_shape_no_implicit_interpolation():
    pytest.importorskip("torch")
    x=np.full((93,127,256),282,dtype="float32")
    with pytest.raises(ValueError,match="exactly pool"):
        downsample_fields(x,(16,32))

def test_forward_backward_uses_real_repo_FNO_architecture():
    pytest.importorskip("torch")
    import torch
    from climate_shift.models import FNO2d
    torch.manual_seed(SEED)
    net=FNO2d(in_channels=1,out_channels=1,width=8,
              modes_y=4,modes_x=4,depth=2)
    z=torch.randn(2,1,16,32)
    loss=(z+net(z)).square().mean()
    loss.backward()
    assert all(torch.isfinite(p.grad).all() for p in net.parameters())
