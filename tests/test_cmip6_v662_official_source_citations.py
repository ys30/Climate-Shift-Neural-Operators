import json
from pathlib import Path
from tempfile import TemporaryDirectory
import pytest
from scripts.audit_cmip6_v662_official_source_citations import audit

P=Path("data/metadata/v662_official_cmip6_upstream_citations_PROVENANCE_NOT_FILE_VERSION.json")
def test_official_source_scope_and_no_fictional_original_version():
    x=audit(P)
    assert x["source_count"]==2
    assert x["own_research_DOI_issued"] is False
    assert x["original_file_versions_verified"] is False
def test_cannot_claim_independent_original_file_or_archival_DOI():
    x=json.loads(P.read_text())
    with TemporaryDirectory() as d:
        p=Path(d)/"altered.json"
        for k in ("exact_original_file_versions_verified","own_software_or_data_DOI_issued"):
            bad=dict(x);bad[k]=True;p.write_text(json.dumps(bad))
            with pytest.raises(ValueError):audit(p)
