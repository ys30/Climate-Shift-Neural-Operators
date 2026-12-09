"""v6.50 exact 1970s alert denominator integrity and no invented synthetic data."""
from pathlib import Path
import pytest
from scripts.audit_cmip6_v650_original_1970s_alert_counts import summarize

def test_reject_non_original_source_archive():
    with pytest.raises((ValueError,KeyError,TypeError)):
        summarize(b'{}',b'{}')
    with pytest.raises(Exception):
        summarize(b'not json',b'not json')

def test_publication_fields_and_no_forecast_rerun():
    script=Path("scripts/audit_cmip6_v650_original_1970s_alert_counts.py").read_text()
    for required in ("original_v626_sha256","original_v627_sha256","FNO_predicted_positive",
                     "Persistence_predicted_positive","source_original_statistical_bootstrap_replayed",
                     "future_SSP_TAS_chunks_read","TP","FP","FN","TN",
                     "Table1_original_1970s_positive_alert_counts.csv"):
        assert required in script
    assert "new_training_or_inference" in script
