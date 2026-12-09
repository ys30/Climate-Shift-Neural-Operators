"""Fictive source fixture, never reported as a real scientific result."""
import json,pytest
from scripts.audit_cmip6_v646_source_fn_partition import audit,verify,GCMS,SEEDS,EPOCHS,YEARS,LEADS
def fixture():
    rows=[]
    for g in GCMS:
      for s in SEEDS:
       for e in EPOCHS:
        for y in YEARS:
         for lead in LEADS:
          r={"GCM":g,"seed":s,"epochs":e,"year":y,"lead":lead,
             "FNO_FN":10,"FNO_FN_same_day_at_or_below_P95":6,
             "FNO_FN_same_day_above_P95_run_break":4,
             "FNO_FN_run_break_streak_length_1":3,"FNO_FN_run_break_streak_length_2":1}
          for b in range(4):
           r[f"event_margin_bin{b}_FNO_missed"]=10 if b==0 else 0
           r[f"event_margin_bin{b}_FNO_FN_below"]=6 if b==0 else 0
           r[f"event_margin_bin{b}_FNO_FN_run_break"]=4 if b==0 else 0
          rows.append(r)
    return {"status":"v646_REAL_HISTORICAL_FIVE_DAY_FN_SINGLE_DAY_VS_STREAK_BREAK_NOT_BLIND",
      "number_annual_lead_rows":600,"rows":rows,
      "all_original_FNO_FN_partitioned":True,
      "same_day_hot_but_nonqualifying_run_length_1_or_2":True,
      "per_year_lead_confusion_and_aggregate_RMSE_reproduce_v640":True,
      "original_v639_checkpoint_sha256_verified":True,
      "original_v617_train_only_P95_sha256_verified":True,
      "original_2005_2014_tas_chunk_sha256_verified":True,
      "original_1970s_assessment_TAS_chunks_read":0,
      "future_SSP_TAS_chunks_read":0,
      "prospective_SSP_generalization":False}
def test_exact_source_decomposition_and_determinism():
    raw=json.dumps(fixture()).encode()
    a=audit(raw,reps=120)
    assert a==audit(raw,reps=120)
    assert len(a["per_arm"])==12 and len(a["per_lead"])==60 and len(a["per_margin"])==48
    assert all(x["run_break_share_of_FNs"]==.4 for x in a["per_arm"])
def test_negative_source_guards():
    x=fixture();x["rows"][0]["FNO_FN"]+=1
    with pytest.raises(ValueError):verify(json.dumps(x).encode())
    x=fixture();x["rows"][0]["event_margin_bin0_FNO_FN_below"]+=1
    with pytest.raises(ValueError):verify(json.dumps(x).encode())
