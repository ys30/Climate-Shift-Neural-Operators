"""v6.30 reconcile archived source timeline eligibility with the v6.29 no-read gate.

This stage consumes only archived v6.05 metadata-derived output and v6.29
freeze manifest. It must not fetch future TAS or validate forecast skill.
"""
import argparse
import hashlib
import json
from pathlib import Path

V605_STATUS = "v605_SOURCE_LOCKED_HISTORICAL_CANDIDATE_SPLIT_AND_NATIVE_GRID_READINESS_ONLY"
V629_STATUS = "BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE"
EXPECTED = {
    "CESM2": ("r10i1p1f1", "gn", (192, 288), (24, 36)),
    "CNRM-CM6-1": ("r1i1p1f2", "gr", (128, 256), (16, 32)),
}
def sha(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()

def reconcile(a,b):
    if a.get("status") != V605_STATUS or b.get("status") != V629_STATUS:
        raise ValueError("Archive statuses are not the pinned metadata/readiness statuses")
    if (a.get("complete_2060s_pair_count") != 2
        or a.get("historical_2015_boundary_overlap_GCMs") != ["CESM2"]
        or a.get("source_temperature_chunk_read_count") != 0
        or a.get("new_SSP_forecast_scored") is not False
        or a.get("original_SSP_independent_access_history_approved") is not False):
        raise ValueError("v605 metadata-only source evidence changed")
    if (b.get("source_inventory_candidates") != 0
        or b.get("future_ssp_temperature_arrays_read") != 0
        or b.get("future_skill_claimed") is not False
        or b.get("independent_prospective_validation_established") is not False
        or b.get("retraining_allowed") is not False):
        raise ValueError("v629 no-read source block changed")
    rows=a.get("source_rows")
    if not isinstance(rows,list) or len(rows)!=3:
        raise ValueError("v605 expected exactly three metadata candidates")
    by_name={x["GCM"]:x for x in rows}
    if set(by_name)!=set(EXPECTED)|{"ACCESS-CM2"}:
        raise ValueError("unexpected GCM metadata names")
    if by_name["ACCESS-CM2"]["both_2060s_source_time_coordinate_complete"] is not False:
        raise ValueError("ACCESS paired SSP source now needs fresh audit")
    report=[]
    for name,(member,grid,native,coarse) in EXPECTED.items():
        x=by_name[name]
        if (x["member_id"]!=member or x["grid_label"]!=grid
            or (x["native_lat"],x["native_lon"])!=native
            or x["both_2060s_source_time_coordinate_complete"] is not True
            or x["SSP245_2060s_complete"] is not True
            or x["SSP585_2060s_complete"] is not True
            or b["gcm_policy"][name]["coarse_shape"] != list(coarse)
            or b["gcm_policy"][name]["member"] != member
            or b["gcm_policy"][name]["grid"] != grid
            or b["fno_offset_kelvin"][name] != 0.0):
            raise ValueError("v605-v629 GCM member/grid/frozen policy mismatch")
        if x["Historical_SSP245_source_date_overlap_at_Historical_end"] != (name=="CESM2"):
            raise ValueError("Historical-SSP boundary overlap mismatch")
        report.append({
            "GCM":name,"member_id":member,"grid":grid,
            "native_grid":list(native),"FNO_coarse_grid":list(coarse),
            "2060s_SSP245_time_only_complete":True,
            "2060s_SSP585_time_only_complete":True,
            "source_member_grid_metadata_consistent":True,
            "source_TAS_values_and_unexamined_access_history_approved":False,
            "SSP_eligibility":"BLOCKED_PENDING_INDEPENDENT_TAS_SOURCE_AND_ACCESS_HISTORY_AUDIT",
            "Historical_SSP_boundary_overlap":name=="CESM2",
        })
    return {
        "status":"v630_METADATA_READY_TWO_GCMS_BUT_FUTURE_SOURCE_ACCESS_BLOCKED",
        "reconciled_GCMs":report,
        "number_timeline_ready":2,
        "number_independently_prospective_ready":0,
        "future_ssp_tas_chunk_reads":0,
        "new_model_inference":False,
        "new_SSP_skill_established":False,
        "future_data_download_authorized":False,
        "historical_1970s_retro_not_blind":True,
        "next_gate":"independent original SSP target provenance/attestation, calendar boundary handling, frozen evaluation bundle, future TAS byte checks AFTER approval"
    }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--v605",type=Path,required=True)
    ap.add_argument("--v629",type=Path,required=True)
    ap.add_argument("--output-dir",type=Path,required=True)
    args=ap.parse_args()
    a=json.loads(args.v605.read_text())
    b=json.loads(args.v629.read_text())
    d=reconcile(a,b)
    d["original_v605_archive_sha256"]=sha(args.v605)
    d["original_v629_archive_sha256"]=sha(args.v629)
    args.output_dir.mkdir(parents=True,exist_ok=False)
    (args.output_dir/"v630_two_GCM_2060s_source_audit_gate_NOT_FUTURE_EVALUATION.json").write_text(json.dumps(d,indent=2)+"\n")
    print(d["status"])
if __name__=="__main__":
    main()
