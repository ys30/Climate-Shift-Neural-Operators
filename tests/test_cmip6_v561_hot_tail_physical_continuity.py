"""v5.61 original frozen Historical-only FNO4×/1× physical hot event continuity."""
import csv
from copy import deepcopy
import pytest
from scripts.audit_cmip6_v556_three_gcm_physical_gaps import audit
from tests.test_cmip6_v556_three_gcm_physical_gaps import samples
from scripts.audit_cmip6_v561_hot_tail_physical_continuity import check,summarize,produce,STATUS

def source():
    return audit(samples())

def test_original_84_seed_rows_and_12_case_4x_source_repro():
    rows=check(source())
    assert len(rows)==12 and {r["gcm"] for r in rows}=={"AWI","BCC","CAMS"}
    summary,signs=summarize(rows)
    assert len(summary)==3
    assert all(sum(d.values())==12 for d in signs.values())

def test_reject_wrong_original_checkpoint_or_parent_audit():
    d=source();d["original_historical_only_checkpoint_count"]=53
    with pytest.raises(ValueError,match="source-locked"):check(d)
    d=source();d["source_runs"]["CAMS"]=999
    with pytest.raises(ValueError,match="source-locked"):check(d)

def test_reject_changing_4x_contrast_or_seed_values():
    d=source();d["paired_12_physical_gap_cases"][0]["fno_4x_minus_1x_physical_internal_gap_fraction"]+=2
    with pytest.raises(ValueError,match="not equal"):check(d)
    d=source();d["original_source_rows"][0]["physical_internal_gap_fraction"]+=.03
    # Persistence source row not used by 4x vs 1x source-derived seed cross-check.
    d["original_source_rows"][1]["physical_internal_gap_fraction"]+=.03
    with pytest.raises(ValueError,match="differs"):check(d)

def test_reject_seed_omission_and_no_pseudoreplicate_3_gcm_rows():
    d=source();d["original_source_rows"].pop()
    with pytest.raises(ValueError,match="84"):check(d)
    d=source();d["original_source_rows"][1]["seed"]=99
    with pytest.raises(ValueError,match="three Historical"):check(d)

def test_source_reproducible_12_case_and_3_gcm_exports(tmp_path):
    p=tmp_path/"v561"
    report=produce(source(),p)
    assert report["status"]==STATUS
    assert report["independent_GCM_count"]==3 and report["correlated_cases"]==12
    with (p/"v561_12_GCM_year_SSP_fno_4x_vs_1x.csv").open() as f:
        assert len(list(csv.DictReader(f)))==12
    with (p/"v561_three_GCM_fno_4x_vs_1x_summary.csv").open() as f:
        assert len(list(csv.DictReader(f)))==3
    with pytest.raises(FileExistsError):produce(source(),p)
