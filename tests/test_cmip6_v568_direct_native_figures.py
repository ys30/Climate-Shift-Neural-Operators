"""Source-locked regression checks on actual completed CI inputs, not fake model skill."""
import csv
import os
from pathlib import Path
import pytest

# Matplotlib belongs to the optional figure workflow, not the core/test extra.
# In the dedicated figure workflow it is installed and these tests run in full;
# in ordinary unit CI avoid failing collection on an optional dependency.
pytest.importorskip("matplotlib")
from scripts.render_cmip6_v568_direct_native_figures import render

@pytest.fixture
def archived_ci_source():
    root=os.environ.get("V568_CI_SOURCE_DIR")
    if not root:
        pytest.skip("CI source artifact not mounted; separate plot workflow tests it")
    root=Path(root)
    raw=root/"v568_372_direct_native_exploratory_NOT_84ROW_EQUIVALENT.csv"
    means=root/"v568_three_GCM_direct_native_descriptive_means.csv"
    assert raw.is_file() and means.is_file()
    return raw,means

def mutate(raw,destination,field,value):
    with raw.open(newline="") as f:
        data=list(csv.DictReader(f))
    data[0][field]=value
    with destination.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)

def test_archived_ci_figures_reproduce_four_images(archived_ci_source,tmp_path):
    raw,means=archived_ci_source
    out=tmp_path/"figures"
    info=render(raw,means,out)
    assert info["raw_rows"]==372 and info["mean_rows"]==30
    assert info["strict_original_equivalence_pass"] is False
    for name in (
        "fig_v568_direct_native_Recall_FPR_fixed_offsets",
        "fig_v568_direct_native_4x_minus_1x_Recall_FPR_cost",
    ):
        assert (out/(name+".png")).stat().st_size>10000
        assert (out/(name+".svg")).stat().st_size>10000
    with pytest.raises(FileExistsError):
        render(raw,means,out)

@pytest.mark.parametrize("field,replacement,expected_error",[
    ("source_run_id","1","Source exporter run provenance"),
    ("year","2039","Unexpected native GCM"),
    ("scenario","ssp370","Unexpected native GCM"),
    ("seed","99","Invalid frozen FNO"),
    ("recall","1.4","Invalid event-day detection rate"),
])
def test_archived_ci_figures_fail_closed_on_tampering(
    archived_ci_source,tmp_path,field,replacement,expected_error
):
    raw,means=archived_ci_source
    changed=tmp_path/"modified.csv"
    # The first archived row is Persistence; seed check must hit a FNO row.
    if field=="seed":
        with raw.open(newline="") as f:
            data=list(csv.DictReader(f))
        index=next(i for i,row in enumerate(data) if row["model"]=="fno")
        data[index][field]=replacement
        with changed.open("w",newline="") as f:
            writer=csv.DictWriter(f,fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    else:
        mutate(raw,changed,field,replacement)
    with pytest.raises(ValueError,match=expected_error):
        render(changed,means,tmp_path/"not_created")
    assert not (tmp_path/"not_created").exists()
