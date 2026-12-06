"""v5.87 offline AWI forecast origin/target alignment safeguards."""
import numpy as np
import pytest
from scripts.audit_cmip6_v582_independent_historical_daily_windows import native_days
from scripts.run_cmip6_v587_awi_real_historical_frozen_fno_lead5 import summer_targets


def test_awi_true_five_day_origin_and_target_are_exactly_separated():
    dates = native_days(1960, 1969, "proleptic_gregorian")
    # One time-varying scalar over native 26x27 grid proves no teacher-forcing
    source = np.broadcast_to(
        np.arange(len(dates), dtype=np.float32)[:, None, None],
        (len(dates), 26, 27),
    )
    x, y, months = summer_targets(dates, source, 1960, 1969)
    assert x.shape == y.shape == (10, 87, 26, 27)
    assert months.shape == (10, 87)
    assert np.array_equal(months[0], [6]*25+[7]*31+[8]*31)
    assert np.array_equal(y-x, np.full_like(x, 5))
    for year in range(1960, 1970):
        i = year-1960
        assert x[i, 0, 0, 0] == np.flatnonzero(dates == f"{year}-06-01")[0]
        assert y[i, -1, 0, 0] == np.flatnonzero(dates == f"{year}-08-31")[0]


def test_awi_real_forecast_rejects_missing_contiguous_summer_day():
    dates = native_days(1960, 1969, "proleptic_gregorian")
    source = np.full((len(dates), 26, 27), 285, dtype=np.float32)
    where = np.flatnonzero(dates == "1963-07-15")[0]
    dates = np.delete(dates, where)
    source = np.delete(source, where, axis=0)
    with pytest.raises(ValueError, match="92 consecutive"):
        summer_targets(dates, source, 1960, 1969)
