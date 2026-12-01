"""Synthetic contracts for AWI/CAMS original frozen daily exporter.

Mock data verify orchestration only. Results are NOT real CMIP6 predictions.
"""
import numpy as np
import pytest
import scripts.export_cmip6_v568_awi_cams_native_daily_tas as ex

@pytest.mark.parametrize("gcm,shape",[
    ("AWI",(91,1,26,27)),
    ("CAMS",(91,1,23,23)),
])
def test_export_preserves_six_seed_forecasts_and_blocks_calibration(tmp_path,monkeypatch,gcm,shape):
    y=np.full(shape,297,dtype=np.float32)
    x=y.copy()
    months=np.array([6]*29+[7]*31+[8]*31,dtype=np.int64)
    p95=np.full((12,*shape[2:]),300,dtype=np.float32)
    lat=np.linspace(25,50,shape[2])
    frozen={
        "local_p95":p95,"p95":p95,
        "latitude":lat,"lat":lat,
        "lon":np.linspace(236,259,shape[3]),
        "shape":shape[2:],"historical_lon_bounds":[236,259],
    }
    monkeypatch.setattr(ex,"reference_gate",lambda *args:None)
    monkeypatch.setattr(ex,"cams_gate",lambda *args:None)
    monkeypatch.setattr(ex,"read_awi_91",lambda *args,**kwargs:(x,y,months,{"mock":True}))
    monkeypatch.setattr(ex,"real_future_91",lambda *args,**kwargs:(x,y,months,{"mock":True}))
    monkeypatch.setattr(ex,"awi_predict",lambda f,m,w,s,x:x+w/100+s/10000)
    monkeypatch.setattr(ex,"fixed_prediction",lambda f,m,w,s,x:x+w/100+s/10000)
    monkeypatch.setattr(ex,"event",lambda *args:{"event_day_recall":.4,"event_day_precision":.6})
    monkeypatch.setattr(ex,"check_match",lambda *args:None)
    monkeypatch.setattr(ex,"summarize",lambda rows,k:.4 if k=="event_day_recall" else .6)
    reference={"scenarios":{s:{
        "persistence":{"event_day_recall":.4,"event_day_precision":.6},
        "models":{"fno":{str(w):{
            "event_day_recall":{"mean":.4},
            "event_day_precision":{"mean":.6}} for w in (0,3)}}}
        for s in ("ssp245","ssp585")}}
    row={s:{"store":"mock"} for s in ("ssp245","ssp585")}
    d=ex.export(gcm,frozen,row,{str(i):"sha" for i in range(18)},
                reference,reference,tmp_path/"out")
    assert len(d["cases"])==4
    assert d["calibration_performed"] is False
    with np.load(tmp_path/"out"/d["cases"][0]["archive"],allow_pickle=False) as z:
        assert z["reference_TAS_K"].shape==shape[0:1]+shape[2:]
        assert len([k for k in z.files if k.startswith("fno_weight_")])==6
        assert not np.array_equal(z["fno_weight_0_seed_11_TAS_K"],
                                  z["fno_weight_0_seed_22_TAS_K"])
    with pytest.raises(FileExistsError):
        ex.export(gcm,frozen,row,{str(i):"sha" for i in range(18)},
                  reference,reference,tmp_path/"out")
    bad_months=months.copy()
    bad_months[29:31]=[6,7]  # preserve legal labels, violate native day order
    monkeypatch.setattr(ex,"read_awi_91",lambda *args,**kwargs:(x,y,bad_months,{"mock":True}))
    monkeypatch.setattr(ex,"real_future_91",lambda *args,**kwargs:(x,y,bad_months,{"mock":True}))
    with pytest.raises(ValueError,match="91-day target-month sequence"):
        ex.export(gcm,frozen,row,{str(i):"sha" for i in range(18)},
                  reference,reference,tmp_path/"bad_month_export")

def test_reference_gate_failure_prohibits_export(tmp_path,monkeypatch):
    monkeypatch.setattr(ex,"reference_gate",lambda *args: (_ for _ in ()).throw(ValueError("source drift")))
    with pytest.raises(ValueError,match="source drift"):
        ex.export("AWI",{}, {},{}, {},{},tmp_path/"out")
    assert not (tmp_path/"out").exists()
