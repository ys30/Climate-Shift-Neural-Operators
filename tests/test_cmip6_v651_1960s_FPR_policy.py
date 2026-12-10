"""Only source-exact original 1960s FPR ceiling; no post-hoc 1970s optimization."""
import pytest
from scripts.audit_cmip6_v651_1960s_FPR_policy import verify

def test_reject_unverified_calibration_source():
    with pytest.raises((ValueError, KeyError, TypeError)):
        verify(b"{}",b"{}")

def test_reject_invented_v625_selection():
    with pytest.raises((ValueError, KeyError, TypeError)):
        verify(b'{"status":"wrong"}',b'{"status":"v625_SOURCE_LOCKED_1960S_ONLY_FPR_BUDGET_FROZEN_OFFSET_SELECTION_NO_1970S"}')
