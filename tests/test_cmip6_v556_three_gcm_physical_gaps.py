"""E1 v5.56: three independent GCM frozen physical gap audit integrity."""
import csv
from copy import deepcopy
import numpy as np
import pytest
from scripts.audit_cmip6_v556_three_gcm_physical_gaps import audit,save,SOURCES,FIELDS,STATUS
from scripts.evaluate_cmip6_v553_awi_physical_splits import diagnostic

def samples():
    truth=np.full((91,1,3,3),290.,dtype=np.float32)
    pred=truth.copy();truth[10:20,0,1,1]=310.
    pred[10:14,0,1,1]=310.;pred[15:20,0,1,1]=310.
    months=np.full(91,6,dtype=int);lat=np.array([26.,35.,43.])
    p95=np.full((12,3,3),300.,dtype=np.float32)
    m=diagnostic(pred,truth,months,p95,lat)
    out={}
    for name,(gcm,status,run) in SOURCES.items():
        rows=[]
        for year in (2040,2050):
            for ssp in ("ssp245","ssp585"):
                for model,multiplier,seeds in (("persistence",None,(None,)),
                                               ("fno",1,(11,22,33)),
                                               ("fno",4,(11,22,33))):
                    rows.extend({"year":year,"scenario":ssp,"model":model,
                        "historical_multiplier":multiplier,"seed":seed,**deepcopy(m)}
                        for seed in seeds)
        out[name]={"status":status,"source_model":gcm,
            "original_source_run":{"AWI":46176510328,"BCC":46179190363,"CAMS":46208969647}[name],
            "original_v"+{"AWI":"546","BCC":"547","CAMS":"548"}[name]+
              "_policies_and_event_day_metrics_reproduced":True,
            "original_historical_checkpoint_sha":{str(i):"a"*64 for i in range(18)},
            "original_historical_checkpoint_count":18,
            "independent_GCM_count":1,"ssp_fitted":False,
            "years":[2040,2050],"scenarios":["ssp245","ssp585"],"records":rows}
    return out

def test_exact_three_source_audit_and_correlation_counts():
    d=audit(samples())
    assert d["status"]==STATUS and d["independent_GCM_count"]==3
    assert len(d["original_source_rows"])==84
    assert len(d["paired_12_physical_gap_cases"])==12
    assert len(d["three_GCM_case_descriptive_summary"])==3
    assert all(sum(s.values())==12 for s in d["direction_counts"].values())

def test_reject_corrupt_checkpoint_source():
    d=samples();d["CAMS"]["original_historical_checkpoint_sha"]={}
    with pytest.raises(ValueError,match="provenance"):audit(d)

def test_reject_missing_seed_or_wrong_source():
    d=samples();d["BCC"]["records"].pop()
    with pytest.raises(ValueError,match="28"):audit(d)
    d=samples();d["AWI"]["original_source_run"]=999
    with pytest.raises(ValueError,match="provenance"):audit(d)

def test_reject_changed_strict_split_without_matching_basis():
    d=samples();d["AWI"]["records"][0]["physical_strict_split_fraction"]=0.99
    with pytest.raises(ValueError,match="Mismatch"):audit(d)

def test_results_and_summary_written(tmp_path):
    result=audit(samples());p=tmp_path/"result";save(result,p)
    assert (p/"v556_three_GCM_physical_gaps.json").exists()
    with (p/"v556_12_GCM_physical_gap_cases.csv").open() as f:
        assert len(list(csv.DictReader(f)))==12
    with (p/"v556_three_GCM_physical_gap_summary.csv").open() as f:
        assert len(list(csv.DictReader(f)))==3
    with pytest.raises(FileExistsError):save(result,p)
