import csv,json
import numpy as np
import pytest

from scripts.analyze_cmip6_v569_multilead_persistence_reference import (
    analyze, qualified, metrics
)

def test_qualified_requires_three_consecutive_and_censors_window_edges():
    arr=np.array([0,1,1,0,1,1,1,0,1,1,0,1,1,1],dtype=bool)[:,None,None]
    found=qualified(arr)
    want=np.array([0,0,0,0,1,1,1,0,0,0,0,1,1,1],dtype=bool)
    assert np.array_equal(found[:,0,0],want)

def test_perfect_87_day_hindcast_has_one_recall_zero_fpr():
    truth=np.full((87,2,2),300.0)
    truth[8:13]+=2
    pred=truth.copy()
    p95=np.full((12,2,2),301.)
    scores=metrics(pred,truth,p95,np.array([6]*25+[7]*31+[8]*31),np.array([30.,35.]))
    assert scores["recall"]==pytest.approx(1.)
    assert scores["fpr"]==pytest.approx(0.)
    assert scores["rmse_K"]==0.

def make_archives(tmp_path,tamper=False):
    dirs={}
    for gcm in ("AWI","BCC","CAMS"):
        d=tmp_path/gcm;d.mkdir()
        dirs[gcm]=d
        for y in (2040,2050):
            for ssp in ("ssp245","ssp585"):
                # June1 through Aug31 inclusive = 92 native samples.
                series=np.full((92,2,3),300. + {"AWI":0.0,"BCC":0.1,"CAMS":0.2}[gcm] + (y-2040)*0.001 + (0.01 if ssp=="ssp585" else 0.),dtype=np.float32)
                series[13:20]+=4.
                series[32:40]+=4.
                series[63:69]+=4.
                x=series[:-1].copy();truth=series[1:].copy()
                if tamper and gcm=="AWI" and y==2040 and ssp=="ssp245":
                    x[1,0,0]+=1.
                filename=(f"{gcm}_{y}_{ssp}_original_native_daily_TAS.npz" if gcm!="BCC"
                          else f"BCC_{y}_{ssp}_original_daily_TAS.npz")
                np.savez_compressed(
                    d/filename,reference_TAS_K=truth,
                    persistence_TAS_K=x,
                    historical_monthly_p95_K=np.full((12,2,3),302.,dtype=np.float32),
                    target_month=np.array([6]*29+[7]*31+[8]*31,dtype=np.uint8),
                    native_latitude_degrees=np.array([30.,35.]))
    return dirs

def test_all_gcms_identical_target_87_day_horizons(tmp_path):
    dirs=make_archives(tmp_path)
    out=tmp_path/"result"
    report=analyze(dirs,out)
    assert report["data_rows"]==36
    assert report["fno_rollout_completed"] is False
    assert report["original_84row_strict_matching"]==81
    with (out/"common_target_87day_persistence_leads_1_3_5_all_conditions.csv").open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==36
    assert all(r["common_target_days"]=="87" for r in rows)
    assert set(int(r["lead_days"]) for r in rows)=={1,3,5}
    assert len({r["source_npz_sha256"] for r in rows})==12
    with (out/"three_GCM_persistence_leads_1_3_5_descriptive_means.csv").open() as f:
        summary=list(csv.DictReader(f))
    assert len(summary)==9
    with pytest.raises(FileExistsError):
        analyze(dirs,out)

def test_tampered_source_daily_lag_fails_closed(tmp_path):
    dirs=make_archives(tmp_path,tamper=True)
    with pytest.raises(ValueError,match="lag integrity"):
        analyze(dirs,tmp_path/"result")
