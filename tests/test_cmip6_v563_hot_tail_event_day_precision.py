"""E1 v5.63 verify original FNO4x-vs-1x event-day precision alongside physical metrics."""
import csv
import pytest
from scripts.audit_cmip6_v556_three_gcm_physical_gaps import audit
from tests.test_cmip6_v556_three_gcm_physical_gaps import samples
from scripts.audit_cmip6_v563_hot_tail_event_day_precision import check,build,STATUS,GCMS

def fixture():
    physical=audit(samples())
    archives={}
    for g,(model,status,run) in GCMS.items():
        rows=[]
        for r in physical["original_source_rows"]:
            if r["gcm"]!=g:continue
            rows.append({"year":r["year"],"scenario":r["scenario"],
                "model":r["model"],"historical_multiplier":r["historical_multiplier"],
                "seed":r["seed"],"three_day_event_day_recall":.70,
                "three_day_event_day_precision":.83,
                "policies":{"greedy_0":{"fragmentation_rate":r["physical_strict_split_fraction"]},
                            "optimal_shift1":{"fragmentation_rate":r["relaxed_candidate_multi_link_fraction"]}}})
        archives[g]={"status":status,"source_model":model,
            "original_frozen_checkpoint_count":18,
            "original_frozen_checkpoint_sha":{str(i):"a"*64 for i in range(18)},
            "original_three_day_event_day_metrics_reproduced":True,
            "ssp_fitted":False,"independent_GCM_count":1,
            "years":[2040,2050],"scenarios":["ssp245","ssp585"],
            "records":rows}
    return archives,physical

def test_source_84_rows_and_exact_three_GCM_event_day_precision():
    a,p=fixture()
    source,cases=check(a,p)
    assert len(source)==84 and len(cases)==12
    assert {r["gcm"] for r in cases}=={"AWI","BCC","CAMS"}

def test_reject_wrong_original_archive():
    a,p=fixture();a["CAMS"]["original_frozen_checkpoint_count"]=17
    with pytest.raises(ValueError,match="Unverified"):check(a,p)
    a,p=fixture();p["source_runs"]["AWI"]=999
    with pytest.raises(ValueError,match="integrity"):check(a,p)

def test_reject_unmatched_frozen_source_and_bad_day_precision():
    a,p=fixture();a["BCC"]["records"][0]["three_day_event_day_precision"]=1.4
    with pytest.raises(ValueError,match="invalid"):check(a,p)
    a,p=fixture();a["AWI"]["records"][0]["policies"]["greedy_0"]["fragmentation_rate"]+=.1
    with pytest.raises(ValueError,match="differ"):check(a,p)

def test_generate_twelve_pairs_and_three_member_summary(tmp_path):
    a,p=fixture();out=tmp_path/"v563"
    d=build(a,p,out)
    assert d["status"]==STATUS and d["independent_GCM_count"]==3
    with (out/"v563_12_original_event_day_skill_cases.csv").open() as io:
        assert len(list(csv.DictReader(io)))==12
    with (out/"v563_three_GCM_event_day_skill_summaries.csv").open() as io:
        assert len(list(csv.DictReader(io)))==3
    with pytest.raises(FileExistsError):build(a,p,out)
