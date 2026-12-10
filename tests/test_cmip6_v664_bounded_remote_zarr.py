import pytest
from scripts.audit_cmip6_v664_bounded_remote_zarr import plan,audit
def test_reject_wrong_ledger():
    with pytest.raises(ValueError):plan({})
def test_reject_future_and_wrong_source():
    x={"status":"V663_SOURCE_BACKED_ZARR_CHUNK_FINGERPRINTS_NOT_ORIGINAL_NETCDF_VERSION","source_Historical_summer_year_count":110,"original_unique_compressed_chunks_count":67,"original_source_metadata":{"CESM2":{"metadata_url":"https://storage.googleapis.com/cmip6/CMIP6/CMIP/X/ssp585/r10i1p1f1/.zmetadata"}}}
    with pytest.raises(ValueError):plan(x)
