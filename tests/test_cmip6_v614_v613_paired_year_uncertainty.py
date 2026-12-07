"""v6.14 paired-year uncertainty, source gates and no future target access."""
import pytest
from scripts.analyze_cmip6_v614_v613_paired_year_uncertainty import (
    YEARS,SEED,BOOTSTRAP_REPS,binomial_sign_p_exact_two_sided,
    evaluate_per_gcm,run
)

def synthetic():
    import math
    p=[2+.01*i for i in range(10)]
    f=[v-.10 for v in p]
    return {
        "GCM":"CESM2","train_years":25,"validation_years":10,
        "train_daily_pairs":2300,"validation_daily_pairs":920,
        "fixed_epochs":2,"seed":11,
        "validation_2005_previously_seen_in_v612_pilot":True,
        "future_SSP_target_read":False,
        "validation_all_2005_2014_FNO_RMSE_K":math.sqrt(sum(v*v for v in f)/10),
        "validation_all_2005_2014_Persistence_RMSE_K":math.sqrt(sum(v*v for v in p)/10),
        "validation_per_year":[{"Historical_year":y,
           "same_grid_same_dates_FNO_RMSE_K":ff,
           "same_grid_same_dates_Persistence_RMSE_K":pp}
           for y,ff,pp in zip(YEARS,f,p)]
    }

def test_calendar_year_pairs_and_exact_sign_test():
    assert len(YEARS)==10
    assert SEED==20261207 and BOOTSTRAP_REPS==10000
    assert binomial_sign_p_exact_two_sided([.01]*10)==pytest.approx(2/1024)
    assert binomial_sign_p_exact_two_sided([-.01]*10)==pytest.approx(2/1024)
    assert binomial_sign_p_exact_two_sided([1,-1]*5)==1.

def test_reproducible_paired_year_bootstrap():
    a=evaluate_per_gcm("CESM2",synthetic(),seed=SEED,nboot=1200)
    b=evaluate_per_gcm("CESM2",synthetic(),seed=SEED,nboot=1200)
    assert a==b
    assert a["paired_years_better_FNO"]==10
    assert a["paired_years_worse_FNO"]==0
    assert a["mean_annual_paired_Persistence_minus_FNO_RMSE_K"]==pytest.approx(.1)
    assert a["mean_annual_paired_improvement_bootstrap_95pct_CI_K"]==pytest.approx([.1,.1])
    assert a["validation_not_final_blind_test"] is True
    assert a["future_SSP_temperature_values_read"] is False

def test_missing_year_or_bad_pooled_original_source_rejected():
    r=synthetic()
    r["validation_per_year"].pop()
    with pytest.raises(ValueError,match="not complete"):
        evaluate_per_gcm("CESM2",r,nboot=1200)
    r=synthetic()
    r["validation_all_2005_2014_FNO_RMSE_K"]+=.01
    with pytest.raises(ValueError,match="not reconstructible"):
        evaluate_per_gcm("CESM2",r,nboot=1200)

def test_exposed_future_source_or_missing_artifact_fails_closed(tmp_path):
    bad=tmp_path/"bad.json"
    bad.write_text('{"status":"invalid","SSP_future_TAS_chunks_read":1}')
    with pytest.raises(ValueError,match="contract"):
        run(bad,tmp_path,tmp_path/"out")
