"""No invented deposit metadata and no publication before human approval."""
import json
from pathlib import Path
import pytest
from scripts.audit_cmip6_v652_deposit_readiness import audit_draft

DRAFT=Path("deposit/v652_zenodo_metadata_DRAFT_NOT_FOR_AUTOMATIC_PUBLICATION.json")
def test_default_draft_is_provably_blocked():
    d=audit_draft(json.loads(DRAFT.read_text()))
    assert d["DOI_issued"] is False
    assert d["safe_to_upload_or_publish"] is False
    assert d["unresolved_approval_count"]==7
def test_tampered_creator_or_license_does_not_pass():
    d=json.loads(DRAFT.read_text());d["creators"]=[{"name":"Invented Creator"}]
    with pytest.raises(ValueError):audit_draft(d)
    d=json.loads(DRAFT.read_text());d["license"]="CC-BY-4.0"
    with pytest.raises(ValueError):audit_draft(d)
    d=json.loads(DRAFT.read_text());d["doi"]="10.5281/zenodo.123"
    with pytest.raises(ValueError):audit_draft(d)
    d=json.loads(DRAFT.read_text());d["required_human_review"]["public_release_authorized"]=True
    with pytest.raises(ValueError):audit_draft(d)
def test_editorial_science_limits_retained():
    text=Path("docs/E1_V652_DEPOSIT_READINESS_REFERENCES_AND_REVIEWER_RESPONSE_2026-12-10.md").read_text()
    for word in ("NOT DONE","FPR-ceiling-constrained","1970–1979",
                 "1980–2004","5", "author-approved"):
        assert word.lower() in text.lower()
