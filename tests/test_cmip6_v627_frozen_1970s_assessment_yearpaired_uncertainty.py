"""v6.27 year bootstrap and original frozen selected 1970s source gates."""
import pytest
from scripts.analyze_cmip6_v627_frozen_1970s_assessment_yearpaired_uncertainty import (
  analyze,rates,GCMS,YEARS
)

def mock_source():
    gr=[]
    for g,hw in (("CESM2",24*36),("CNRM-CM6-1",16*32)):
        rows=[]
        n=87*5*hw
        for year in YEARS:
            def cm(tp,fp):
                c={"TP":tp,"FN":200-tp,"FP":fp,"TN":n-200-fp}
                metrics=rates(c)
                return {**c,"recall":metrics["recall"],
                           "precision":metrics["precision"],
                           "false_positive_rate":metrics["FPR"]}
            f=cm(80,40);p=cm(120,80)
            rows.append({"Historical_year":year,"selected_1960s_only_offset_K":0.,
                "no_1970s_offset_selection":True,
                "fno_RMSE_by_recursive_day_K":[1.]*5,
                "Persistence_RMSE_by_recursive_day_K":[2.]*5,
                "selected_frozen_FNO_vs_Persistence_event_scores":{
                  "original_five_day_windows":87,
                  "forecast_lead_horizon_days":5,
                  "min_strict_above_p95_run_days":3,
                  "event_run_between_launches_allowed":False,
                  "validation_selected_threshold":False,
                  "observed_qualified_event_days":200,
                  "FNO":f,"Persistence":p}})
        gr.append({"GCM":g,"selected_offset_from_1960s_K":0.,
            "source_assessment_Historical_years":list(YEARS),
            "per_year_internal_assessment":rows})
    return {"status":"v626_FROZEN_1960S_SELECTED_FNO_OFFSETS_1970S_INTERNAL_HISTORICAL_ASSESSMENT_NOT_BLIND",
       "GCMs":list(GCMS),"calibration_years_not_reopened":list(range(1960,1970)),
       "internal_assessment_years":list(YEARS),
       "assessment_only_frozen_selected_offset":True,
       "other_four_offsets_not_evaluated_on_1970s":True,
       "1970s_used_to_select_or_modify_offset":False,
       "no_new_FNO_training":True,"P95_refitted":False,
       "future_SSP_tas_chunks_read":0,"early_Historical_internal_assessment_only":True,
       "GCM_results":gr}

def test_repeatable_1970s_bootstrap_and_no_new_data():
    a=analyze(mock_source(),reps=1000)
    assert a==analyze(mock_source(),reps=1000)
    assert a["Historical_temperature_chunks_read"]==0
    assert a["future_SSP_TAS_chunks_read"]==0
    assert a["offset_reselected"] is False
    for g in a["GCM_results"]:
        r=g["original_FNO_vs_Persistence_event_metrics"]
        assert r["recall"]["FNO_minus_Persistence_percentage_points"]==pytest.approx(-20.)
        assert r["recall"]["years_FNO_lower"]==10
        assert r["FPR"]["years_FNO_lower"]==10
        assert len(r["precision"]["paired_calendar_year_95_CI_percentage_points"])==2

def test_reject_modified_source_selected_offset_and_dates():
    d=mock_source()
    d["GCM_results"][0]["selected_offset_from_1960s_K"]=.5
    with pytest.raises(ValueError,match="source"):
        analyze(d,reps=1000)
    d=mock_source()
    d["GCM_results"][0]["per_year_internal_assessment"][0]["Historical_year"]=1980
    with pytest.raises(ValueError,match="assessment"):
        analyze(d,reps=1000)
    d=mock_source()
    d["future_SSP_tas_chunks_read"]=1
    with pytest.raises(ValueError,match="source contract"):
        analyze(d,reps=1000)

def test_original_undefined_rate_not_converted_to_zero():
    q={"TP":0,"FP":0,"FN":0,"TN":20}
    assert rates(q)["recall"] is None
    assert rates(q)["precision"] is None
