"""v5.59 source-frozen 3-GCM physical continuity paper figures."""
from copy import deepcopy
import csv
import pytest
from scripts.audit_cmip6_v556_three_gcm_physical_gaps import audit
from tests.test_cmip6_v556_three_gcm_physical_gaps import samples
from scripts.render_cmip6_v559_three_gcm_physical_gaps import verified,make,STATUS

def fixture():
    return audit(samples())

def test_12_original_cases_and_all_three_independent_GCM():
    rows=verified(fixture())
    assert len(rows)==12 and len({r["gcm"] for r in rows})==3

def test_original_run_and_count_guards_fail_closed():
    x=fixture();x["source_runs"]["CAMS"]=999
    with pytest.raises(ValueError,match="source-frozen"):verified(x)
    x=fixture();x["original_historical_only_checkpoint_count"]=53
    with pytest.raises(ValueError,match="source-frozen"):verified(x)
    x=fixture();x["paired_12_physical_gap_cases"].pop()
    with pytest.raises(ValueError,match="12 unique"):verified(x)

def test_signed_physical_source_cannot_be_silently_changed():
    x=fixture();x["paired_12_physical_gap_cases"][0][
        "fno_1x_minus_persistence_physical_strict_split_fraction"]=13.0
    with pytest.raises(ValueError,match="assignment invariant"):verified(x)

def test_four_figures_are_source_provenanced_and_summary_is_only_three_models(tmp_path):
    pytest.importorskip("matplotlib")
    src=fixture();folder=tmp_path/"figures"
    m=make(src,folder)
    assert m["status"]==STATUS
    assert m["independent_GCM_members"]==3
    assert len(m["plots"])==4
    for f in m["plots"]:assert (folder/f).stat().st_size>8000
    with (folder/"v559_original_12_GCM_year_SSP_effects.csv").open() as f:
        assert len(list(csv.DictReader(f)))==12
    with (folder/"v559_three_independent_GCM_summaries.csv").open() as f:
        assert len(list(csv.DictReader(f)))==3
    assert "NOT independent samples" in (folder/"E1_v559_manuscript_figures_and_caption.md").read_text()
    with pytest.raises(FileExistsError):make(src,folder)
