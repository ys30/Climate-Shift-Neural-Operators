"""Primary 1970s figure input must be original archived source only."""
import pytest
from scripts.plot_cmip6_v659_original_1970s_primary_figure import checked_data

def test_invalid_original_source_rejected():
    with pytest.raises((ValueError,KeyError,TypeError)):
        checked_data(b"{}")
    with pytest.raises(Exception):
        checked_data(b"invalid")
