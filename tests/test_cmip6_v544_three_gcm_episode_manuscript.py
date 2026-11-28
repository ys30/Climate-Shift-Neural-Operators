"""E1 v5.44 verify source-locked four episode manuscript figure panels."""
import json,csv
import pytest
from scripts.audit_cmip6_v543_three_gcm_episodes import audit
from tests.test_cmip6_v543_three_gcm_episodes import sample
from scripts.render_cmip6_v544_three_gcm_episodes import validate,render,STATUS,FIELDS

def reference():
    return audit(sample())

def test_complete_three_original_GCM_evidence():
    rows=validate(reference())
    assert len(rows)==12
    assert len({r["gcm"] for r in rows})==3

def test_missing_original_three_day_reproduction_rejected():
    d=reference();d["original_three_day_event_day_metrics_reproduced_for_all_GCMs"]=False
    with pytest.raises(ValueError,match="evidence gate"):validate(d)

def test_tampered_seed_means_rejected():
    d=reference();d["paired_12_GCM_year_SSP_episode_findings"][0]["fno_1x_episode_recall"]+=.1
    with pytest.raises(ValueError,match="contrast disagrees"):validate(d)

def test_missing_case_rejected():
    d=reference();d["paired_12_GCM_year_SSP_episode_findings"].pop()
    with pytest.raises(ValueError,match="Missing/duplicated"):validate(d)

def test_undefined_interior_duration_remains_null_not_zero():
    d=reference();r=d["paired_12_GCM_year_SSP_episode_findings"][0]
    r["fno_1x_mean_matched_interior_duration_bias_days"]=None
    r["fno_1x_minus_persistence_duration_bias_days"]=None
    key="fno_1x_duration_bias_change_vs_persistence"
    d["direction_counts"][key]["equal"]-=1
    d["direction_counts"][key]["defined"]-=1
    d["direction_counts"][key]["undefined"]+=1
    assert len(validate(d))==12

def test_render_four_panels_and_full_csv(tmp_path):
    pytest.importorskip("matplotlib")
    d=reference();rows=validate(d);out=tmp_path/"output"
    result=render(rows,d,out)
    assert result["status"]==STATUS
    assert len(list(out.glob("fig_v544_*.png")))==4
    with (out/"table_v544_12_GCM_episode_paired_cases.csv").open() as f:
        assert len(list(csv.DictReader(f)))==12
    m=(out/"E1_v544_matched_episode_manuscript_results.md").read_text()
    assert "not tracked spatial heatwave objects" in m
    with pytest.raises(FileExistsError):render(rows,d,out)
