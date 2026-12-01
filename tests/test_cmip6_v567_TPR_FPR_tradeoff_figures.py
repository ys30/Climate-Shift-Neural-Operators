"""v5.67 original frozen GCM-level TPR/FPR figures retain real FP+TN denominator."""
from copy import deepcopy
import csv,json
import pytest
from scripts.audit_cmip6_v565_three_gcm_weighted_event_day_confusion import build
from tests.test_cmip6_v565_weighted_event_day_confusion import fixture
from scripts.render_cmip6_v567_three_gcm_TPR_FPR_tradeoff import verified,render,STATUS

def source(tmp_path):
    d,m,g=fixture()
    return build(d,m,g,tmp_path/"source")

def test_only_three_original_models_and_12_repeated_cases(tmp_path):
    d=source(tmp_path)
    cases=verified(d)
    assert len(cases)==12
    assert {c["gcm"] for c in cases}=={"AWI","BCC","CAMS"}

def test_bad_source_denominator_or_duplicated_case_is_rejected(tmp_path):
    d=source(tmp_path)
    d["case_results"][0]["fno_1x_false_positive_rate"]+=.2
    # The delta-consistency gate is correctly evaluated before the FPR
    # denominator gate; retain both independent failure expectations.
    with pytest.raises(ValueError,match="signed operating-point delta changed"):
        verified(d)
    d=source(tmp_path/"denominator")
    row=d["case_results"][0]
    row["fno_1x_false_positive_rate"]+=.2
    row["fno_4x_minus_1x_false_positive_rate_pp"]=100*(
        row["fno_4x_false_positive_rate"]-row["fno_1x_false_positive_rate"])
    with pytest.raises(ValueError,match="FPR failed"):
        verified(d)
    d=source(tmp_path/"another")
    d["case_results"].append(deepcopy(d["case_results"][0]))
    with pytest.raises(ValueError,match="12"):verified(d)

def test_source_render_two_real_images_original_case_csv_and_inference_guard(tmp_path):
    pytest.importorskip("matplotlib")
    d=source(tmp_path)
    p=tmp_path/"figures"
    report=render(d,p)
    assert report["status"]==STATUS and report["independent_GCMs"]==3
    assert len(report["figures"])==2
    assert report["original_weighted_denominator_FPR_not_1_minus_Precision"]
    for filename in report["figures"]:
        assert (p/filename).stat().st_size>9000
    with (p/"v567_12_original_3day_TPR_FPR_operating_pairs.csv").open() as io:
        assert len(list(csv.DictReader(io)))==12
    with pytest.raises(FileExistsError):render(d,p)
