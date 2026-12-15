import json
from pathlib import Path
import pytest
from scripts.audit_cmip6_v667_esgf_version_errata_gate import audit
P=Path("data/metadata/v667_esgf_version_errata_TRIAGE_NOT_RESOLVED.json")
def test_real_manifest_preserves_publication_gates():
    d=audit(P.read_bytes())
    assert d["source_count"]==2
    assert d["exact_original_netCDF_ESGF_version_verified"] is False
    assert d["specific_source_errata_resolved"] is False
def test_no_fabricated_version_or_automatic_no_errata():
    d=json.loads(P.read_text())
    d["source_records"][0]["exact_original_netCDF_version"]="v20190101"
    with pytest.raises(ValueError):audit(json.dumps(d).encode())
    d=json.loads(P.read_text())
    d["source_records"][1]["errata_resolved_for_exact_source"]=True
    with pytest.raises(ValueError):audit(json.dumps(d).encode())
