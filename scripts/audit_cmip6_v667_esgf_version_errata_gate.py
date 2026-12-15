"""v6.67 evidence-level audit: no invented ESGF version/errata or research DOI.

This runs ONLY in GitHub analysis. Manuscripts are edited locally.
"""
from __future__ import annotations
import json,hashlib,argparse
from pathlib import Path
EXPECTED={
    "CESM2":("r10i1p1f1","gn","10.22033/ESGF/CMIP6.7627"),
    "CNRM-CM6-1":("r1i1p1f2","gr","10.22033/ESGF/CMIP6.4066")
}
STATUS="V667_CMIP6_VERSION_ERRATA_TRIAGE_NOT_FILE_LEVEL_RESOLUTION"
def audit(raw:bytes):
    data=json.loads(raw)
    if data.get("status")!=STATUS or data.get("publication_approval") is not False or data.get("own_research_doi") is not None:
        raise ValueError("Invalid publication/version evidence status")
    if (data.get("confirmed",{}).get("full_current_Zarr_sha256_matches")!=67 or
        data.get("confirmed",{}).get("original_Historical_Zarr_compressed_chunks")!=67):
        raise ValueError("Source historical byte integrity not supported")
    records=data.get("source_records",[])
    if len(records)!=2 or {x["source_id"] for x in records}!=set(EXPECTED):
        raise ValueError("Original GCM cohort mismatch")
    for x in records:
        g=x["source_id"]
        if (x["member_id"],x["grid_label"],x["dataset_doi"])!=EXPECTED[g]:
            raise ValueError("Original GCM/DOI member-grid identity mismatch")
        if (x["exact_original_netCDF_version"] is not None
          or x["original_esgf_PID"] is not None
          or x["errata_resolved_for_exact_source"] is not False):
            raise ValueError("Must not claim exact ESGF NetCDF version or resolved errata")
        if not x["dataset_key_without_version"].endswith(
            f"{g}.historical.{x['member_id']}.day.tas.{x['grid_label']}"):
            raise ValueError("Source DRS identity invalid")
    if not data["source_of_record"]["esgf_errata_api"].startswith("https://ipsl.gitbook.io/"):
        raise ValueError("Official API documentation missing")
    return {"status":"PASS_LIMITED_VERSION_ERRATA_TRIAGE",
        "original_zarr_byte_integrity_verified":True,
        "exact_original_netCDF_ESGF_version_verified":False,
        "original_esgf_PID_verified":False,
        "specific_source_errata_resolved":False,
        "no_own_research_DOI_issued":True,
        "no_manuscript_files_written":True,
        "audit_input_sha256":hashlib.sha256(raw).hexdigest(),
        "source_count":2}
def main():
    p=argparse.ArgumentParser();p.add_argument("--source",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);z=p.parse_args()
    result=audit(z.source.read_bytes())
    if z.output.exists():raise FileExistsError("No overwrite")
    z.output.parent.mkdir(parents=True,exist_ok=True)
    z.output.write_text(json.dumps(result,indent=2)+"\n")
    print("PASS exact NetCDF version UNKNOWN, exact version errata UNKNOWN, own DOI NOT published")
if __name__=="__main__":main()
