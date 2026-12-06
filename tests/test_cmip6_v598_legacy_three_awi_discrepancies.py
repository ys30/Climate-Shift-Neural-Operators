"""v5.98 old 84-row forensic cause must remain unresolved."""
import csv,json
import pytest
from scripts.audit_cmip6_v598_legacy_84row_three_awi_discrepancies import (
    EXPECTED_FAILURES,DELTA_FIELDS,run
)

def originals(tmp_path):
    base=tmp_path/"original";base.mkdir()
    rows=[]
    failed=EXPECTED_FAILURES
    for gcm in ("AWI","BCC","CAMS"):
        for i in range(28):
            year=2040 if i<14 else 2050
            case=("ssp245","ssp585")[((i//7)%2)]
            arm=i%7
            model="persistence" if arm==0 else "fno"
            weight=None if arm==0 else (1 if arm<=3 else 4)
            seed=None if arm==0 else (11,22,33)[(arm-1)%3]
            if gcm=="AWI" and year==2040 and case=="ssp245" and weight==4 and seed==11:
                is_bad=True
            elif gcm=="AWI" and year==2040 and case=="ssp585" and weight==1 and seed==33:
                is_bad=True
            elif gcm=="AWI" and year==2050 and case=="ssp245" and weight==1 and seed==33:
                is_bad=True
            else:is_bad=False
            delta=1. if is_bad else 0.
            rec={"gcm":gcm,"year":year,"scenario":case,"model":model,
                 "historical_multiplier":weight or "",
                 "seed":seed or "",
                 "archive_sha256":"a"*64,
                 "strict_original_gate_failed":str(is_bad)}
            rec.update({k:0. for k in DELTA_FIELDS})
            rec["delta_FP_area"]=-delta
            rec["delta_TN_area"]=delta
            rows.append(rec)
    path=base/"v568_full_84row_direct_vs_reconstructed_differences.csv"
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    (base/"v568_84row_source_mismatch_diagnostics.json").write_text(json.dumps({
        "status":"DIAGNOSTIC_ONLY_NOT_SOURCE_VERIFIED",
        "original_frozen_source_rows_examined":84,
        "strict_original_84row_gate_verified":False,
        "strict_failed_rows":3,
        "source_sha256_v565":"e"*64
    }))
    return base,path

def test_exact_three_original_awi_failures_never_become_source_pass(tmp_path):
    original,_=originals(tmp_path)
    report=run(original,tmp_path/"out")
    assert report["original_rows"]==84
    assert report["matched_rows"]==81
    assert report["failed_rows"]==3
    assert report["source_mismatch_resolved"] is False
    assert report["original_strict_source_gate_verified"] is False
    with pytest.raises(FileExistsError):
        run(original,tmp_path/"out")

def test_reject_more_discrepancies(tmp_path):
    original,path=originals(tmp_path)
    rows=list(csv.DictReader(path.open()))
    rows[29]["strict_original_gate_failed"]="True"
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    with pytest.raises(ValueError,match="3-row discrepancy"):
        run(original,tmp_path/"out")
