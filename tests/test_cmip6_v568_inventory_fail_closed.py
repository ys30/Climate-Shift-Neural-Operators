"""Fail-closed v5.68 archive inventory tests; synthetic sources only."""
import json
from pathlib import Path
import numpy as np
from scripts.inventory_cmip6_v568_original_sources import inspect_npz, file_sha256, EXPECTED

def test_original_source_inventory_is_pinned():
    assert set(EXPECTED) == {"AWI", "BCC", "CAMS"}
    assert len({v[1] for v in EXPECTED.values()}) == 3

def test_npz_structure_detects_valid_and_empty(tmp_path):
    good = tmp_path / "original.npz"
    np.savez_compressed(good, tas=np.ones((91, 2, 3)), p95=np.ones((12, 2, 3)))
    arr = inspect_npz(good)
    assert [a["key"] for a in arr] == ["tas", "p95"]
    assert all("error" not in a for a in arr)
    assert len(file_sha256(good)) == 64
    empty = tmp_path / "empty.npz"
    np.savez_compressed(empty)
    assert inspect_npz(empty)[0]["error"] == "empty_npz_archive"

def test_npz_corrupt_fails_closed(tmp_path):
    bad = tmp_path / "broken.npz"
    bad.write_bytes(b"not an NPZ file")
    result = inspect_npz(bad)
    assert result[0]["error"] == "unreadable_npz_archive"

def test_object_pickle_disallowed(tmp_path):
    bad = tmp_path / "object.npz"
    np.savez_compressed(bad, unexpected=np.array([{"unsafe": True}], dtype=object))
    result = inspect_npz(bad)
    assert any("error" in row for row in result)

def test_source_inventory_has_no_calibration_success_flag():
    # These are semantic guarantees, not evidence of a successful real-run audit.
    import inspect
    import scripts.inventory_cmip6_v568_original_sources as module
    source=inspect.getsource(module.main)
    assert '"future_native_daily_arrays_verified": False' in source
    assert '"disjoint_historical_calibration_verified": False' in source
    assert '"calibration_experiment_executed": False' in source
    assert '"source_data_semantically_verified": False' in source

def test_original_native_unicode_calendar_arrays_are_safe(tmp_path):
    # Real BCC/CAMS cohorts intentionally archive native-calendar dates as
    # Unicode; object or pickle arrays remain prohibited.
    path=tmp_path / "historical_dates.npz"
    np.savez_compressed(
        path,
        source_native_time=np.array(["2005-06-01","2005-06-02"],dtype="U24"),
        target_native_time=np.array(["2005-06-02","2005-06-03"],dtype="U24"),
        latitude=np.array([30.0,40.0]),
        train_mask=np.array([True,False]),
    )
    rows=inspect_npz(path)
    assert all("error" not in x for x in rows)
    assert {x["key"] for x in rows}=={
        "source_native_time","target_native_time","latitude","train_mask"}

