"""E1 v5.65 exact original GCM weighted 3-day event confusion and FPR."""
from copy import deepcopy
import csv
import numpy as np
import pytest
from scripts.audit_cmip6_v565_three_gcm_weighted_event_day_confusion import (
    SOURCES,CONDITIONS,MODELS,STATUS,row_counts,input_grid,audit,build)

def fixture():
    durations={};matching={};grids={}
    for g,(name,ds,ms,*_) in SOURCES.items():
        nlat,nlon=(26,27) if g=="AWI" else (23,23)
        grids[g]={"nlat":nlat,"nlon":nlon,
                  "lat_cos_weight_sum":nlat*.8,
                  "native_91_day_total_area_weight":91*nlat*nlon*.8}
        truth=21.5
        drows=[];mrows=[]
        for year,scenario in CONDITIONS:
            for k in (2,3,5):
                for model,weight in (("persistence",None),("fno",1),("fno",4)):
                    recall,precision=((.5,.9) if model=="persistence" else
                                      ((.6,.8) if weight==1 else (.8,.7)))
                    drows.append({"year":year,"scenario":scenario,"model":model,
                                  "historical_multiplier":weight,"min_days":k,
                                  "observed_event_day_area_weight":truth,
                                  "predicted_event_day_area_weight":truth*recall/precision})
            for model,weight,seed in MODELS:
                recall,precision=((.5,.9) if model=="persistence" else
                                  ((.6,.8) if weight==1 else (.8,.7)))
                mrows.append({"year":year,"scenario":scenario,"model":model,
                    "historical_multiplier":weight,"seed":seed,
                    "three_day_event_day_recall":recall,
                    "three_day_event_day_precision":precision})
        sha={str(i):"abcdef"*10 for i in range(18)}
        durations[g]={"status":ds,"source_model":name,
            "independent_GCM_count":1,"ssp_fitted":False,
            "all_original_three_day_reference_scores_reproduced":True,
            "n_original_frozen_checkpoints":18,"checkpoint_sha":sha,
            "years":[2040,2050],"scenarios":["ssp245","ssp585"],
            "records":drows}
        matching[g]={"status":ms,"source_model":name,
            "independent_GCM_count":1,"ssp_fitted":False,
            "original_three_day_event_day_metrics_reproduced":True,
            "original_frozen_checkpoint_count":18,
            "original_frozen_checkpoint_sha":sha,
            "years":[2040,2050],"scenarios":["ssp245","ssp585"],
            "records":mrows}
    return durations,matching,grids

def test_confusion_matrix_uses_true_non_event_denominator_not_precision():
    d=row_counts(20.,.75,.60,100.)
    assert d["TP_area"]==pytest.approx(15.)
    assert d["FP_area"]==pytest.approx(10.)
    assert d["FN_area"]==pytest.approx(5.)
    assert d["TN_area"]==pytest.approx(70.)
    assert d["false_positive_rate"]==pytest.approx(.125)
    assert d["false_discovery_rate"]==pytest.approx(.4)
    assert sum(d[k] for k in ("TP_area","FP_area","FN_area","TN_area"))==pytest.approx(100.)

def test_missing_reference_negative_denominator_and_zero_precision_fail_closed():
    with pytest.raises(ValueError,match="out of support"):
        row_counts(0.,.5,.5,100.)
    with pytest.raises(ValueError,match="out of support"):
        row_counts(20.,.5,0.,100.)

def test_original_three_member_gcm_source_join():
    d,m,g=fixture();rows,cases=audit(d,m,g)
    assert len(rows)==84 and len(cases)==12
    assert {r["gcm"] for r in rows}==set(SOURCES)
    assert all(x["fno_4x_minus_1x_false_positive_rate_pp"]>0 for x in cases)

def test_corrupted_forecast_area_rejects_source_reconstruction():
    d,m,g=fixture()
    d["AWI"]["records"][4]["predicted_event_day_area_weight"]+=1.
    with pytest.raises(ValueError,match="source|Source|reproduction|mismatch"):
        audit(d,m,g)

def test_corrupted_historical_checkpoint_rejects():
    d,m,g=fixture();m["CAMS"]["original_frozen_checkpoint_sha"]={}
    with pytest.raises(ValueError,match="provenance"):audit(d,m,g)

def test_historical_latitude_area_from_actual_npz(tmp_path):
    p=tmp_path/"historical.npz"
    np.savez(p,y=np.zeros((2,1,3,4),dtype=np.float32),
             latitude=np.array([30.,40.,50.]))
    v=input_grid(p,"CAMS",(None,None))
    assert v["nlat"]==3 and v["nlon"]==4
    assert v["native_91_day_total_area_weight"]==pytest.approx(
        91*4*sum(np.cos(np.deg2rad([30.,40.,50.]))))
    with pytest.raises(ValueError,match="grid shape"):
        input_grid(p,"AWI",(26,27))

def test_write_verifiable_exact_84_seed_and_12_case_exports(tmp_path):
    d,m,g=fixture();p=tmp_path/"e1v565"
    result=build(d,m,g,p)
    assert result["status"]==STATUS
    assert result["independent_GCM_count"]==3
    assert result["all_source_predicted_event_day_weights_reproduced"] is True
    with (p/"v565_84_weighted_confusion_seed_rows.csv").open() as f:
        assert len(list(csv.DictReader(f)))==84
    with (p/"v565_12_GCM_year_SSP_false_positive_rate_contrasts.csv").open() as f:
        assert len(list(csv.DictReader(f)))==12
    with pytest.raises(FileExistsError):build(d,m,g,p)
