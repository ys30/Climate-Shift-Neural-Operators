"""v6.52 enforce human approval before any deposit metadata becomes publishable.

This validator does not publish, reserve DOIs, generate fabricated creators,
or convert a blocked draft into a valid production metadata record.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path

STATUS="DRAFT_BLOCKED_PENDING_AUTHOR_APPROVAL_NOT_A_DEPOSIT"
REQUIRED_APPROVALS=("creator_names_and_order","creator_affiliations_and_orcids",
    "dataset_and_derived_code_licensing","CMIP6_upstream_data_terms_checked",
    "public_release_authorized","research_description_and_claim_limits_approved",
    "archive_content_and_restricted_data_reviewed")

def audit_draft(data):
    if (data.get("status")!=STATUS or data.get("doi") is not None
        or data.get("publication_date") is not None or data.get("license") is not None
        or data.get("access_right") is not None or data.get("creators")!=[]):
        raise ValueError("Draft already claims unsupported author, DOI or license metadata")
    if data.get("upload_type")!="dataset" or "STAGING_NOT_DOI.zip" not in data.get("package_name",""):
        raise ValueError("Deposit cannot be represented as permanent/complete")
    approvals=data.get("required_human_review",{})
    if set(approvals)!=set(REQUIRED_APPROVALS) or any(x is not False for x in approvals.values()):
        raise ValueError("Unverified publication approval claims")
    if ("Prospective SSP prediction skill" not in data.get("declared_exclusions",[])
        or "Original full native CMIP6 TAS arrays" not in data.get("declared_exclusions",[])):
        raise ValueError("Data and future-generalization scope limits absent")
    if not data.get("source_repo","").startswith("https://github.com/ys30/Climate-Shift-Neural-Operators"):
        raise ValueError("Unrecognized source provenance")
    return {"status":"VALIDATED_BLOCKED_DRAFT_NOT_PUBLISHED",
       "creators_provided":False,"DOI_issued":False,
       "license_authorized":False,"data_rights_verified":False,
       "safe_to_upload_or_publish":False,"unresolved_approval_count":len(approvals)}

def main():
    a=argparse.ArgumentParser()
    a.add_argument("--draft",type=Path,required=True)
    a.add_argument("--output",type=Path,required=True)
    z=a.parse_args()
    d=audit_draft(json.loads(z.draft.read_text()))
    if z.output.exists():raise FileExistsError("Refuse result overwrite")
    z.output.parent.mkdir(parents=True,exist_ok=True)
    z.output.write_text(json.dumps(d,indent=2)+"\n")
    print("PASS validated deposit draft is BLOCKED (no creator, license, DOI, publication)")
if __name__=="__main__": main()
