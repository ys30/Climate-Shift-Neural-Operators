"""v6.48 figure source integrity checks, no unverifiable reconstructed datasets."""
import copy
import pytest
from scripts.plot_cmip6_v648_conditional_event_bias_figures import audit
from scripts.audit_cmip6_v647_conditional_bias import STATUS,GCMS,SEEDS,EPOCHS

def fixture():
    a=[];b=[];c=[]
    for g in GCMS:
        for seed in SEEDS:
            for epoch in EPOCHS:
                for stratum in ("event","FN","FN_below","FN_run_break"):
                    x={"GCM":g,"seed":seed,"epochs":epoch,"stratum":stratum,
                       "qualified_event_unit_count":100,"FNO_error_mean_K":-1.25,
                       "Persistence_error_mean_K":-.75,"FNO_margin_mean_K":-.35,
                       "true_margin_mean_K":.9}
                    a.append(x)
                    for lead in range(1,6):
                        b.append({**x,"lead":str(lead)})
                for bin in range(4):
                    for metric in ("event_FNO_error_sum_K","event_FNO_margin_sum_K",
                                   "event_Persistence_error_sum_K","FN_FNO_margin_sum_K"):
                        c.append({"GCM":g,"seed":seed,"epochs":epoch,
                          "margin_bin":bin,"conditional":metric,"conditional_mean_K":-1.2})
    return {"status":STATUS,"original_600_source_lead_rows_validated":True,
      "bootstrap_reps":10000,"paired_resampling_by_whole_calendar_year_and_GCM":True,
      "source_Historical_previously_inspected_not_blind":True,
      "future_SSP_TAS_chunks_read":0,"no_1970s_Historical_TAS_read":True,
      "new_inference":False,"causal_forecast_smoothing_claim":False,
      "per_arm_conditioned_event_error":a,"per_lead_conditioned_event_error":b,
      "per_intensity_conditioned_error":c}

def test_source_keys_and_model_identity():
    x=fixture();a,b,c=audit(x)
    assert len(a)==48 and len(b)==240 and len(c)==192
    x["per_lead_conditioned_event_error"].pop()
    with pytest.raises(ValueError,match="source not intact|Incomplete"):audit(x)

def test_reject_uncertified_future_skill():
    x=fixture();x["future_SSP_TAS_chunks_read"]=1
    with pytest.raises(ValueError):audit(x)
