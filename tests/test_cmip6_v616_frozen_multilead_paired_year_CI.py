"""v6.16 paired calendar-year, 10 familywise Holm comparisons."""
import copy,math
import pytest
from scripts.analyze_cmip6_v616_frozen_multilead_paired_year_CI import (
  GCMS,LEADS,YEAR_IDS,compute,holm_adjust,exact_sign_two_sided
)
def fixtures():
    checkpoint={"CESM2":"a"*64,"CNRM-CM6-1":"b"*64}
    rows=[]
    for g in GCMS:
        for yr in YEAR_IDS:
            for lead in LEADS:
                p=1.0+.30*lead+.005*(yr-2005)
                f=p-.05*lead
                rows.append({"GCM":g,"Historical_year":yr,"lead_days":lead,
                  "same_initial_day_count":87,"same_original_target_calendar_days":87,
                  "recursive_no_teacher_forcing":True,"checkpoints_frozen":True,
                  "SSP_target_values_opened":False,"fno_RMSE_K":f,
                  "Persistence_RMSE_K":p,"fno_MAE_K":f*.6,
                  "Persistence_MAE_K":p*.6})
    v615={"status":"v615_SOURCE_LOCKED_FROZEN_HISTORICAL_JJA_RECURSIVE_LEAD1_TO_5_NOT_BLIND",
      "models_trained_in_this_run":False,"SSP_future_TAS_chunks_read":0,
      "future_SSP_skill_claim":False,"independent_blind_Historical_validation":False,
      "same_launches_per_GCM_year_per_lead":87,
      "fixed_frozen_recursive_no_teacher_forcing":True,
      "same_grid_same_target_FNO_vs_Persistence":True,
      "original_frozen_model_CI":47878039126,
      "original_source_Historical_statistics_CI":47887213697,
      "Historical_years":list(YEAR_IDS),"lead_days":list(LEADS),
      "source_v614_stats_SHA256":"x","source_v613_results_SHA256":"y",
      "checkpoints_locked_to_v613_SHA256":checkpoint,"all_rows":rows}
    v614={"status":"v614_SOURCE_LOCKED_V613_HISTORICAL_PAIRED_YEAR_BOOTSTRAP_NOT_BLIND",
       "read_any_future_SSP_TAS":False,"trained_any_new_FNO":False,
       "independent_blind_skill_claim":False,
       "original_v613_checkpoint_SHA256":{g:{"original_SHA256":s} for g,s in checkpoint.items()}}
    v613={"SSP_future_TAS_chunks_read":0,"blind_Historical_validation_claim":False,
       "GCM_results":[{"GCM":g,"checkpoint_SHA256":sha} for g,sha in checkpoint.items()]}
    return v615,v614,v613

def test_exact_sign_and_holm_familywise():
    assert exact_sign_two_sided([1]*10)==pytest.approx(2/1024)
    assert exact_sign_two_sided([-1]*10)==pytest.approx(2/1024)
    assert exact_sign_two_sided([1,-1]*5)==1.
    assert list(holm_adjust([.01,.03,.02]))==pytest.approx([.03,.04,.04])
    assert len(GCMS)*len(LEADS)==10

def test_deterministic_year_cluster_bootstrap_and_10_comparisons():
    a=compute(*fixtures(),nboot=1000)
    b=compute(*fixtures(),nboot=1000)
    assert a==b and len(a["results"])==10
    assert a["original_tas_source_chunks_read"]==0
    assert a["SSP_future_tas_chunks_read"]==0
    assert a["historical_validation_not_untouched_blind"] is True
    for r in a["results"]:
        assert r["FNO_better_annual_years"]==10
        assert r["Holm_adjusted_sign_p_across_10_GCM_leads"]==pytest.approx(20/1024)
        assert r["year_block_pooled_relative_reduction_95_CI_pct"][0]>0
    assert a["results"][4]["lead5_minus_lead1_observed_reduction_percentage_points"]>0

def test_duplicate_year_lead_or_future_target_exposure_fails():
    source,audit,model=fixtures()
    source["all_rows"][0]=dict(source["all_rows"][1])
    with pytest.raises(ValueError,match="duplicate"):
        compute(source,audit,model,nboot=1000)
    source,audit,model=fixtures()
    source["SSP_future_TAS_chunks_read"]=1
    with pytest.raises(ValueError,match="provenance"):
        compute(source,audit,model,nboot=1000)

def test_modified_checkpoint_or_wrong_year_count_fails():
    source,audit,model=fixtures()
    model["GCM_results"][0]["checkpoint_SHA256"]="z"*64
    with pytest.raises(ValueError,match="checkpoint"):
        compute(source,audit,model,nboot=1000)
    source,audit,model=fixtures()
    source["all_rows"].pop()
    with pytest.raises(ValueError,match="precisely"):
        compute(source,audit,model,nboot=1000)
