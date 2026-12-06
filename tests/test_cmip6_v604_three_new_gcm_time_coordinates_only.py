"""v6.04: never read tas chunk; verify real native time coordinate calendar semantics."""
import json
import numpy as np
import pytest
from scripts.audit_cmip6_v604_three_new_gcm_time_coordinates_only import (
    only_allowed_original_time_url,decode_time
)

def metadata(n=3650,calendar="noleap",units="days since 2055-01-01"):
    return {
      "time/.zarray":{"shape":[n],"chunks":[n],"dtype":"<i8",
                      "compressor":None,"filters":None,"order":"C"},
      "time/.zattrs":{"units":units,"calendar":calendar}
    }

def zstore():
    return "gs://cmip6/CMIP6/ScenarioMIP/TEST/CESM2/ssp585/r1i1p1f1/day/tas/gn/v2021"

def test_whitelisted_url_refuses_future_temperature_chunks():
    url="https://storage.googleapis.com/cmip6/a/b/time/0"
    assert only_allowed_original_time_url(url)==url
    for bad in ("https://storage.googleapis.com/cmip6/a/b/tas/0.0.0",
                "https://storage.googleapis.com/cmip6/a/b/time/.zarray",
                "https://elsewhere.net/time/0"):
        with pytest.raises(ValueError):
            only_allowed_original_time_url(bad)

def test_full_noleap_years_and_dates_without_tas_reads():
    # Ten complete 365-day calendar years starting 2060 with 5-year origin.
    vals=np.arange(1825,1825+3650,dtype="<i8")
    result=decode_time(metadata(3650),zstore(),
                       loader=lambda url:vals.tobytes())
    assert result["first_date"]=="2060-01-01"
    assert result["last_date"]=="2069-12-31"
    assert result["all_2060s_calendar_years_full"] is True
    assert result["future_tas_temperatures_opened"] is False

def test_missing_future_year_is_blocked_not_inferred_from_shape():
    vals=np.arange(3650,dtype="<i8")
    result=decode_time(metadata(3650,units="days since 2015-01-01"),
                       zstore(),loader=lambda url:vals.tobytes())
    assert result["all_2060s_calendar_years_full"] is False

def test_duplicate_time_value_fails_closed():
    vals=np.arange(3650,dtype="<i8")
    vals[500]=vals[499]
    with pytest.raises(ValueError,match="gaps or duplicates"):
        decode_time(metadata(3650),zstore(),loader=lambda url:vals.tobytes())

def test_wrong_coord_unit_rejected():
    vals=np.arange(3650,dtype="<i8")
    with pytest.raises(ValueError,match="one native day"):
        decode_time(metadata(3650,units="hours since 2055-01-01"),zstore(),
                    loader=lambda url:vals.tobytes())
