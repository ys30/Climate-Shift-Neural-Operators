"""v6.25 selection gates: no 1970s, FPR budget and stable rule."""
import pytest
from scripts.select_cmip6_v625_1960s_only_frozen_FPR_budget_offset import (
    OFFSETS,YEARS,select,audit
)
def source_1960s_rows():
    def c(tp,fp,total):
        return {"TP":tp,"FN":200-tp,"FP":fp,"TN":total-200-fp,
                "recall":tp/200,"precision":tp/(tp+fp),
                "false_positive_rate":fp/(total-200)}
    results=[]
    for g,grid in (("CESM2",(24,36)),("CNRM-CM6-1",(16,32))):
        n=87*5*grid[0]*grid[1]
        years=[]
        for year in YEARS:
            variants=[]
            base=c(100,100,n)
            for off,tp,fp in zip(OFFSETS,(30,60,80,110,130),(5,20,80,150,300)):
                variants.append({"offset_K":off,
                   "scores":{"original_five_day_windows":87,
                      "forecast_lead_horizon_days":5,
                      "min_strict_above_p95_run_days":3,
                      "event_run_between_launches_allowed":False,
                      "validation_selected_threshold":False,
                      "observed_qualified_event_days":200,
                      "FNO":c(tp,fp,n),"Persistence":base}})
            years.append({"Historical_year":year,"fixed_offset_scores":variants})
        results.append({"GCM":g,"1960s_calibration_years":list(YEARS),
            "1970s_assessment_years_not_opened":list(range(1970,1980)),
            "source_original_1960s_calibration_years":years})
    return {
      "status":"v624_PRE1980_1960S_ONLY_FROZEN_FNO_P95_FIXED_OFFSET_CALIBRATION_EXPLORATION_NO_1970S",
      "GCMs":["CESM2","CNRM-CM6-1"],"fixed_offsets_K":list(OFFSETS),
      "early_Historical_calibration_years":list(YEARS),
      "reserved_assessment_years_not_used":list(range(1970,1980)),
      "reserved_1970s_tas_chunks_opened":0,
      "reserved_1970s_fno_forecasts_evaluated":False,
      "SSP_future_tas_chunks_read":0,"fno_model_fitted":False,
      "P95_refitted":False,"offset_tuned_or_selected":False,
      "GCM_results":results
    }

def test_fpr_budget_maximum_recall_deterministic():
    d=source_1960s_rows()
    report=audit(d)
    assert report["assessment_1970s_TAS_chunks_read"]==0
    assert report["future_SSP_TAS_chunks_read"]==0
    assert report["posthoc_calibration_policy_exploratory"] is True
    for g in report["GCM_results"]:
        assert g["selected_offset_K"]==0.0
        assert g["LOYO_all_10_same_as_full_selection"] is True
        assert len(g["leave_one_calendar_year_out_selection"])==10
        assert g["selected_operating_point"]["within_baseline_FPR_budget"] is True

def test_1970s_leakage_or_bad_source_fails_closed():
    d=source_1960s_rows()
    d["reserved_1970s_tas_chunks_opened"]=1
    with pytest.raises(ValueError,match="provenance"):
        audit(d)
    d=source_1960s_rows()
    d["GCM_results"][0]["source_original_1960s_calibration_years"][0]["Historical_year"]=1970
    with pytest.raises(ValueError,match="year"):
        audit(d)
    d=source_1960s_rows()
    d["GCM_results"][0]["source_original_1960s_calibration_years"][0]["fixed_offset_scores"][0]["scores"]["Persistence"]["TP"]+=1
    with pytest.raises(ValueError,match="Source|Original|truth"):
        audit(d)

def test_explicit_no_feasible_offset_is_not_fabricated():
    d=source_1960s_rows()
    g=d["GCM_results"][0]["source_original_1960s_calibration_years"]
    from scripts.select_cmip6_v625_1960s_only_frozen_FPR_budget_offset import verify
    records=verify(d)["CESM2"]
    selected,points,_=select(records,YEARS)
    assert selected["offset_K"]==0
