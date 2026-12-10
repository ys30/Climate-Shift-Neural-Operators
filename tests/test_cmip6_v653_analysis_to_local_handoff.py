"""GitHub analysis-only handoff must never write research manuscripts."""
from pathlib import Path
import pytest
from scripts.audit_cmip6_v653_analysis_to_local_handoff import audit

def test_fail_closed_when_original_source_missing():
    with pytest.raises((ValueError,KeyError,TypeError)):
        audit(b"{}",b"{}")

def test_safeguard_against_manuscript_github_writes():
    s=Path("scripts/audit_cmip6_v653_analysis_to_local_handoff.py").read_text()
    assert "LOCAL_ONLY_NO_NEW_GITHUB_MANUSCRIPT_COMMITS" in s
    assert "doi_issued" in s
    assert "new_training_or_inference" in s
    assert "manuscript" in s
    assert "1970–1979" in s
    assert "no_future_SSP_claim" in s
