"""v6.11 full 35-year Historical JJA source QA: locked 25/10 year split."""
import pytest
from scripts.audit_cmip6_v611_all_historical_jja_1980_2014_qc import (
    YEARS, TRAIN, VALID, MAX_SOURCE_CHUNKS, audit, assert_original_v610_cohort_replay
)

def test_all_Historical_years_training_and_validation_disjoint():
    assert YEARS == tuple(range(1980,2015))
    assert TRAIN == tuple(range(1980,2005))
    assert VALID == tuple(range(2005,2015))
    assert len(TRAIN)==25 and len(VALID)==10
    assert set(TRAIN).isdisjoint(VALID)
    assert set(TRAIN)|set(VALID)==set(YEARS)
    assert MAX_SOURCE_CHUNKS==96

def test_original_v610_source_required():
    with pytest.raises(ValueError,match="source evidence"):
        audit({},{},{},{},{},{},{},{})

def test_previous_SSP_target_access_always_blocks():
    original={"status":"v610_TWO_GCM_STRATIFIED_12_HISTORICAL_JJA_COHORTS_NO_TRAIN",
              "original_full_Historical_JJA_cohorts":12,
              "SSP_future_TAS_chunks_read":1,
              "original_v609_four_summers_exactly_source_replayed":True}
    with pytest.raises(ValueError,match="source evidence"):
        audit({},{},{},{},{},{},{},original)

def test_v610_original_chunk_schema_and_exact_replay_regression():
    metrics={"JJA_Persistence_RMSE_K":2.25,"JJA_Persistence_MAE_K":1.25}
    manifest=[{"chunk_index":2,"original_SHA256":"a"*64}]
    old={**metrics,"original_Historical_tas_source_chunks":manifest}
    assert_original_v610_cohort_replay(metrics,manifest,old)
    with pytest.raises(ValueError,match="chunk manifest"):
        assert_original_v610_cohort_replay(metrics,manifest,{
            **metrics,"original_source_Historical_chunks":manifest
        })
    with pytest.raises(ValueError,match="source chunks changed"):
        assert_original_v610_cohort_replay(metrics,[
            {"chunk_index":2,"original_SHA256":"b"*64}],old)
    with pytest.raises(ValueError,match="metric did not"):
        assert_original_v610_cohort_replay({**metrics,"JJA_Persistence_RMSE_K":2.26},
                                           manifest,old)
