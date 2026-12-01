"""Synthetic test of BCC native forecast exporter; no source success claimed."""
from pathlib import Path
import json
import numpy as np
import pytest
import scripts.export_cmip6_v568_bcc_native_daily_tas as exp

class FakeFrozen(dict):
    pass

def fake_frozen():
    return {
        "checkpoints": {("fno",w,s): {} for w in (0,1,3) for s in (11,22,33)}
            | {("unet",w,s): {} for w in (0,1,3) for s in (11,22,33)},
        "checkpoint_sha_by_model": {f"fake_{j}":"sha" for j in range(18)},
        "p95": np.full((12,23,23), 300.),
        "lat": np.linspace(25.,50.,23),
        "lon": np.linspace(235.,260.,23),
    }

def test_export_refuses_incomplete_frozen_archive(tmp_path):
    frozen=fake_frozen()
    frozen["checkpoints"].pop(next(iter(frozen["checkpoints"])))
    with pytest.raises(ValueError, match="18 frozen"):
        exp.export(frozen, {}, {}, {}, tmp_path/"source")

def test_export_does_not_write_on_bad_reference(tmp_path,monkeypatch):
    frozen=fake_frozen()
    def fail(*args):
        raise ValueError("original reference gate failed")
    monkeypatch.setattr(exp,"gate",fail)
    with pytest.raises(ValueError,match="original reference"):
        exp.export(frozen, {}, {}, {}, tmp_path/"source")
    assert not (tmp_path/"source").exists()

def test_source_export_keeps_seed_arrays_separate(tmp_path,monkeypatch):
    # Original reference gate and inference are mocked only for code behavior.
    # This test never creates or validates real GCM outcomes.
    frozen=fake_frozen()
    monkeypatch.setattr(exp,"gate",lambda *args:None)
    monkeypatch.setattr(exp,"get_model",lambda m:{"ssp245":{"store":"mock"},"ssp585":{"store":"mock"}})
    X=np.full((91,1,23,23),290.,dtype=np.float32)
    Y=X.copy()
    months=np.array([6]*29+[7]*31+[8]*31)
    monkeypatch.setattr(exp,"read_bcc_91",lambda *args,**kwargs:(X,Y,months,{"mock_source":True}))
    monkeypatch.setattr(exp,"predict",lambda frozen,model,weight,seed,X:
                        X+weight*.01+seed*.0001)
    monkeypatch.setattr(exp,"event",lambda *args,**kwargs:
                        {"event_day_recall":.5,"event_day_precision":.25})
    monkeypatch.setattr(exp,"check_match",lambda *args,**kwargs:None)
    monkeypatch.setattr(exp,"summarize",lambda rows,metric:.5 if metric=="event_day_recall" else .25)
    references = {
        "scenarios": {
            s:{"persistence":{"event_day_recall":.5,"event_day_precision":.25},
               "models":{"fno":{str(w):{
                   "event_day_recall":{"mean":.5},
                   "event_day_precision":{"mean":.25}} for w in (0,3)}}}
            for s in ("ssp245","ssp585")
        }}
    result=exp.export(frozen,{},references,references,tmp_path/"out")
    assert result["calibration_performed"] is False
    assert len(result["cases"])==4
    with np.load(tmp_path/"out"/result["cases"][0]["archive"],allow_pickle=False) as z:
        assert z["reference_TAS_K"].shape==(91,23,23)
        assert len([k for k in z.files if k.startswith("fno_weight_")])==6
        assert not np.array_equal(z["fno_weight_0_seed_11_TAS_K"],
                                  z["fno_weight_0_seed_22_TAS_K"])
    invalid_months=months.copy()
    invalid_months[29]=6
    monkeypatch.setattr(exp,"read_bcc_91",lambda *args,**kwargs:
                        (X,Y,invalid_months,{"mock_source":True}))
    with pytest.raises(ValueError,match="91-day BCC target-month sequence"):
        exp.export(frozen,{},references,references,tmp_path/"misaligned")
