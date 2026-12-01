"""Synthetic end-to-end v5.68 three-GCM zero-offset source gate tests.

The fixtures are FAKE; never use them to support climate skill claims.
"""
import json
import numpy as np
import pytest
from scripts.cmip6_v568_threshold_kernel import event_confusion
from scripts.audit_cmip6_v568_zero_offset_against_v565 import (
    run, digest, CONDITIONS, GCMS, EXPORT_GCM_LABELS, EXPORT_MANIFEST_FILES
)

def build_synthetic_fixture(root, *, corrupt=False):
    base=root/"archive"
    base.mkdir()
    records=[]
    for g in GCMS:
        d=base/g
        d.mkdir()
        cases=[]
        for year,ssp in sorted(CONDITIONS):
            ref=np.full((91,2,3),295,dtype=np.float32)
            ref[5:9,0,0]=310.
            ref[15:19,1,1]=310.
            th=np.full((12,2,3),300,dtype=np.float32)
            lat=np.array([30.,40.])
            months=np.array([6]*29+[7]*31+[8]*31,dtype=np.uint8)
            p=ref.copy()
            forecasts={}
            for weight in (0,3):
                for seed in (11,22,33):
                    x=p.copy()
                    if weight==0:
                        x[5:9,0,0]=299.
                    else:
                        x[5:9,0,0]=310.
                    # Different seed values without changing event-classification;
                    # verify seed array PRESERVATION but not synthetic climate skill.
                    x[0,0,0] += seed/1000
                    forecasts[f"fno_weight_{weight}_seed_{seed}_TAS_K"]=x
            arrays=dict(
                reference_TAS_K=ref,
                persistence_TAS_K=p,
                historical_monthly_p95_K=th,
                target_month=months,
                native_latitude_degrees=lat,
                **forecasts,
            )
            filename=f"{g}_{year}_{ssp}.npz"
            np.savez_compressed(d/filename,**arrays)
            cases.append({"year":year,"scenario":ssp,"archive":filename,
                          "sha256":digest(d/filename)})
            for model,weight,seed,key in (
                [("persistence",None,None,"persistence_TAS_K")]
                +[("fno",w,s,f"fno_weight_{w-1}_seed_{s}_TAS_K")
                  for w in (1,4) for s in (11,22,33)]
            ):
                op=event_confusion(ref,arrays[key],th[months-1],lat)
                records.append({"gcm":g,"year":year,"scenario":ssp,
                                "model":model,"historical_multiplier":weight,"seed":seed,
                                "TP_area":op.tp,"FP_area":op.fp,"FN_area":op.fn,
                                "TN_area":op.tn,"true_positive_rate":op.recall,
                                "precision":op.precision,"false_positive_rate":op.fpr})
        (d/EXPORT_MANIFEST_FILES[g]).write_text(json.dumps({
            "GCM":EXPORT_GCM_LABELS[g],"original_historical_only_checkpoints":18,
            "checkpoint_sha":{str(i):"synthetic" for i in range(18)},
            "calibration_performed":False,"ssp_fitted":False,"cases":cases
        }))
    audit=root/"v565_fake.json"
    audit.write_text(json.dumps({
        "status":"v565_three_GCM_frozen_event_day_weighted_confusion_FPR",
        "independent_GCM_count":3,"source_frozen_model_seed_rows":84,
        "correlated_GCM_year_SSP_cases":12,
        "original_historical_only_checkpoint_count":54,
        "all_source_predicted_event_day_weights_reproduced":True,
        "original_source_rows":records,
    }))
    if corrupt:
        records[0]["FP_area"]+=1
        audit.write_text(json.dumps({**json.loads(audit.read_text()),
                                     "original_source_rows":records}))
    return audit,{g:base/g for g in GCMS}

def test_84_original_source_rows_compare_each_seed(tmp_path):
    audit,paths=build_synthetic_fixture(tmp_path)
    out=run(audit,paths,tmp_path/"result.json")
    assert out["source_verified_rows"]==84
    assert out["independent_GCM_count"]==3
    assert out["calibration_performed"] is False
    assert len(out["rows"])==84
    assert set(out["original_source_replay_differences_by_GCM"])=={"AWI","BCC","CAMS"}
    assert set(out["verified_source_fingerprints"])=={"AWI","BCC","CAMS"}
    for gcm,source in out["verified_source_fingerprints"].items():
        assert len(source["manifest_sha256"])==64
        assert len(source["archives"])==4
        assert len(source["checkpoint_sha"])==18
        assert source["manifest_sha256"]==digest(paths[gcm]/EXPORT_MANIFEST_FILES[gcm])
    for g,summary in out["original_source_replay_differences_by_GCM"].items():
        assert summary["verified_original_arms"]==28
        assert summary["maximum_absolute_weighted_area_difference"]==0
        assert summary["maximum_absolute_rate_difference"]==0

def test_wrong_original_confusion_blocks_release(tmp_path):
    audit,paths=build_synthetic_fixture(tmp_path,corrupt=True)
    output=tmp_path/"result.json"
    with pytest.raises(ValueError,match="source confusion mismatch"):
        run(audit,paths,output)
    assert not output.exists()

def test_source_archive_sha_drift_blocks_release(tmp_path):
    audit,paths=build_synthetic_fixture(tmp_path)
    target=next(paths["AWI"].glob("*.npz"))
    target.write_bytes(target.read_bytes()+b"unauthorized append")
    with pytest.raises(ValueError,match="archive SHA changed"):
        run(audit,paths,tmp_path/"result.json")

def test_wrong_bcc_gcm_source_identity_fails_closed(tmp_path):
    audit,paths=build_synthetic_fixture(tmp_path)
    path=paths["BCC"]/EXPORT_MANIFEST_FILES["BCC"]
    data=json.loads(path.read_text())
    data["GCM"]="BCC"
    path.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="source gates"):
        run(audit,paths,tmp_path/"result.json")

def test_misaligned_summer_target_months_block_source_replay(tmp_path):
    audit,paths=build_synthetic_fixture(tmp_path)
    manifest=paths["CAMS"]/EXPORT_MANIFEST_FILES["CAMS"]
    data=json.loads(manifest.read_text())
    case=data["cases"][0]
    archive=paths["CAMS"]/case["archive"]
    with np.load(archive,allow_pickle=False) as z:
        arrays={key:z[key].copy() for key in z.files}
    arrays["target_month"][28:31]=[7,6,7]  # same permitted months, wrong day sequence
    np.savez_compressed(archive,**arrays)
    case["sha256"]=digest(archive)
    manifest.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="geometry/threshold/date mismatch"):
        run(audit,paths,tmp_path/"result.json")
    assert not (tmp_path/"result.json").exists()

def test_three_exporter_run_ids_attested_with_original_84row(tmp_path):
    audit,dirs=build_synthetic_fixture(tmp_path)
    run_ids={"AWI":101,"BCC":202,"CAMS":303}
    report=run(audit,dirs,tmp_path/"verified.json",source_run_ids=run_ids)
    assert report["source_export_run_ids"]==run_ids
    loaded=json.loads((tmp_path/"verified.json").read_text())
    assert loaded["source_export_run_ids"]==run_ids

@pytest.mark.parametrize("invalid",[
    {"AWI":101,"BCC":202},
    {"AWI":101,"BCC":202,"CAMS":"303"},
    {"AWI":101,"BCC":202,"CAMS":0},
])
def test_incomplete_or_invalid_exporter_run_provenance_rejected(tmp_path,invalid):
    audit,dirs=build_synthetic_fixture(tmp_path)
    target=tmp_path/"verified.json"
    with pytest.raises(ValueError,match="run ID attestation"):
        run(audit,dirs,target,source_run_ids=invalid)
    assert not target.exists()

def test_formal_cli_requires_pinned_three_source_run_ids(tmp_path):
    import subprocess
    import sys
    audit,dirs=build_synthetic_fixture(tmp_path)
    cmd=[sys.executable,"-m","scripts.audit_cmip6_v568_zero_offset_against_v565",
         "--audit-v565",str(audit),"--awi-dir",str(dirs["AWI"]),
         "--bcc-dir",str(dirs["BCC"]),"--cams-dir",str(dirs["CAMS"]),
         "--output",str(tmp_path/"verified.json")]
    p=subprocess.run(cmd,capture_output=True,text=True)
    assert p.returncode==2
    assert "--awi-source-run-id" in p.stderr
    assert "--bcc-source-run-id" in p.stderr
    assert "--cams-source-run-id" in p.stderr
    assert not (tmp_path/"verified.json").exists()
