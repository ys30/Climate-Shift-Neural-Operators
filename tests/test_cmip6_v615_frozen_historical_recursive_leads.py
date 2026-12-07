"""v6.15: fixed-model recursive 1–5 lead Historical alignment tests."""
import pytest
from scripts.evaluate_cmip6_v615_frozen_historical_recursive_leads import (
    YEARS,MAX_LEAD,LAUNCHES,predict_year,check_sources
)

def test_exact_Historical_years_and_launches():
    assert YEARS==tuple(range(2005,2015))
    assert MAX_LEAD==5 and LAUNCHES==87

def test_original_frozen_model_recursive_alignment():
    torch=pytest.importorskip("torch")
    class PlusOne(torch.nn.Module):
        def forward(self,x):
            return torch.ones_like(x)
    coarse=torch.stack([
        torch.full((1,16,32),float(250+i),dtype=torch.float32)
        for i in range(93)])
    metrics=predict_year(PlusOne(),coarse,center=250.,scale=1.,batch_size=17)
    assert len(metrics)==5
    for r in metrics:
        assert r["same_initial_day_count"]==87
        assert r["recursive_no_teacher_forcing"] is True
        assert r["fno_RMSE_K"]==pytest.approx(0.,abs=2e-5)
        assert r["Persistence_RMSE_K"]==pytest.approx(r["lead_days"])
    assert metrics[-1]["lead_days"]==5

def test_bad_time_length_or_batch_fails_closed():
    torch=pytest.importorskip("torch")
    class IdentityResidual(torch.nn.Module):
        def forward(self,x):
            return torch.zeros_like(x)
    arr=torch.full((92,1,16,32),280.)
    with pytest.raises(ValueError,match="93-day"):
        predict_year(IdentityResidual(),arr,280,1)
    with pytest.raises(ValueError,match="batch size"):
        predict_year(IdentityResidual(),torch.full((93,1,16,32),280.),280,1,batch_size=0)

def test_original_provenance_gate_rejects_future_exposure():
    with pytest.raises(ValueError,match="source-only"):
        check_sources({},{},{},{},{}, ".")
