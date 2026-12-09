"""No-read guard for v6.29 prospective protocol freeze."""
import json
import pytest
from scripts.freeze_cmip6_v629_prospective_ssp_gate import build_gate

def test_gate_remains_blocked_and_source_free():
    d = build_gate()
    assert d["status"] == "BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE"
    assert d["source_inventory_candidates"] == 0
    assert d["future_ssp_temperature_arrays_read"] == 0
    assert d["future_skill_claimed"] is False
    assert d["independent_prospective_validation_established"] is False
    assert d["future_years"] == list(range(2060,2070))
    assert d["future_scenarios"] == ["ssp245","ssp585"]
    assert all(v == 0.0 for v in d["fno_offset_kelvin"].values())
    assert d["retraining_allowed"] is False

def test_nonempty_candidate_cannot_automatically_open_future_targets(tmp_path):
    inv = tmp_path / "inventory.json"
    inv.write_text(json.dumps({"schema":"v601_NEW_UNEXAMINED_GCM_AND_FUTURE_WINDOW_CANDIDATE_INVENTORY",
                                "candidate_datasets":[{"GCM":"unverified"}]}))
    with pytest.raises(ValueError, match="independent human provenance audit"):
        build_gate(inventory_path=inv)

def test_invalid_inventory_rejected(tmp_path):
    inv = tmp_path / "inventory.json"
    inv.write_text('{"schema":"incorrect","candidate_datasets":[]}')
    with pytest.raises(ValueError,match="schema"):
        build_gate(inventory_path=inv)
