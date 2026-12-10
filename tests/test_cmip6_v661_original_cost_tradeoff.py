"""No fabricated utility labels for source-only v6.61 decision-loss audit."""
import pytest
from scripts.audit_cmip6_v661_original_cost_tradeoff import audit
def test_fails_closed_for_missing_original():
    with pytest.raises((ValueError,KeyError,TypeError)):audit(b"{}")
def test_fails_closed_for_unverified_counts():
    with pytest.raises((ValueError,KeyError,TypeError)):audit(b'{"status":"wrong","original_per_GCM_counts":[]}')
