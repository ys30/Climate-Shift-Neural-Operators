"""Synthetic-only fixed-grid tests; no physical GCM results asserted."""
import csv
import json
import numpy as np
import pytest

from scripts.sweep_cmip6_v568_verified_fixed_offsets import (
    sweep, OFFSETS_K, STATUS,
)
from tests.test_cmip6_v568_zero_offset_end_to_end import build_synthetic_fixture

def test_source_verified_fixed_grid_is_descriptive_not_calibrated(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    output=tmp_path/"grid"
    report=sweep(audit,dirs,output)
    assert report["status"]==STATUS
    assert report["n_rows"]==372
    assert report["original_zero_offset_rows_verified"]==84
    assert report["future_SSP_offset_selection_performed"] is False
    assert report["historical_only_calibration_performed"] is False
    assert report["fixed_predeclared_offsets_K"]==list(OFFSETS_K)
    rows=list(csv.DictReader((output/"v568_372_fixed_grid_seed_rows.csv").open()))
    assert len(rows)==372
    assert len([r for r in rows if r["offset_K"]=="0.0"])==84
    assert len([r for r in rows if r["model"]=="persistence"])==12
    assert len({(r["gcm"],r["year"],r["scenario"]) for r in rows})==12
    with pytest.raises(FileExistsError):
        sweep(audit,dirs,output)

def test_source_mismatch_blocks_all_future_offset_results(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path,corrupt=True)
    out=tmp_path/"grid"
    with pytest.raises(ValueError,match="source confusion mismatch"):
        sweep(audit,dirs,out)
    assert not out.exists()

def test_missing_frozen_case_blocks_all_future_offset_results(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    file=dirs["BCC"]/"v568_BCC_native_daily_export_manifest.json"
    data=json.loads(file.read_text())
    data["cases"].pop()
    file.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="source gates"):
        sweep(audit,dirs,tmp_path/"grid")
    assert not (tmp_path/"grid").exists()
