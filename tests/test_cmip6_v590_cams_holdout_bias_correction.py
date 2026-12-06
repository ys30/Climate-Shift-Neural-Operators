import numpy as np
import pytest
from scripts.evaluate_cmip6_v590_cams_holdout_bias_correction import (
    bias_fit,validation_metrics
)

def test_single_global_fit_only_bias_K():
    truth=np.full((10,87,23,23),283.,dtype=np.float32)
    pred=truth-0.8
    lat=np.linspace(25,49,23)
    assert bias_fit(pred,truth,lat)==pytest.approx(0.8,abs=2e-5)
    with pytest.raises(ValueError,match="geometry"):
        bias_fit(pred[:9],truth,lat)

def test_1970s_qualification_evaluated_by_year_not_across_summer_boundaries():
    true=np.full((10,87,23,23),300.,dtype=np.float32)
    true[:,10:15]+=5.
    p95=np.full((12,23,23),302.,dtype=np.float32)
    months=np.tile(np.array([6]*25+[7]*31+[8]*31),(10,1))
    lat=np.linspace(25,49,23)
    d=validation_metrics(true,true,p95,months,lat)
    assert d["weighted_qualified_event_recall"]==pytest.approx(1.)
    assert d["weighted_qualified_event_FPR"]==pytest.approx(0.)
    assert d["weighted_qualified_event_CSI"]==pytest.approx(1.)
    assert d["weighted_true_run_fully_omitted_fraction"]==pytest.approx(0.)
    assert d["weighted_true_run_interior_3day_retention_fraction"]==pytest.approx(1.)
    assert d["RMSE_across_all_10years_K"]==pytest.approx(0.)
    gone=np.full_like(true,300.)
    dm=validation_metrics(gone,true,p95,months,lat)
    assert dm["weighted_true_run_fully_omitted_fraction"]==pytest.approx(1.)
    assert dm["weighted_qualified_event_recall"]==pytest.approx(0.)
