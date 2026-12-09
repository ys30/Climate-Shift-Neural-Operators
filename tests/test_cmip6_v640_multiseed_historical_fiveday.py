import pytest
from scripts.evaluate_cmip6_v640_multiseed_historical_fiveday import (
    validate_manifest,pooled_rates,V639_STATUS
)

def test_checkpoint_manifest_must_have_all_12_predeclared_arms():
    records=[{"GCM":g,"seed":s,"epochs":e} for g in ("CESM2","CNRM-CM6-1") for s in (11,23,37) for e in (2,6)]
    x={"status":V639_STATUS,"new_training_arms":12,
       "GCMs":["CESM2","CNRM-CM6-1"],"seeds":[11,23,37],"epoch_budgets":[2,6],
       "results":records,"1970s_assessment_read":False,
       "future_SSP_temperature_chunks_read":0,
       "new_1970s_FNO_event_results":False,
       "checkpoint_selection_based_on_validation":False,
       "source_v611_SHA256":"abc"}
    assert len(validate_manifest(x,"abc"))==12
    with pytest.raises(ValueError):
        validate_manifest({**x,"results":records[:-1]},"abc")
    with pytest.raises(ValueError):
        validate_manifest({**x,"1970s_assessment_read":True},"abc")
    with pytest.raises(ValueError):
        validate_manifest(x,"mismatched_sha")

def test_pooled_confusion_rates_recomputed_not_year_rate_averages():
    x=pooled_rates([{"TP":8,"FP":2,"FN":2,"TN":88},
                    {"TP":1,"FP":1,"FN":9,"TN":89}])
    assert x["Recall"]==.45
    assert x["Precision"]==.75
    assert x["FPR"]==3/180
