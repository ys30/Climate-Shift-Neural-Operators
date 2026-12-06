"""v6.00 immutable source-provenance gates and no counterfeit 84/84."""
import pytest
from scripts.synthesize_cmip6_v600_locked_manuscript_evidence import verify

def test_real_historical_manifest_gates_are_fail_closed():
    manifests={
        "v592":{"status":"v592_PAIRED_YEAR_BOOTSTRAP_REAL_HISTORICAL_1970S_EXPLORATORY_ONLY","GCM_count":3,"bootstrap_iterations":2000,"original_archived_aggregate_replayed_for_all_three_GCMs":True,"future_SSP_targets_read":False},
        "v594":{"status":"v594_FROZEN_ORIGINAL_FNO_VS_FIT_ONLY_SCALAR_BIAS_1970S_PAIRED_EXPLORATORY","GCM_count":3,"contrast_count":12,"new_model_or_bias_fitted":False,"future_SSP_targets_opened":False},
        "v596":{"status":"v596_REAL_HISTORICAL_HOT_RUN_FAILURE_TAXONOMY_ORIGINAL_FROZEN","source_actual_GCM_count":3,"original_7record_missed_and_retained_run_rates_replayed":True,"classification_exclusive":True,"future_SSP_data_opened":False},
        "v599":{"status":"v599_AWI_ORIGINAL_3_ROW_P95_FLOAT32_TIE_SENSITIVITY_NOT_STRICT_REPLAY_PASS","original_84row_STRICT_source_replay_verified":False,"strict_AWI_original_replay_matched":25,"strict_AWI_original_replay_failed":3,"underlying_actual_cause_proven":False}
    }
    sizes={"v592":24,"v594":12,"v596":84,"v599":28}
    for phase,manifest in manifests.items():
        records=[{} for _ in range(sizes[phase])]
        verify(manifest,records,phase)
        with pytest.raises(ValueError):
            verify(manifest,records[:-1],phase)

def test_old_strict_source_claim_cannot_be_switched_to_pass():
    manifest={"status":"v599_AWI_ORIGINAL_3_ROW_P95_FLOAT32_TIE_SENSITIVITY_NOT_STRICT_REPLAY_PASS","original_84row_STRICT_source_replay_verified":True,"strict_AWI_original_replay_matched":25,"strict_AWI_original_replay_failed":3,"underlying_actual_cause_proven":False}
    with pytest.raises(ValueError,match="strict"):
        verify(manifest,[{}]*28,"v599")

def test_future_scenario_target_must_remain_unopened_by_historical_analysis():
    manifest={"status":"v592_PAIRED_YEAR_BOOTSTRAP_REAL_HISTORICAL_1970S_EXPLORATORY_ONLY","GCM_count":3,"bootstrap_iterations":2000,"original_archived_aggregate_replayed_for_all_three_GCMs":True,"future_SSP_targets_read":True}
    with pytest.raises(ValueError,match="v592"):
        verify(manifest,[{}]*24,"v592")
