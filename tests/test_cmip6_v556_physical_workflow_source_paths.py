"""E1 v5.54-56 GitHub Actions original-source artifact filename regressions.

These checks catch accidental replacement of the input original-matching
filename with the NEW physical-output basename. Never relax source checks.
"""
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def test_bcc_original_matching_archive_matches_source_artifact_basename():
    workflow=(ROOT/".github/workflows/e1-cmip6-v554-bcc-physical-splits.yml").read_text()
    assert "run-id: 46179190363" in workflow
    assert "name: e1-v547-BCC-original-frozen-episode-matching-robustness" in workflow
    assert "--original-v547 reference/matching-v547/e1_cmip6_v547_BCC_matching_robustness.json" in workflow
    assert "--output outputs/e1_cmip6_v554_BCC_physical_splits.json" in workflow
    assert "--original-v547 reference/matching-v547/e1_cmip6_v554_BCC_physical_splits.json" not in workflow

def test_cams_original_matching_archive_matches_strict_reproducible_source():
    workflow=(ROOT/".github/workflows/e1-cmip6-v555-cams-physical-splits.yml").read_text()
    assert "run-id: 46208969647" in workflow
    assert "name: e1-v548-CAMS-frozen-matching-robustness" in workflow
    assert "--original-v548 reference/matching-v548/e1_cmip6_v548_CAMS_matching_robustness.json" in workflow
    assert "--output outputs/e1_cmip6_v555_CAMS_physical_splits.json" in workflow
    assert "--original-v548 reference/matching-v548/e1_cmip6_v555_CAMS_physical_splits.json" not in workflow

def test_three_GCM_v556_accepts_only_corrected_successful_input_runs():
    workflow=(ROOT/".github/workflows/e1-cmip6-v556-physical-gaps.yml").read_text()
    source=(ROOT/"scripts/audit_cmip6_v556_three_gcm_physical_gaps.py").read_text()
    assert "run-id: 46220082678" in workflow
    assert "run-id: 46230631995" in workflow
    assert "github.event.workflow_run.id == 46230631995" in workflow
    assert "46220082678" in source and "46230631995" in source
    for old in ("46218392164","46218439462","46220085529"):
        assert ("run-id: "+old) not in workflow
    assert "--bcc input/bcc/e1_cmip6_v554_BCC_physical_splits.json" in workflow
    assert "--cams input/cams/e1_cmip6_v555_CAMS_physical_splits.json" in workflow
