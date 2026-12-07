"""v6.18 source event counts, year pairing and no SSP regression."""
import copy
import pytest
from scripts.analyze_cmip6_v618_frozen_historical_event_year_uncertainty import (
    analyze,check_source,rates,GCMS,YEARS,METRICS
)

def original_like():
    models=[]
    for g,grid in (("CESM2",(24,36)),("CNRM-CM6-1",(16,32))):
        rows=[]
        n=87*5*grid[0]*grid[1]
        for year in YEARS:
            f={"TP":90,"FN":110,"FP":50,"TN":n-250}
            p={"TP":120,"FN":80,"FP":90,"TN":n-290}
            def attach(c):
                return {**c,**rates(c)}
            rows.append({"Historical_year":year,"forecast_lead_horizon_days":5,
                "min_strict_above_p95_run_days":3,
                "event_run_between_launches_allowed":False,
                "area_weighted":False,"validation_selected_threshold":False,
                "original_five_day_windows":87,"observed_qualified_event_days":200,
                "FNO":attach(f),"Persistence":attach(p)})
        models.append({"GCM":g,"coarse_grid":list(grid),
            "monthly_train_only_p95_quantile":.95,
            "original_train_1980_2004_years":list(range(1980,2005)),
            "original_validation_years":list(YEARS),
            "source_v615_recursive_RMSE_replayed_all_5leads_10years":True,
            "checkpoint_SHA256":"a"*64,
            "monthly_train_only_P95_sha256":{str(m):"a"*64 for m in [6,7,8]},
            "per_year_event_rows":rows})
    return {
        "status":"v617_TWO_GCM_FROZEN_HISTORICAL_JJA_MONTHLY_TRAIN_P95_FIVEDAY_EVENT_RUNS_NOT_BLIND",
        "model_trained":False,"threshold_fitted_on_validation":False,
        "threshold_fitted_on_future_SSP":False,"original_future_SSP_tas_chunks_read":0,
        "future_climate_shift_event_skill_established":False,
        "independent_blind_validation_claim":False,
        "coarse_grid_unweighted_event_scores":True,"GCMs":list(GCMS),"GCM_results":models
    }

def test_rates_and_denominator_semantics():
    assert rates({"TP":0,"FP":0,"FN":0,"TN":20})["recall"] is None
    assert rates({"TP":0,"FP":0,"FN":0,"TN":20})["precision"] is None
    with pytest.raises(ValueError,match="Negative"):
        rates({"TP":-1,"FP":0,"FN":0,"TN":0})

def test_exact_source_matrix_and_reproducible_bootstrap():
    source=original_like()
    assert len(check_source(source))==2
    a=analyze(source,nboot=1000)
    assert a==analyze(source,nboot=1000)
    assert a["temperature_chunks_read"]==0
    assert a["SSP_future_tas_chunks_read"]==0
    assert a["not_independent_blind_test"] is True
    for g in a["GCM_results"]:
        assert len(g["annual_rates"])==10
        assert set(g["metrics"])==set(METRICS)
        assert g["metrics"]["recall"]["FNO_minus_Persistence_percentage_points"]==pytest.approx(-15.)
        assert g["metrics"]["false_positive_rate"]["FNO_minus_Persistence_percentage_points"]<0
        assert g["metrics"]["precision"]["FNO_minus_Persistence_percentage_points"]>0
        assert g["metrics"]["recall"]["annual_years_FNO_lower"]==10

def test_bad_source_counts_duplicate_year_and_SSP_rejected():
    v=original_like()
    v["GCM_results"][0]["per_year_event_rows"][0]["FNO"]["FN"]+=1
    with pytest.raises(ValueError,match="confusion|observed"):
        analyze(v,nboot=1000)
    v=original_like()
    v["GCM_results"][0]["per_year_event_rows"][0]["Historical_year"]=2006
    with pytest.raises(ValueError,match="Duplicate"):
        analyze(v,nboot=1000)
    v=original_like()
    v["original_future_SSP_tas_chunks_read"]=1
    with pytest.raises(ValueError,match="provenance"):
        analyze(v,nboot=1000)

def test_bad_bounds_fail():
    with pytest.raises(ValueError,match="bound"):
        analyze(original_like(),nboot=100)
