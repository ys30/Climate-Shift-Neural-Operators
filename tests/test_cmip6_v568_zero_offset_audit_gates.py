"""Synthetic input validation only; no original climate source replay is asserted."""
import pytest
from scripts.audit_cmip6_v568_zero_offset_against_v565 import gate_original_source

def template():
    return {
       "status":"v565_three_GCM_frozen_event_day_weighted_confusion_FPR",
       "independent_GCM_count":3,
       "source_frozen_model_seed_rows":84,
       "correlated_GCM_year_SSP_cases":12,
       "original_historical_only_checkpoint_count":54,
       "all_source_predicted_event_day_weights_reproduced":True,
       "original_source_rows":[
           {"gcm":g,"year":year,"scenario":scenario,"model":m,
            "historical_multiplier":weight,"seed":seed}
           for g in ("AWI","BCC","CAMS")
           for year in (2040,2050)
           for scenario in ("ssp245","ssp585")
           for m,weight,seed in ([("persistence",None,None)]
                                + [("fno",w,s) for w in (1,4) for s in (11,22,33)])
       ]
    }

def test_exact_source_84_keys_gate():
    assert len(gate_original_source(template())) == 84

def test_duplicate_original_seeds_blocked():
    d=template()
    d["original_source_rows"][1]=d["original_source_rows"][0].copy()
    with pytest.raises(ValueError,match="Duplicated"):
        gate_original_source(d)

def test_wrong_original_provenance_blocked():
    d=template()
    d["original_historical_only_checkpoint_count"]=53
    with pytest.raises(ValueError,match="original successful"):
        gate_original_source(d)

def test_original_exact_arm_grid_rejects_missing_seed_identity():
    d=template()
    d["original_source_rows"][-1]["seed"]=44
    with pytest.raises(ValueError, match="identity mismatch"):
        gate_original_source(d)

def test_rate_audits_no_longer_allow_half_percentage_point_difference():
    from scripts.audit_cmip6_v568_zero_offset_against_v565 import close
    with pytest.raises(ValueError,match="confusion mismatch"):
        close(0.105,0.100,"FPR",is_rate=True)
    close(0.100001,0.100,"FPR",is_rate=True)
    with pytest.raises(ValueError,match="confusion mismatch"):
        close(100.01,100.00,"TP area",is_rate=False)
    close(100.001,100.00,"TP area",is_rate=False)
