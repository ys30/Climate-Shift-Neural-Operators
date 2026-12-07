"""v6.20 strict frozen source replay and deterministic paired-year tradeoff CI."""
import copy
import pytest
from scripts.analyze_cmip6_v620_frozen_offset_paired_year_uncertainty import (
    OFFSETS,GCMS,YEARS,rates,verify,analyze
)
def example_source():
    gg=[]
    for g,shape in (("CESM2",(24,36)),("CNRM-CM6-1",(16,32))):
        total=87*5*shape[0]*shape[1]
        year_rows=[]
        for y in YEARS:
            variants=[]
            obs=200
            b={"TP":100,"FP":100,"FN":100,"TN":total-300}
            baseline={**b,**rates(b)}
            for o in OFFSETS:
                tp=int(110+o*20)
                fp=int(80+(o+1)*30)
                c={"TP":tp,"FN":obs-tp,"FP":fp,"TN":total-obs-fp}
                variants.append({"offset_K":o,"scores":{
                    "original_five_day_windows":87,
                    "forecast_lead_horizon_days":5,
                    "min_strict_above_p95_run_days":3,
                    "event_run_between_launches_allowed":False,
                    "validation_selected_threshold":False,
                    "observed_qualified_event_days":obs,
                    "FNO":{**c,**rates(c)},"Persistence":baseline}})
            year_rows.append({"Historical_year":y,
               "zero_offset_exact_v617_source_replay":True,
               "fixed_offset_scores":variants})
        gg.append({"GCM":g,"coarse_grid":list(shape),
           "original_validation_years":list(YEARS),
           "original_train_1980_2004_years":list(range(1980,2005)),
           "original_v617_zero_offset_confusions_replayed":True,
           "per_year_fixed_offset_rows":year_rows})
    return {
        "status":"v619_FIXED_OFFSETS_FROZEN_HISTORICAL_P95_EVENT_SENSITIVITY_NOT_CALIBRATED",
        "offsets_K":list(OFFSETS),"GCMs":list(GCMS),
        "model_trained":False,"offset_selection_or_tuning_performed":False,
        "zero_offset_exact_source_replayed_all_years":True,
        "original_future_SSP_tas_chunks_read":0,
        "threshold_fitted_on_validation":False,
        "threshold_fitted_on_future_SSP":False,
        "independent_blind_validation_claim":False,
        "GCM_results":gg
    }

def test_year_bootstrap_source_locked_and_deterministic():
    source=example_source()
    assert set(verify(source))==set(GCMS)
    a=analyze(source,reps=1000)
    b=analyze(source,reps=1000)
    assert a==b and len(a["rows"])==10
    assert a["new_model_training"] is False
    assert a["future_SSP_temperature_chunks_read"]==0
    assert a["no_best_offset_selected"] is True
    for row in a["rows"]:
        assert row["original_Historical_year_count"]==10
        assert row["offset_not_selected_or_calibrated"] is True
        for metric in row["metrics"].values():
            assert len(metric["paired_year_bootstrap_95_CI_percentage_points"])==2

def test_persistence_and_original_truth_never_change_across_offset():
    s=example_source()
    y=s["GCM_results"][0]["per_year_fixed_offset_rows"][0]
    y["fixed_offset_scores"][1]["scores"]["Persistence"]["TP"]+=1
    with pytest.raises(ValueError,match="changed|inconsistent|mismatched|Invalid full forecast cell counts"):
        analyze(s,reps=1000)

def test_missing_offsets_duplicate_year_and_future_leak_rejected():
    s=example_source()
    s["GCM_results"][0]["per_year_fixed_offset_rows"][0]["fixed_offset_scores"].pop()
    with pytest.raises(ValueError,match="source|offset|cohort"):
        analyze(s,reps=1000)
    s=example_source()
    s["GCM_results"][0]["per_year_fixed_offset_rows"][0]["Historical_year"]=2006
    with pytest.raises(ValueError,match="source|cohort"):
        analyze(s,reps=1000)
    s=example_source()
    s["original_future_SSP_tas_chunks_read"]=1
    with pytest.raises(ValueError,match="source gate"):
        analyze(s,reps=1000)
