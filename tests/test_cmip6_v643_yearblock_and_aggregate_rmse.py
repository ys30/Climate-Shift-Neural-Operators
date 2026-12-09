import importlib.util,json
from pathlib import Path
import numpy as np
import pytest
from scripts.analyze_cmip6_v643_yearblock_and_aggregate_rmse import analyze,block_indices,spearman
spec=importlib.util.spec_from_file_location("fixture_641",Path(__file__).with_name("test_cmip6_v641_multiseed_historical_fiveday.py"))
mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod)

def fake():
    x=mod.fixture()
    for i,r in enumerate(x["annual_results"]):
        r["five_day_mean_RMSE_FNO_K"]=2.1+0.001*i
        r["five_day_mean_RMSE_Persistence_K"]=2.5
    return json.dumps(x).encode()

def test_contiguous_year_block_with_year_wrap_and_determinism():
    b=block_indices(10,3,200,9)
    assert b.shape==(200,10)
    for row in b:
        for ix in (0,3,6):
            assert (row[ix+1]-row[ix])%10==1
            assert (row[ix+2]-row[ix+1])%10==1
    assert np.array_equal(b,block_indices(10,3,200,9))
    with pytest.raises(ValueError):block_indices(10,4,200,9)

def test_source_replay_36_intervals_12_rmse_records():
    a=analyze(fake(),reps=300)
    assert len(a["arm_block_intervals"])==36
    assert len(a["annual_aggregate_RMSE_event_recall_diagnostics"])==12
    assert len(a["epoch_block_intervals"])==18
    assert a["lead_specific_RMSE_and_event_Recall_relationship_unmeasured"] is True
    assert a["future_SSP_TAS_chunks_read"]==0
    assert all(x["upper_CI_below_zero"] for x in a["arm_block_intervals"])

def test_source_tamper_and_rank_ties():
    x=mod.fixture()
    x["annual_results"][0]["Persistence"]["TP"]+=1
    for r in x["annual_results"]:
        r["five_day_mean_RMSE_FNO_K"]=2.
        r["five_day_mean_RMSE_Persistence_K"]=2.1
    with pytest.raises(ValueError):analyze(json.dumps(x).encode(),reps=200)
    assert spearman([1,1,1],[1,2,3]) is None
    assert spearman([1,2,3],[3,2,1])==-1.
