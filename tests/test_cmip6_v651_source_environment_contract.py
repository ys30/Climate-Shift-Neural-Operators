"""CI reproducibility controls: explicit original source/artifact boundaries."""
from pathlib import Path
def test_real_source_hash_guards_are_present():
    a=Path("scripts/create_cmip6_v650_archive_staging.py").read_text()
    assert 'original_v613_primary_checkpoint_sha256_matches_original_train_manifest' in a
    assert 'original/v613' not in a or 'v613-primary-checkpoints' in a
    assert 'full_original_climate_temperature_arrays_NOT_included' in a
def test_no_permanent_deposit_or_fair_FPR_match_claim():
    p=Path("docs/E1_V651_DATA_CODE_AVAILABILITY_AND_SUBMISSION_GATE_2026-12-10.md").read_text()
    for x in ("NOT a permanent release or DOI","FPR-ceiling","HOLD","CI runner","full"):
        assert x.lower() in p.lower()
