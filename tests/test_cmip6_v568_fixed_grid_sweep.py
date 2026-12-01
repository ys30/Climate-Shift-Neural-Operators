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
    assert report["monotone_recall_fpr_across_fixed_offsets_verified"] is True
    assert report["fixed_reference_confusion_denominators_verified"] is True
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

def test_fixed_offset_monotonicity_rejects_counterexample_and_missing_offset():
    from scripts.sweep_cmip6_v568_verified_fixed_offsets import (
        validate_fixed_offset_monotonicity,
    )
    rows=[]
    for gcm in ("AWI","BCC","CAMS"):
        for year in (2040,2050):
            for scenario in ("ssp245","ssp585"):
                for weight in (1,4):
                    for seed in (11,22,33):
                        for i,offset in enumerate(OFFSETS_K):
                            rows.append({
                                "gcm":gcm,"year":year,"scenario":scenario,
                                "model":"fno","historical_multiplier":weight,
                                "seed":seed,"offset_K":offset,
                                "TP_area":float(i),"FP_area":float(i),
                                "FN_area":float(10-i),"TN_area":float(100-i),
                                "recall":i/10,"fpr":i/100,
                            })
    assert validate_fixed_offset_monotonicity(rows) is True
    rows[3]["fpr"]=-0.01
    with pytest.raises(ValueError,match="monotonicity"):
        validate_fixed_offset_monotonicity(rows)
    rows[3]["fpr"]=0.03
    rows.pop()
    with pytest.raises(ValueError,match="Missing or repeated predeclared offset"):
        validate_fixed_offset_monotonicity(rows)

def test_fixed_offset_source_denominator_drift_rejected():
    from scripts.sweep_cmip6_v568_verified_fixed_offsets import (
        validate_fixed_offset_monotonicity,
    )
    rows=[]
    for gcm in ("AWI","BCC","CAMS"):
        for year in (2040,2050):
            for scenario in ("ssp245","ssp585"):
                for weight in (1,4):
                    for seed in (11,22,33):
                        for i,offset in enumerate(OFFSETS_K):
                            rows.append({
                                "gcm":gcm,"year":year,"scenario":scenario,
                                "model":"fno","historical_multiplier":weight,
                                "seed":seed,"offset_K":offset,
                                "TP_area":float(i),"FP_area":float(i),
                                "FN_area":float(10-i),"TN_area":float(100-i),
                                "recall":i/10,"fpr":i/100,
                            })
    assert validate_fixed_offset_monotonicity(rows)
    rows[3]["TN_area"] += 0.2
    with pytest.raises(ValueError,match="denominator conservation"):
        validate_fixed_offset_monotonicity(rows)

@pytest.mark.parametrize("mutation",["duplicate_seed","wrong_verified_flag","remove_identity"])
def test_fixed_grid_rejects_tampered_84row_identity_attestation(tmp_path,mutation):
    audit,dirs=build_synthetic_fixture(tmp_path)
    attestation=tmp_path/"verified84.json"
    verify_84(audit,dirs,attestation)
    report=json.loads(attestation.read_text())
    if mutation=="duplicate_seed":
        report["rows"][1]=report["rows"][0].copy()
    elif mutation=="wrong_verified_flag":
        report["rows"][0]["zero_offset_source_verified"]=False
    else:
        report["rows"][0].pop("seed")
    attestation.write_text(json.dumps(report))
    output=tmp_path/"grid"
    with pytest.raises(ValueError,match="84-row source identity attestation"):
        sweep(audit,dirs,output,verified_report=attestation)
    assert not output.exists()
