import json
from pathlib import Path
import numpy as np
import pytest
from scripts.audit_cmip6_v582_independent_historical_daily_windows import (
    native_days,verify,MEMBERS
)

def create_npz(path,gcm,dates,shape=(2,3)):
    n=len(dates)
    np.savez_compressed(path,native_dates=dates,daily_TAS_K=np.full((n,*shape),282.,dtype=np.float32),
                        latitude_degrees=np.array([30.,35.]),
                        longitude_east_degrees=np.array([245.,246.,247.]),
                        source_id=np.array(gcm))

@pytest.mark.parametrize("gcm,calendar",[
    ("AWI","proleptic_gregorian"),("BCC","noleap"),("CAMS","gregorian")])
def test_distinct_contiguous_historical_native_windows(tmp_path,gcm,calendar):
    fit=tmp_path/"fit.npz";val=tmp_path/"val.npz"
    create_npz(fit,gcm,native_days(1960,1969,calendar))
    create_npz(val,gcm,native_days(1970,1979,calendar))
    metadata={"GCM":gcm,"experiment":"historical","native_calendar":calendar,
              "source_member_id":MEMBERS[gcm],"grid_label":"gn",
              "source_catalog_sha256":"a"*64,
              "source_store":"gs://some-bucket/CMIP6/historical/r1i1p1f1/gn/day/tas/",
              "source_store_contains_only_historical_TAS":True}
    m=tmp_path/"source.json";m.write_text(json.dumps(metadata))
    out=tmp_path/"audit.json"
    d=verify(gcm,fit,val,m,out)
    assert d["correction_parameters_fit"] is False
    assert d["chronological_forward_transfer_claimed"] is False
    assert d["source_files"][0]["daily_source_days"]==(3653 if gcm in ("AWI","CAMS") else 3650)
    assert d["source_files"][1]["daily_source_days"]==(3652 if gcm in ("AWI","CAMS") else 3650)
    with pytest.raises(FileExistsError):
        verify(gcm,fit,val,m,out)

def test_missing_leap_day_or_duplicate_source_day_rejected(tmp_path):
    dates=native_days(1960,1969,"proleptic_gregorian")
    fit=tmp_path/"fit.npz";val=tmp_path/"val.npz"
    create_npz(fit,"AWI",dates[:-1])
    create_npz(val,"AWI",native_days(1970,1979,"proleptic_gregorian"))
    m=tmp_path/"source.json"
    m.write_text(json.dumps({
        "GCM":"AWI","experiment":"historical","native_calendar":"proleptic_gregorian",
        "source_member_id":"r1i1p1f1","grid_label":"gn","source_catalog_sha256":"b"*64,
        "source_store":"gs://bucket/historical/day/tas/",
        "source_store_contains_only_historical_TAS":True}))
    with pytest.raises(ValueError,match="missing"):
        verify("AWI",fit,val,m,tmp_path/"result.json")


@pytest.mark.parametrize("gcm,calendar", [
    ("AWI", "proleptic_gregorian"), ("BCC", "noleap"), ("CAMS", "gregorian")
])
def test_reject_equal_shape_but_shifted_native_longitudes(tmp_path, gcm, calendar):
    """A changed longitude grid cannot be hidden behind the same dimensions."""
    fit = tmp_path / "fit.npz"
    val = tmp_path / "val.npz"
    create_npz(fit, gcm, native_days(1960, 1969, calendar))
    create_npz(val, gcm, native_days(1970, 1979, calendar))
    with np.load(val, allow_pickle=False) as data:
        values = {key: data[key] for key in data.files}
    values["longitude_east_degrees"] = values["longitude_east_degrees"] + 0.5
    np.savez_compressed(val, **values)
    metadata = {
        "GCM": gcm, "experiment": "historical", "native_calendar": calendar,
        "source_member_id": MEMBERS[gcm], "grid_label": "gn",
        "source_catalog_sha256": "a" * 64,
        "source_store": "gs://cmip6/example/historical/r1i1p1f1/gn/day/tas/",
        "source_store_contains_only_historical_TAS": True,
    }
    m = tmp_path / "source.json"
    m.write_text(json.dumps(metadata))
    with pytest.raises(ValueError, match="exact coordinates"):
        verify(gcm, fit, val, m, tmp_path / "audit.json")


def test_reject_duplicate_native_longitude_coordinates(tmp_path):
    fit = tmp_path / "fit.npz"
    val = tmp_path / "val.npz"
    create_npz(fit, "AWI", native_days(1960, 1969, "proleptic_gregorian"))
    create_npz(val, "AWI", native_days(1970, 1979, "proleptic_gregorian"))
    with np.load(fit, allow_pickle=False) as data:
        values = {key: data[key] for key in data.files}
    values["longitude_east_degrees"] = np.array([245., 246., 246.])
    np.savez_compressed(fit, **values)
    metadata = {
        "GCM": "AWI", "experiment": "historical",
        "native_calendar": "proleptic_gregorian",
        "source_member_id": "r1i1p1f1", "grid_label": "gn",
        "source_catalog_sha256": "a" * 64,
        "source_store": "gs://cmip6/example/historical/r1i1p1f1/gn/day/tas/",
        "source_store_contains_only_historical_TAS": True,
    }
    m = tmp_path / "source.json"
    m.write_text(json.dumps(metadata))
    with pytest.raises(ValueError, match="Invalid geographic"):
        verify("AWI", fit, val, m, tmp_path / "audit.json")
