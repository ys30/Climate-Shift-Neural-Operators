"""v5.92: paired year (not pixel) bootstrap diagnostic contracts."""
import numpy as np
import pytest
from scripts.uncertainty_cmip6_v592_three_gcm_paired_year_bootstrap import (
    native_year_counts, metrics_for_years, paired_bootstrap, MODELS, METRICS,
)

def sample_counts():
    out={}
    x=np.array([[1000.+50*i,40+i,10+i,20+i,900+i] for i in range(10)],dtype=float)
    out[MODELS[0]]=[x]
    out[MODELS[1]]=[x+np.array([-70,1,2,2,0])+i*0.01 for i in range(3)]
    out[MODELS[2]]=[x+np.array([-80,0,2,3,0])+i*0.01 for i in range(3)]
    return out

def test_paired_year_bootstrap_resamples_ten_years_not_seeds():
    values,point=paired_bootstrap(sample_counts(),cells=529,iterations=120,seed=4)
    assert len(values)==2*len(METRICS)
    assert len(point)==3
    assert all(x["valid_bootstrap_replicates"]==120 for x in values)
    assert all(x["significance_or_pvalue_claimed"] is False for x in values)
    assert all(x["independent_GCM_or_seed_replication_claimed"] is False for x in values)
    assert any(x["observed_delta"]<0 for x in values if x["metric"]=="rmse_K")

def test_bootstrap_pairing_produces_identical_replicates_for_identical_model():
    d=sample_counts()
    d[MODELS[1]]=[d[MODELS[0]][0].copy() for _ in range(3)]
    res,_=paired_bootstrap(d,cells=529,iterations=120,seed=12)
    same=[x for x in res if x["model"]==MODELS[1]]
    assert all(x["observed_delta"]==pytest.approx(0) for x in same)
    assert all(x["paired_year_bootstrap_lower_2p5"]==pytest.approx(0) for x in same)
    assert all(x["paired_year_bootstrap_upper_97p5"]==pytest.approx(0) for x in same)

def test_native_year_counts_reject_missing_one_day():
    a=np.full((87,2,3),302,dtype=np.float32)
    p95=np.full((12,2,3),300,dtype=np.float32)
    month=np.asarray([6]*25+[7]*31+[8]*31)
    good=native_year_counts(a,a,p95,month,np.array([28,35]))
    assert np.all(good>=0)
    with pytest.raises(ValueError,match="87-target-day"):
        native_year_counts(a[:-1],a[:-1],p95,month[:-1],np.array([28,35]))
    with pytest.raises(ValueError,match="target months"):
        native_year_counts(a,a,p95,month[::-1],np.array([28,35]))

def test_metric_resample_keeps_original_year_as_atomic_unit():
    c=sample_counts()[MODELS[0]][0]
    z=metrics_for_years(c,np.arange(10),529)
    assert z.shape==(4,)
    assert z[0]==pytest.approx(np.sqrt(np.sum(c[:,0])/(10*87*529)))
    assert z[1]==pytest.approx(np.sum(c[:,1])/np.sum(c[:,1]+c[:,3]))
