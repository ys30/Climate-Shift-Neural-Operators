"""Synthetic archived result fixtures; never invent or substitute real source values."""
import copy, json, hashlib
import pytest
from scripts.audit_cmip6_v641_multiseed_historical_fiveday import source_audit, SOURCE_STATUS
def fixture():
    arm=[]; annual=[]
    for g,size in (("CESM2",24*36),("CNRM-CM6-1",16*32)):
        for seed in (11,23,37):
            for ep in (2,6):
                for year in range(2005,2015):
                    n=87*5*size
                    def c(tp,fp):
                        return {"TP":tp,"FP":fp,"FN":100-tp,"TN":n-100-fp,
                             "recall":tp/100,"precision":tp/(tp+fp),"false_positive_rate":fp/(n-100)}
                    annual.append({"GCM":g,"seed":seed,"epochs":ep,"year":year,
                     "checkpoint_sha256":"a"*64,
                     "FNO":c(20+seed%10+ep,10),"Persistence":c(60,30),
                     "truth_event_days":100,"denominator":n})
                these=[x for x in annual if (x["GCM"],x["seed"],x["epochs"])==(g,seed,ep)]
                def total(model):
                    q={k:sum(z[model][k] for z in these) for k in ("TP","FP","FN","TN")}
                    tp,fp,fn,tn=(q[k] for k in ("TP","FP","FN","TN"))
                    return {**q,"Recall":tp/(tp+fn),"Precision":tp/(tp+fp),"FPR":fp/(fp+tn)}
                f=total("FNO");p=total("Persistence")
                arm.append({"GCM":g,"seed":seed,"epochs":ep,
                  "FNO":f,"Persistence":p,
                  "FNO_minus_Persistence_recall_pp":100*(f["Recall"]-p["Recall"]),
                  "years_FNO_recall_lower":10,"years_FNO_recall_higher":0,
                  "checkpoint_sha256":"a"*64})
    return {"status":SOURCE_STATUS,"predeclared_arms":12,
      "GCMs":["CESM2","CNRM-CM6-1"],"years":list(range(2005,2015)),
      "previously_inspected_validation_not_blind":True,"posthoc_seed_selection_performed":False,
      "not_original_v626_1970s_assessment":True,"frozen_offset_K":0.,
      "source_original_train_only_monthly_P95_unchanged":True,
      "1970s_assessment_temperature_chunks_read":0,"future_SSP_temperature_chunks_read":0,
      "prospective_SSP_validation_established":False,
      "arm_summaries":arm,"annual_results":annual}
def test_exact_replay_expected_arms_and_ranges():
    d=source_audit(json.dumps(fixture()).encode())
    assert len(d["original_arm_rows"])==12
    assert len(d["within_seed_epoch_budget_contrasts"])==6
    assert len(d["GCM_epoch_seed_ranges"])==4
    assert all(x["seeds_FNO_lower_than_Persistence"]==3 for x in d["GCM_epoch_seed_ranges"])
def test_tamper_fails_closed():
    x=fixture();x["annual_results"][1]["Persistence"]["TP"]+=1
    with pytest.raises(ValueError):
        source_audit(json.dumps(x).encode())
    y=fixture();y["1970s_assessment_temperature_chunks_read"]=1
    with pytest.raises(ValueError):
        source_audit(json.dumps(y).encode())
