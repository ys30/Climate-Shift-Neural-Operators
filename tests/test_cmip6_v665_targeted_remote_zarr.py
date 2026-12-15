"""Synthetic fail-closed selection/verification; no new data needed for tests."""
import pytest
from scripts.audit_cmip6_v665_targeted_remote_zarr import choose,audit
def test_reject_no_original():
    with pytest.raises(ValueError):choose({})
def test_reject_nonhistorical_candidate():
    rows=[{"url":"https://storage.googleapis.com/cmip6/CMIP6/CMIP/ssP/ssp585/tas/0.0.0",
           "finding":"INCONCLUSIVE_NETWORK"}]*3
    x={"status":"V664_BOUNDED_REMOTE_HISTORICAL_ZARR_CHUNK_SHA_SPOT_CHECK",
       "checked_candidates":4,"match_count":1,"mismatch_count":0,
       "inconclusive_count":3,"rows":[{"finding":"MATCH", "url":"https://storage.googleapis.com/cmip6/CMIP6/CMIP/historical/tas/1.0.0"},*rows]}
    with pytest.raises(ValueError):choose(x)
