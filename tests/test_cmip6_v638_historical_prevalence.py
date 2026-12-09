import pytest
from scripts.audit_cmip6_v638_historical_prevalence import diagnose
from pathlib import Path
import importlib.util
spec=importlib.util.spec_from_file_location('v633_fixture',Path(__file__).with_name('test_cmip6_v633_original_v626_v627_archive_replay.py'))
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
fixture=module.fixture

def test_positive_prevalence_and_additional_misses():
    raw626,raw627=fixture(reps=1000)
    d=diagnose(raw626,raw627,reps=1000)
    assert len(d["per_year"])==20
    assert set(d["per_GCM"])=={"CESM2","CNRM-CM6-1"}
    for x in d["per_GCM"].values():
        assert x["FNO_additional_missed_event_day_units"]==400
        assert x["FNO_recall_lower_in_all_years"] is True
        assert 0<x["truth_event_prevalence_percent"]<100
    assert d["actual_future_SSP_TAS_reads"]==0

def test_source_tampering_is_rejected():
    a,b=fixture(reps=1000)
    with pytest.raises(ValueError,match="source SHA mismatch"):
        diagnose(a+b" ",b,reps=1000)
