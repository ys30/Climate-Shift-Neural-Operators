"""Synthetic forensic mismatch inventory, never a verified GCM experiment."""
import csv
import json
import pytest
from test_cmip6_v568_zero_offset_end_to_end import build_synthetic_fixture
from scripts.diagnose_cmip6_v568_84row_source_differences import diagnose

@pytest.mark.parametrize("corrupt", [False, True])
def test_forensic_inventory_all_84_rows_preserves_strict_source_gate(tmp_path,corrupt):
    audit,dirs=build_synthetic_fixture(tmp_path,corrupt=corrupt)
    path=tmp_path/"forensics"
    report=diagnose(audit,dirs,path)
    assert report["status"]=="DIAGNOSTIC_ONLY_NOT_SOURCE_VERIFIED"
    assert report["strict_original_84row_gate_verified"] is False
    assert report["original_frozen_source_rows_examined"]==84
    rows=list(csv.DictReader(
        (path/"v568_full_84row_direct_vs_reconstructed_differences.csv").open()))
    assert len(rows)==84
    assert set(report["summary_by_GCM"])=={"AWI","BCC","CAMS"}
    if corrupt:
        assert report["strict_failed_rows"]>=1
        assert any(row["strict_original_gate_failed"]=="True" for row in rows)
    else:
        assert report["strict_failed_rows"]==0
    assert json.loads(
        (path/"v568_84row_source_mismatch_diagnostics.json").read_text()
    )["strict_original_84row_gate_verified"] is False
    with pytest.raises(FileExistsError):
        diagnose(audit,dirs,path)
