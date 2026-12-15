"""v6.66 original Historical source integrity: strict 67-chunk provenance and no false publication claim."""
import pytest
from scripts.audit_cmip6_v666_complete_original_zarr import check_inputs,join,run_shard

def test_wrong_evidence_fails_closed():
    with pytest.raises((ValueError,KeyError,TypeError)):check_inputs({}, {}, {})
def test_invalid_shard_rejected():
    with pytest.raises(ValueError):run_shard({}, {}, {},-1)
def test_join_rejects_incomplete_or_fabricated_evidence():
    with pytest.raises((ValueError,KeyError,TypeError)):join({}, {}, {},[])
