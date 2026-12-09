"""Synthetic original 600-row source contract, bootstrap, tamper checks."""
import json,pytest
from scripts.audit_cmip6_v645_lead_event_margin import analyze,verify,GCMS,SEEDS,EPOCHS,YEARS,LEADS
def fixture():
    rows=[]
    for g in GCMS:
        n=87*({ "CESM2":864,"CNRM-CM6-1":512}[g])
        for s in SEEDS:
            for e in EPOCHS:
                for year in YEARS:
                    for lead in LEADS:
                        pos=100
                        ft=30+s%10+e;pt=60
                        row={"GCM":g,"seed":s,"epochs":e,"year":year,"lead":lead,
                            "n_units":n,"truth_event_positive":pos,
                            "FNO_TP":ft,"FNO_FN":pos-ft,"FNO_FP":10,"FNO_TN":n-pos-10,
                            "Persistence_TP":pt,"Persistence_FN":pos-pt,"Persistence_FP":20,
                            "Persistence_TN":n-pos-20,
                            "FNO_RMSE_K":1.5,"Persistence_RMSE_K":2.,
                            "FNO_bias_K":-.2,"Persistence_bias_K":0.}
                        for b,size in enumerate((25,25,25,25)):
                            row[f"event_margin_bin{b}_positive"]=size
                            row[f"event_margin_bin{b}_FNO_missed"]=(pos-ft)//4+int(b<(pos-ft)%4)
                            row[f"event_margin_bin{b}_Persistence_missed"]=(pos-pt)//4
                        rows.append(row)
    return {"status":"v644_REAL_HISTORICAL_FIVE_LEAD_EVENT_MISS_THRESHOLD_MARGIN_NOT_BLIND",
      "number_annual_lead_rows":600,"rows":rows,
      "per_year_lead_confusion_and_aggregate_RMSE_reproduce_v640":True,
      "original_2005_2014_tas_chunk_sha256_verified":True,
      "original_v639_checkpoint_sha256_verified":True,
      "original_v617_train_only_P95_sha256_verified":True,
      "original_1970s_assessment_TAS_chunks_read":0,"future_SSP_TAS_chunks_read":0,
      "prospective_SSP_generalization":False,"no_model_retraining":True,
      "event_miss_uses_qualified_3day_streak_not_single_P95_exceedance":True,
      "no_cross_launch_event_stitching":True,
      "validation_Historical_previously_inspected":True}
def test_verified_600_rows_and_deterministic_yearpair_bootstrap():
    raw=json.dumps(fixture()).encode()
    a=analyze(raw,reps=100);b=analyze(raw,reps=100)
    assert a==b
    assert len(a["lead_by_arm"])==60 and len(a["margin_by_arm"])==48
    assert len(a["annual_lead_discordance"])==600
    assert all(x["Recall_difference_pp"]<0 for x in a["lead_by_arm"])
    assert a["future_SSP_TAS_chunks_read"]==0
def test_fail_closed_on_altered_truth_or_misses():
    x=fixture();x["rows"][0]["FNO_TP"]+=1
    with pytest.raises(ValueError):verify(json.dumps(x).encode())
    x=fixture();x["rows"][0]["event_margin_bin1_positive"]+=1
    with pytest.raises(ValueError):verify(json.dumps(x).encode())
    x=fixture();x["future_SSP_TAS_chunks_read"]=1
    with pytest.raises(ValueError):verify(json.dumps(x).encode())
