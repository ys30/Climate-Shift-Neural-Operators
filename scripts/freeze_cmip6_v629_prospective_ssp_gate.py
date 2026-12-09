"""v6.29 source-free prospective SSP protocol integrity gate.

Never opens any climate array. The inventory must remain empty until a separate,
independently documented, source-qualified authorization is reviewed.
"""
import argparse
import hashlib
import json
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
INVENTORY = REPO / "data/metadata/v601_new_SSP_untouched_source_candidates.json"
PROTOCOL = REPO / "docs/E1_V628_HISTORICAL_HOLDOUT_MANUSCRIPT_SYNTHESIS_AND_PRE_SSP_FREEZE_2026-12-08.md"
ALLOWED_GCMS = {
    "CESM2": {"member": "r10i1p1f1", "grid": "gn", "coarse_shape": [24, 36]},
    "CNRM-CM6-1": {"member": "r1i1p1f2", "grid": "gr", "coarse_shape": [16, 32]},
}
UNSEEN_YEARS = list(range(2060, 2070))
SSPS = ["ssp245", "ssp585"]
REQUIRED_METRICS = [
    "RMSE_K", "Recall", "Precision", "FPR", "CSI", "complete_true_event_run_miss_fraction"
]

def file_sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def build_gate(inventory_path=INVENTORY, protocol_path=PROTOCOL):
    inventory_path, protocol_path = Path(inventory_path), Path(protocol_path)
    source = json.loads(inventory_path.read_text(encoding="utf-8"))
    if source.get("schema") != "v601_NEW_UNEXAMINED_GCM_AND_FUTURE_WINDOW_CANDIDATE_INVENTORY":
        raise ValueError("Unexpected source inventory schema")
    candidates = source.get("candidate_datasets")
    if not isinstance(candidates, list):
        raise ValueError("candidate_datasets must be list")
    # This stage only verifies a closed gate. Nonempty candidates need independent
    # source/member/grid/access-history audit, never automatic approval.
    if candidates:
        raise ValueError("Nonempty source inventory requires independent human provenance audit; v629 cannot authorize SSP TAS reads")
    if not protocol_path.is_file():
        raise ValueError("Frozen design reference missing")
    return {
        "schema": "v629_PROSPECTIVE_SSP_NO_READ_FREEZE_GATE",
        "status": "BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE",
        "source_inventory_sha256": file_sha(inventory_path),
        "research_protocol_sha256": file_sha(protocol_path),
        "source_inventory_candidates": 0,
        "gcm_policy": ALLOWED_GCMS,
        "future_years": UNSEEN_YEARS,
        "future_scenarios": SSPS,
        "spatial_pooling": "original_native_8x8_nonoverlapping_mean_coarse_cells",
        "model_checkpoint": "v613_original_source_frozen_1980_2004_fixed_2_epoch_FNO",
        "P95": "1980_2004_Historical_train_only_monthly_coarse_cell_strict_above",
        "hot_run": "at_least_3_consecutive_days_within_same_5_day_recursive_launch",
        "forecast_launches_per_JJA_year": 87,
        "lead_days": [1, 2, 3, 4, 5],
        "fno_offset_kelvin": {"CESM2": 0.0, "CNRM-CM6-1": 0.0},
        "offset_source": "v625_frozen_1960s_only_Persistence_FPR_budget",
        "baseline": "same_origin_same_input_same_lead_Persistence",
        "primary_contrast": "within_GCM_SSP_FNO_minus_Persistence_Recall_vs_Historical",
        "reported_metrics": REQUIRED_METRICS,
        "uncertainty_unit": "calendar_year_paired_within_GCM_and_SSP",
        "historical_comparator": "v626_original_1970s_internal_assessment_not_blind",
        "retraining_allowed": False,
        "future_label_threshold_selection_allowed": False,
        "future_ssp_temperature_arrays_read": 0,
        "future_skill_claimed": False,
        "independent_prospective_validation_established": False,
        "required_next_gate": "separate_reviewed_source_member_calendar_grid_access_history_and_checkpoint_compatibility",
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    gate = build_gate()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(gate, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(gate["status"])
    print("No SSP temperature read, no model inference, no prospective skill claim")

if __name__ == "__main__":
    main()
