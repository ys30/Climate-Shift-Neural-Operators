"""Synthetic-only fixed-grid tests; no physical GCM results asserted."""
import csv
import json
import numpy as np
import pytest

from scripts.sweep_cmip6_v568_verified_fixed_offsets import (
    sweep, OFFSETS_K, STATUS,
)
from scripts.audit_cmip6_v568_zero_offset_against_v565 import run as verify_84
from test_cmip6_v568_zero_offset_end_to_end import build_synthetic_fixture

def test_source_verified_fixed_grid_is_descriptive_not_calibrated(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    output=tmp_path/"grid"
    attestation=tmp_path/"verified84.json"
    verify_84(audit,dirs,attestation)
    report=sweep(audit,dirs,output,verified_report=attestation)
    assert report["status"]==STATUS
    assert report["n_rows"]==372
    assert report["original_zero_offset_rows_verified"]==84
    assert report["source_attestation_enforced"] is True
    assert report["future_SSP_offset_selection_performed"] is False
    assert report["historical_only_calibration_performed"] is False
    assert report["fixed_predeclared_offsets_K"]==list(OFFSETS_K)
    rows=list(csv.DictReader((output/"v568_372_fixed_grid_seed_rows.csv").open()))
    assert len(rows)==372
    assert len([r for r in rows if r["offset_K"]=="0.0"])==84
    assert len([r for r in rows if r["model"]=="persistence"])==12
    assert len({(r["gcm"],r["year"],r["scenario"]) for r in rows})==12
    with pytest.raises(FileExistsError):
        sweep(audit,dirs,output,verified_report=attestation)

def test_source_mismatch_blocks_all_future_offset_results(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    attestation=tmp_path/"verified84.json"
    verify_84(audit,dirs,attestation)
    data=json.loads(audit.read_text())
    data["original_source_rows"][0]["FP_area"]+=1
    audit.write_text(json.dumps(data))
    # Restore attested input hash to reach replay metric gate:
    # an altered original source is rejected before accessing predictions.
    out=tmp_path/"grid"
    with pytest.raises(ValueError,match="incomplete or incompatible original 84-row attestation"):
        sweep(audit,dirs,out,verified_report=attestation)
    assert not out.exists()

def test_missing_frozen_case_blocks_all_future_offset_results(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    attestation=tmp_path/"verified84.json"
    verify_84(audit,dirs,attestation)
    file=dirs["BCC"]/"v568_BCC_native_daily_export_manifest.json"
    data=json.loads(file.read_text())
    data["cases"].pop()
    file.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="differ from 84-row attestation"):
        sweep(audit,dirs,tmp_path/"grid",verified_report=attestation)
    assert not (tmp_path/"grid").exists()

def test_downstream_attestation_rejects_modified_manifest_even_with_valid_npz(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    attestation=tmp_path/"verified84.json"
    verify_84(audit,dirs,attestation)
    path=dirs["BCC"]/"v568_BCC_native_daily_export_manifest.json"
    data=json.loads(path.read_text())
    data["diagnostic_note"]="added after original 84-row source verification"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="differ from 84-row attestation"):
        sweep(audit,dirs,tmp_path/"grid",verified_report=attestation)
    assert not (tmp_path/"grid").exists()

def test_downstream_attestation_rejects_replaced_source_archive(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    attestation=tmp_path/"verified84.json"
    verify_84(audit,dirs,attestation)
    manifest=dirs["AWI"]/"v568_AWI_daily_export_manifest.json"
    data=json.loads(manifest.read_text())
    data["cases"][0]["sha256"]="0"*64
    manifest.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="differ from 84-row attestation"):
        sweep(audit,dirs,tmp_path/"grid",verified_report=attestation)
    assert not (tmp_path/"grid").exists()

def test_direct_python_api_cannot_bypass_84row_source_attestation(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    with pytest.raises(ValueError,match="attestation required"):
        sweep(audit,dirs,tmp_path/"grid")
    assert not (tmp_path/"grid").exists()

def test_zero_predicted_events_have_undefined_not_zero_or_nan_precision():
    from scripts.cmip6_v568_threshold_kernel import OperatingPoint
    from scripts.sweep_cmip6_v568_verified_fixed_offsets import safe_precision
    no_prediction=OperatingPoint(tp=0.0,fp=0.0,fn=3.0,tn=100.0)
    assert safe_precision(no_prediction) is None
    assert no_prediction.recall==0.0 and no_prediction.fpr==0.0
    assert safe_precision(OperatingPoint(tp=2.0,fp=0.0,fn=1.0,tn=100.0))==1.0
    assert safe_precision(OperatingPoint(tp=1.0,fp=1.0,fn=2.0,tn=99.0))==0.5

def test_undefined_precision_serializes_to_empty_csv_not_nan(tmp_path):
    import csv
    from scripts.cmip6_v568_threshold_kernel import OperatingPoint
    from scripts.sweep_cmip6_v568_verified_fixed_offsets import safe_precision
    target=tmp_path/"rows.csv"
    with target.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=["precision","recall","fpr"])
        writer.writeheader()
        op=OperatingPoint(0.0,0.0,3.0,100.0)
        writer.writerow({"precision":safe_precision(op),"recall":op.recall,"fpr":op.fpr})
    row=next(csv.DictReader(target.open()))
    assert row=={"precision":"","recall":"0.0","fpr":"0.0"}
