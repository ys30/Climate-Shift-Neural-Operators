"""v6.42 frozen source fixture / bootstrap reproducibility and fail closed."""
import importlib.util
from pathlib import Path
import json
import pytest
from scripts.analyze_cmip6_v642_yearpaired_multiseed_uncertainty import bootstrap
spec=importlib.util.spec_from_file_location("v641_fixture",Path(__file__).with_name("test_cmip6_v641_multiseed_historical_fiveday.py"))
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)

def test_source_locked_bootstrap_is_deterministic():
    raw=json.dumps(module.fixture()).encode()
    a=bootstrap(raw,reps=200)
    b=bootstrap(raw,reps=200)
    assert a==b
    assert len(a["per_arm"])==12 and len(a["within_seed_epoch_contrasts"])==6
    assert len(a["fixed_three_seed_ranges"])==4
    assert all(x["FNO_minus_Persistence_Recall_pp"]<0 for x in a["per_arm"])
    assert a["future_SSP_TAS_chunks_read"]==0
    assert a["models_seeds_fixed_nonrandom_design"] is True

def test_annual_target_and_source_guard_catches_tampering():
    raw=module.fixture()
    raw["annual_results"][0]["FNO"]["TP"]+=1
    with pytest.raises(ValueError):bootstrap(json.dumps(raw).encode(),reps=200)
    raw=module.fixture();raw["future_SSP_temperature_chunks_read"]=1
    with pytest.raises(ValueError):bootstrap(json.dumps(raw).encode(),reps=200)
