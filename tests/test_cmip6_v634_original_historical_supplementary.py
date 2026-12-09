"""v6.34 synthetic source-fixture tests for publication table generation."""
import csv
import copy
from pathlib import Path
import pytest
from scripts.prepare_cmip6_v634_original_historical_supplementary import prepare,write_tables
import importlib.util

spec=importlib.util.spec_from_file_location('v633_fixture',Path(__file__).with_name('test_cmip6_v633_original_v626_v627_archive_replay.py'))
module=importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
fixture=module.fixture

def test_exact_original_source_derived_supplementary_table(tmp_path):
    a,b=fixture(reps=1000)
    report,rows=prepare(a,b,reps=1000)
    assert len(rows)==6
    assert {r["metric"] for r in rows}=={"Recall","Precision","False-positive rate"}
    assert all(r["years_FNO_lower"]==10 for r in rows if r["metric"]=="Recall")
    manifest=write_tables(report,rows,tmp_path/"out")
    assert manifest["GCM_year_rows"]==20
    assert manifest["new_SSP_generalization_established"] is False
    with (tmp_path/"out"/"S2_1970s_Historical_each_year_original_confusion.csv").open() as f:
        assert len(list(csv.DictReader(f)))==20
    text=(tmp_path/"out"/"SUPPLEMENTARY_RESULTS_HISTORICAL_1970S.md").read_text()
    assert "not* a blind or prospective" in text
    with pytest.raises(FileExistsError): write_tables(report,rows,tmp_path/"out")

def test_reject_source_byte_mismatch():
    a,b=fixture(reps=1000)
    with pytest.raises(ValueError,match="source SHA mismatch"):
        prepare(a+b" ",b,reps=1000)
