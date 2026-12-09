"""v6.33 source hash and exact statistical replay tests using synthetic source fixtures."""
import copy, hashlib, json
import pytest
from scripts.audit_cmip6_v633_original_v626_v627_archive_replay import audit
from scripts.analyze_cmip6_v627_frozen_1970s_assessment_yearpaired_uncertainty import analyze, rates, GCMS, YEARS

def fixture(reps=1000):
    g=[]
    for name,grid in (("CESM2",24*36),("CNRM-CM6-1",16*32)):
        annual=[]
        for year in YEARS:
            n=87*5*grid
            def counts(tp,fp):
                q={"TP":tp,"FN":200-tp,"FP":fp,"TN":n-200-fp}
                p=rates(q)
                return {**q,"recall":p["recall"],"precision":p["precision"],"false_positive_rate":p["FPR"]}
            annual.append({"Historical_year":year,"selected_1960s_only_offset_K":0.,
              "no_1970s_offset_selection":True,
              "fno_RMSE_by_recursive_day_K":[1.]*5,
              "Persistence_RMSE_by_recursive_day_K":[2.]*5,
              "selected_frozen_FNO_vs_Persistence_event_scores":{
                "original_five_day_windows":87,"forecast_lead_horizon_days":5,
                "min_strict_above_p95_run_days":3,"event_run_between_launches_allowed":False,
                "validation_selected_threshold":False,"observed_qualified_event_days":200,
                "FNO":counts(80,40),"Persistence":counts(120,80)}})
        g.append({"GCM":name,"selected_offset_from_1960s_K":0.,
                  "source_assessment_Historical_years":list(YEARS),
                  "per_year_internal_assessment":annual})
    source={"status":"v626_FROZEN_1960S_SELECTED_FNO_OFFSETS_1970S_INTERNAL_HISTORICAL_ASSESSMENT_NOT_BLIND",
       "GCMs":list(GCMS),"calibration_years_not_reopened":list(range(1960,1970)),
       "internal_assessment_years":list(YEARS),"assessment_only_frozen_selected_offset":True,
       "other_four_offsets_not_evaluated_on_1970s":True,
       "1970s_used_to_select_or_modify_offset":False,"no_new_FNO_training":True,
       "P95_refitted":False,"future_SSP_tas_chunks_read":0,
       "early_Historical_internal_assessment_only":True,"GCM_results":g}
    raw=json.dumps(source).encode()
    ref=analyze(source,reps=reps)
    ref["original_v626_JSON_SHA256"]=hashlib.sha256(raw).hexdigest()
    return raw,json.dumps(ref).encode()

def test_byte_exact_statistical_source_replay():
    a,b=fixture()
    x=audit(a,b,reps=1000)
    assert x["GCM_year_rows"]==20
    assert x["published_v627_exact_deterministic_recomputation"] is True
    assert x["future_SSP_TAS_chunks_read"]==0

def test_altered_source_byte_fails_closed():
    a,b=fixture()
    with pytest.raises(ValueError,match="SHA mismatch"):
        audit(a+b" ",b,reps=1000)

def test_changed_published_recall_fails_closed():
    a,b=fixture()
    r=json.loads(b)
    r["GCM_results"][0]["original_FNO_vs_Persistence_event_metrics"]["recall"]["FNO_minus_Persistence_percentage_points"]=-999
    with pytest.raises(ValueError,match="exactly reproduce"):
        audit(a,json.dumps(r).encode(),reps=1000)

def test_changed_bootstrap_count_fails_closed():
    a,b=fixture()
    with pytest.raises(ValueError,match="policy changed"):
        audit(a,b,reps=2000)
