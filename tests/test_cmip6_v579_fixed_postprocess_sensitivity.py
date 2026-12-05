import numpy as np
import pytest
from scripts.run_cmip6_v579_fixed_postprocess_sensitivity import apply_fixed,TRANSFORMS

def test_original_untouched_bitwise():
    arr=np.array([278.,280.,284.],dtype=np.float32)
    got=apply_fixed(arr,280.,0.,1.)
    assert np.array_equal(got,arr)

def test_predeclared_independent_shift_and_amplitude():
    a=np.array([278.,280.,284.],dtype=np.float32)
    shifted=apply_fixed(a,280.,0.5,1.)
    amplified=apply_fixed(a,280.,0.,1.1)
    both=apply_fixed(a,280.,0.5,1.1)
    np.testing.assert_allclose(shifted,a+0.5,rtol=0,atol=1e-5)
    np.testing.assert_allclose(amplified,np.array([277.8,280.,284.4]),atol=3e-5,rtol=0)
    np.testing.assert_allclose(both,amplified+0.5,atol=3e-5,rtol=0)

def test_only_four_predeclared_arms_and_no_future_calibration():
    assert set(TRANSFORMS)=={
      "untouched","fixed_plus_0p5K","fixed_historical_amp_1p1x",
      "fixed_plus_0p5K_and_amp_1p1x"}
    with pytest.raises(ValueError):
        apply_fixed(np.ones(2,dtype=np.float32)*280.,280.,1.,1.)
    with pytest.raises(ValueError):
        apply_fixed(np.ones(2,dtype=np.float32)*280.,280.,0.,1.5)
    with pytest.raises(ValueError):
        apply_fixed(np.array([np.nan],dtype=np.float32),280.,0.,1.)
