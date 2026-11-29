"""E1 v5.51 source-verified GCM-level absolute matched-episode effect plotting."""
import csv
from copy import deepcopy
import pytest
from tests.test_cmip6_v549_three_gcm_matching_robustness import fixture
from scripts.audit_cmip6_v549_three_gcm_matching_robustness import audit
from scripts.render_cmip6_v551_three_gcm_matching_effects import validate,summarize,render,STATUS

def synthetic():
    return audit(fixture())

def test_source_lock_and_all_three_GCM_policy_means():
    rows=validate(synthetic())
    summaries=summarize(rows)
    assert len(rows)==36 and len(summaries)==9
    assert {s["gcm"] for s in summaries}=={"AWI","BCC","CAMS"}
    assert all(s["correlated_year_SSP_cases"]==4 for s in summaries)
    assert all(s["persistence_minus_fno_1x_recall_pp_cases_defined"]==4 for s in summaries)

def test_not_accept_unreproduced_source_or_changed_run():
    d=synthetic()
    d["original_episode_greedy_reference_reproduced_for_all_GCMs"]=False
    with pytest.raises(ValueError,match="source|original-frozen"):validate(d)
    d=synthetic();d["source_runs"]["CAMS"]=46189482368
    with pytest.raises(ValueError,match="original-frozen"):validate(d)

def test_disallow_missing_case_or_tampered_Recall():
    d=synthetic();d["paired_36_policy_cells"].pop()
    with pytest.raises(ValueError,match="incomplete"):validate(d)
    d=synthetic();d["paired_36_policy_cells"][0]["fno_1x_episode_recall"]+=.05
    with pytest.raises(ValueError,match="Tampered"):validate(d)

def test_disallow_tampered_direction_counts():
    d=synthetic();d["policy_direction_counts"]["greedy_0"]["persistence_minus_fno_1x_recall_pp"]["positive"]-=1
    with pytest.raises(ValueError,match="direction counts"):validate(d)

def test_render_five_GCM_panels_and_all_original_cases(tmp_path):
    pytest.importorskip("matplotlib")
    d=synthetic();rows=validate(d);out=tmp_path/"v551"
    r=render(rows,d,out)
    assert r["status"]==STATUS
    assert r["independent_GCM_members"]==3
    assert r["GCM_policy_summary_rows"]==9
    assert len(list(out.glob("fig_v551_*.png")))==5
    with (out/"v551_36_original_matched_policy_cases.csv").open() as f:
        assert len(list(csv.DictReader(f)))==36
    with (out/"v551_9_GCM_policy_absolute_effects.csv").open() as f:
        assert len(list(csv.DictReader(f)))==9
    note=(out/"E1_v551_manuscript_effect_sizes.md").read_text()
    assert "not a confidence interval" in note
    with pytest.raises(FileExistsError):render(rows,d,out)
