"""E1 v6.01: evidence-gated eligibility for NEW future SSP evaluation data.

Only reads a metadata JSON candidate inventory. It MUST NOT open climate
targets, train any FNO, select a postprocessor or announce skill. Historical
2040/2050 SSP source cohorts are already inspected: fail closed if reused as a
novel prospective holdout. A truly novel extra GCM and a new time window
must be present with attributable native source, checkpoint, provenance
and an independent attestable target-access history.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

STATUS="v601_FUTURE_SSP_NOVEL_SOURCE_AND_YEAR_METADATA_PREFLIGHT_ONLY"
EXPOSED_GCM=("AWI-CM-1-1-MR","BCC-CSM2-MR","CAMS-CSM1-0")
ALREADY_EXAMINED_YEARS=(2040,2050)
SCENARIOS=("ssp245","ssp585")
REQUIRED=("source_id","member_id","grid_label","table_id","variable_id",
          "scenario","year_start","year_end","calendar","units",
          "native_lat_count","native_lon_count","dataset_uri","catalog_provenance",
          "original_source_data_sha256","access_history_attestation")
CALENDARS=("gregorian","standard","proleptic_gregorian","noleap","365_day","360_day")
HEX=set("0123456789abcdef")

def candidate_errors(record):
    errors=[]
    if not isinstance(record,dict):
        return ["candidate_record_not_an_object"]
    missing=[k for k in REQUIRED if k not in record or record[k] in (None,"")]
    if missing:return ["missing_required_metadata:"+",".join(missing)]
    for key in ("source_id","member_id","grid_label","dataset_uri","catalog_provenance"):
        if not isinstance(record[key],str) or not record[key].strip():
            errors.append("invalid_"+key)
    if record["table_id"]!="day" or record["variable_id"]!="tas":
        errors.append("not_native_daily_tas")
    if record["scenario"] not in SCENARIOS:errors.append("missing_required_SSP_pathway")
    if record["calendar"] not in CALENDARS:errors.append("unsupported_native_calendar")
    if record["units"] not in ("K","kelvin"):
        errors.append("must_be_daily_mean_kelvin")
    y0,y1=record["year_start"],record["year_end"]
    if type(y0) is not int or type(y1) is not int or not (2056<=y0<=y1<=2100):
        errors.append("new_predeclared_future_years_required")
    elif set(range(y0,y1+1)) & set(ALREADY_EXAMINED_YEARS):
        errors.append("previously_inspected_2040_2050_source_year")
    elif (y1-y0+1)<10:
        errors.append("at_least_ten_complete_years_required")
    if record["source_id"] in EXPOSED_GCM:
        errors.append("new_independent_GCM_required_for_primary_claim")
    for k in ("native_lat_count","native_lon_count"):
        if type(record[k]) is not int or record[k]<2:
            errors.append("invalid_"+k)
    h=record["original_source_data_sha256"]
    if not isinstance(h,str) or len(h)!=64 or any(ch not in HEX for ch in h.lower()):
        errors.append("missing_valid_original_source_SHA256")
    # Prior human-recorded attestation is necessary, but never independently
    # sufficient. Machine must still verify target bytes and coverage later.
    att=record["access_history_attestation"]
    if not isinstance(att,dict):
        errors.append("access_history_attestation_not_a_record")
    else:
        if att.get("future_target_data_opened_for_model_selection") is not False:
            errors.append("future_targets_already_used_for_selection_or_unknown")
        if att.get("future_target_data_opened_for_threshold_fitting") is not False:
            errors.append("future_targets_already_used_for_threshold_or_unknown")
        if att.get("future_target_data_opened_for_researcher_inspection") is not False:
            errors.append("future_targets_already_inspected_or_unknown")
        if not isinstance(att.get("attestation_basis"),str) or not att["attestation_basis"].strip():
            errors.append("unverified_access_history_attestation")
    return errors

def preflight(inventory):
    if not isinstance(inventory,dict):raise ValueError("Metadata candidate inventory required")
    rows=inventory.get("candidate_datasets")
    if not isinstance(rows,list):raise ValueError("Missing candidate_datasets list")
    checked=[{"index":i,"source_id":r.get("source_id","unknown") if isinstance(r,dict) else "invalid",
              "scenario":r.get("scenario","unknown") if isinstance(r,dict) else "invalid",
              "eligibility_errors":candidate_errors(r)} for i,r in enumerate(rows)]
    valid=[rows[i] for i,x in enumerate(checked) if not x["eligibility_errors"]]
    # Both SSP pathways must be available for the SAME genuinely new source
    # realization/grid and exactly matched new period.
    paired=[]
    bykey={}
    for record in valid:
        key=tuple(record[k] for k in ("source_id","member_id","grid_label",
                  "table_id","variable_id","year_start","year_end",
                  "calendar","native_lat_count","native_lon_count"))
        bykey.setdefault(key,set()).add(record["scenario"])
    for k,s in bykey.items():
        if set(SCENARIOS)==s:paired.append(k)
    status=("CANDIDATE_METADATA_ONLY_NOT_DATA_VERIFIED" if paired
            else "BLOCKED_NO_NEW_UNINSPECTED_PAIRED_SSP_SOURCE")
    return {
        "status":status,"schema":STATUS,
        "candidate_records":len(rows),
        "valid_candidate_records":len(valid),
        "new_paired_GCM_realizations_with_two_SSP_paths":len(paired),
        "candidate_findings":checked,
        "native_2060s_target_bytes_opened":False,
        "source_data_SHA256_actually_verified":False,
        "new_GCM_source_independence_machine_verified":False,
        "access_history_independently_verified":False,
        "prospective_SSP_test_executed":False,
        "prospective_SSP_skill_established":False,
        "evaluation_checkpoint_frozen_and_authenticated":False,
        "original_2040_2050_future_data_recognized_as_previously_exposed":True,
        "remaining_gates":[
            "Acquire and authenticate an original new GCM daily tas source and BOTH SSP pathways",
            "Verify all original native daily source SHA256, calendars, timeline and source member identity",
            "Independently verify target-data access history and pre-existing frozen model/analysis policy",
            "Lock original train-only threshold, metric definitions and temporal splits before opening evaluation targets",
            "Audit any grid/forecast-task mismatch before using a frozen FNO checkpoint",
            "Require independent predeclared prospective test and paired-year uncertainty"
        ],
    }

def run(candidate_file,outdir):
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite preregistration/source preflight")
    p=Path(candidate_file)
    inventory=json.loads(p.read_text())
    result=preflight(inventory)
    result["original_input_inventory_sha256"]=hashlib.sha256(p.read_bytes()).hexdigest()
    out.mkdir(parents=True)
    (out/"v601_prospective_SSP_source_access_preflight_NOT_EVALUATION.json").write_text(
        json.dumps(result,indent=2)+"\n")
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--candidate-file",required=True)
    p.add_argument("--output-dir",required=True)
    args=p.parse_args()
    print(json.dumps(run(args.candidate_file,args.output_dir),indent=2))
