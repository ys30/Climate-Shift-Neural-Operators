"""No unverified source assertions in historical fingerprint audit."""
import pytest
from scripts.audit_cmip6_v663_original_zarr_chunk_fingerprints import audit

def test_empty_or_wrong_upstream_records_fail_closed():
    with pytest.raises((ValueError,KeyError,TypeError)):
        audit(b"{}",b"{}",b"{}",b"{}")
def test_reject_non_json_evidence():
    with pytest.raises(Exception):
        audit(b"not-json",b"{}",b"{}",b"{}")
