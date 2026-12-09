import numpy as np
import pytest
from scripts.smoke_cmip6_v631_synthetic_future_event_scoring import qualified,score,synthetic_run

def test_run_local_three_days_not_joined_across_launches():
    mask=np.array([[[0],[0],[0],[1],[1]],[[1],[1],[0],[0],[0]]],dtype=bool)
    assert not qualified(mask).any()

def test_strict_above_threshold_and_counts():
    truth=np.array([[[1],[2],[2],[2],[1]]],float)
    model=np.array([[[1],[2],[2],[2],[1]]],float)
    low=np.zeros_like(model)
    a=score(truth,model,low,np.array([1.]))
    assert (a["FNO"]["TP"],a["FNO"]["TN"])==(3,2)
    assert a["FNO"]["Recall"]==1.
    assert a["Persistence"]["FN"]==3
    assert a["Persistence"]["Precision"] is None
    assert a["Persistence"]["FPR"]==0.

def test_launches_same_truth_multiple_baseline_counts():
    d=synthetic_run()
    assert d["synthetic_data_only"] is True
    assert d["actual_future_ssp_target_reads"]==0
    assert d["future_skill_established"] is False
    assert d["metrics"]["FNO"]["TP"]==3
    assert d["metrics"]["Persistence"]["TP"]==3
    for model in d["metrics"].values():
        assert sum(model[k] for k in ("TP","FP","FN","TN"))==10

def test_reject_shape_mismatch_or_nonfinite():
    x=np.ones((2,5,1))
    with pytest.raises(ValueError):score(x,x[:1],x,np.ones(1))
    with pytest.raises(ValueError):score(x,x,x,np.array([float("nan")]))
    with pytest.raises(ValueError):qualified(np.ones((2,6,1),bool))

def test_no_event_is_undefined_recall_not_zero():
    z=np.zeros((1,5,1))
    a=score(z,z,z,np.ones(1))
    assert a["FNO"]["Recall"] is None
    assert a["FNO"]["Precision"] is None
    assert a["FNO"]["FPR"]==0.
