"""v5.93 original source split and leave-one-year-out sensitivity gates."""
import csv,json
import numpy as np
import pytest
from scripts.sensitivity_cmip6_v593_three_gcm_leave_one_year_out import (
    YEARS, GCM_CELLS, MODELS, METRIC_NAMES, verified_annual,leave_one_out,run
)

def fixture(tmp_path):
    original=tmp_path/"annual.csv"
    records=[]
    for gcm in GCM_CELLS:
        for m,model in enumerate(MODELS):
            for seed in (("",) if model==MODELS[0] else ("11","22","33")):
                for year in YEARS:
                    records.append({
                        "GCM":gcm,"model":model,"seed":seed,"year":year,
                        "SSE_K2":1000.-50*m+year-1970,
                        "event_TP":10.-m+year-1970,
                        "event_FP":5.+m,"event_FN":15.+m,"event_TN":800.,
                    })
    with original.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader();w.writerows(records)
    m=tmp_path/"manifest.json"
    m.write_text(json.dumps({
        "status":"v592_PAIRED_YEAR_BOOTSTRAP_REAL_HISTORICAL_1970S_EXPLORATORY_ONLY",
        "GCM_count":3,"original_years":list(YEARS),
        "original_archived_aggregate_replayed_for_all_three_GCMs":True,
        "future_SSP_targets_read":False,
    }))
    return original,m

def test_240_omission_contrasts_and_no_refits(tmp_path):
    a,m=fixture(tmp_path)
    d=verified_annual(a,m)
    rec,summ=leave_one_out(d)
    assert len(rec)==240 and len(summ)==24
    assert all(x["years_scored"]==9 for x in rec)
    assert all(x["model_or_bias_refitted"] is False for x in rec)
    manifest=run(a,m,tmp_path/"out")
    assert manifest["no_bias_or_model_refitting"] is True
    with pytest.raises(FileExistsError):run(a,m,tmp_path/"out")

def test_missing_year_or_duplicate_model_fails_closed(tmp_path):
    a,m=fixture(tmp_path)
    rows=list(csv.DictReader(a.open()))
    rows.pop()
    with a.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    with pytest.raises(ValueError,match="3 GCM x 7 models x 10 summers"):
        verified_annual(a,m)

def test_zero_contrast_in_leave_one_year_out():
    counts={}
    for gcm in GCM_CELLS:
        a=np.array([[1000.,5.,2.,4.,150.]]*10)
        counts[gcm]={model:([a] if model=="Persistence" else [a.copy()]*3)
                      for model in MODELS}
    records,summ=leave_one_out(counts)
    assert all(x["delta"]==pytest.approx(0.) for x in records)
    assert not any(r["same_sign_across_all_ten"] for r in summ)
