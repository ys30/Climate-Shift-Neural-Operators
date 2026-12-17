import json
from pathlib import Path
import pytest
from scripts.audit_cmip6_v669_release_inventory import audit
P=Path("data/metadata/v669_release_input_inventory_ANALYSIS_ONLY_NOT_APPROVED.json")
def test_actual_release_inventory_not_published():
 x=audit(P.read_bytes())
 assert x["release_authorized"] is False
 assert x["artifact_class_count"]==8
def test_cannot_invent_license_or_doi():
 d=json.loads(P.read_text());d["repository_license_spdx"]="MIT"
 with pytest.raises(ValueError):audit(json.dumps(d).encode())
 d=json.loads(P.read_text());d["release_gates"]["DOI"]="10.5281/zenodo.fake"
 with pytest.raises(ValueError):audit(json.dumps(d).encode())
