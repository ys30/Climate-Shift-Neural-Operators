"""Offline contracts for v5.86 source export; no claim of real source success."""
import numpy as np
import pytest
from scripts.export_cmip6_v586_awi_cams_pre1980_contiguous_historical import (
    source_identity, select_native_window, decode_native_dates,
)
from scripts.audit_cmip6_v582_independent_historical_daily_windows import native_days


def fixture(gcm):
    model = {"AWI": "AWI-CM-1-1-MR", "CAMS": "CAMS-CSM1-0"}[gcm]
    url = f"gs://cmip6/CMIP6/Fake/{model}/historical/r1i1p1f1/gn/day/tas/zarr"
    manifest = {
        "catalog_sha256": "a" * 64,
        "selected_candidates": [{
            "source_id": model, "member_id": "r1i1p1f1", "grid_label": "gn",
            "historical": {"store": url},
        }]
    }
    previous = {
        "train_years": [1980, 2004], "validation_years": [2005, 2014],
    }
    if gcm == "AWI":
        previous.update({
            "status": "v45_historical_dense_sparsely_sampled_training_ready_no_model_training",
            "source": url, "source_catalog_sha256": "a" * 64,
            "model": model, "member": "r1i1p1f1", "grid": "gn",
            "region_grid_shape": [26, 27], "ssp_test_data_read": False,
        })
    else:
        previous.update({
            "status": "v516_CAMS_native_historical_only_1140_pairs_training_ready",
            "source_store": url, "catalog_sha256": "a" * 64,
            "source_id": model, "member_id": "r1i1p1f1", "grid_label": "gn",
            "ssp_data_opened": False,
        })
    return manifest, previous, url


@pytest.mark.parametrize("gcm", ["AWI", "CAMS"])
def test_exact_original_historical_source_identity(gcm):
    catalog, old, url = fixture(gcm)
    assert source_identity(gcm, catalog, old) == (url, "a" * 64)
    old["validation_years"] = [2006, 2014]
    with pytest.raises(ValueError, match="provenance mismatch"):
        source_identity(gcm, catalog, old)


@pytest.mark.parametrize("gcm,calendar", [
    ("AWI", "proleptic_gregorian"), ("CAMS", "noleap")
])
def test_frozen_native_full_daily_windows(gcm, calendar):
    all_dates = native_days(1959, 1981, calendar)
    fit = select_native_window(all_dates, 1960, 1969, calendar)
    hold = select_native_window(all_dates, 1970, 1979, calendar)
    assert len(fit) == (3653 if gcm == "AWI" else 3650)
    assert len(hold) == (3652 if gcm == "AWI" else 3650)
    assert fit[-1] < hold[0]
    assert all_dates[fit[0]] == "1960-01-01"
    assert all_dates[hold[-1]] == "1979-12-31"
    broken = np.delete(all_dates, fit[300])
    with pytest.raises(ValueError, match="Missing/duplicate"):
        select_native_window(broken, 1960, 1969, calendar)


def test_native_noon_cftime_coordinates_decode_to_original_dates():
    import cftime
    cal = "noleap"
    units = "days since 1850-01-01"
    values = cftime.date2num(
        [cftime.DatetimeNoLeap(1960, 1, 1, 12),
         cftime.DatetimeNoLeap(1960, 1, 2, 12)], units, calendar=cal
    )
    assert decode_native_dates(values, units, cal).tolist() == [
        "1960-01-01", "1960-01-02"
    ]
