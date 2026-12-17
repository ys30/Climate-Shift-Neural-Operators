"""v6.69 scientific provenance gate, never authorizes release or writes papers."""
import json,hashlib,argparse
from pathlib import Path
REQUIRED={
 "software":"PRESENT_IN_GIT",
 "primary-scored-confusion-data":"TEMP_ACTIONS_ARTIFACT",
 "FNO-model-checkpoint":"TEMP_ACTIONS_ARTIFACT",
 "source-provenance":"TEMP_ACTIONS_ARTIFACT",
 "all-67-byte-recheck":"TEMP_ACTIONS_ARTIFACT",
 "figure-1":"REGENERABLE_DERIVED_FIGURE",
 "raw-upstream-CMIP6-TAS":"THIRD_PARTY_UPSTREAM_SOURCE",
 "local-manuscripts":"LOCAL_EDITORIAL_ONLY"}
def audit(raw):
 d=json.loads(raw)
 if d.get("status")!="V669_RELEASE_INPUT_INVENTORY_ANALYSIS_ONLY_NOT_APPROVED":raise ValueError("Not release inventory")
 if d.get("repository_license_spdx") is not None or d.get("license_file_in_root") is not False or d.get("checkpoint_weight_file_in_git") is not False:raise ValueError("Do not invent license or checkpoint availability")
 if d.get("creator_approval") is not False or d.get("zenodo_record_published") is not False or d.get("version_release_tag_approved") is not False:raise ValueError("Not approved for release")
 entries=d.get("records",[])
 if len(entries)!=len(REQUIRED) or {r["class"]:r["state"] for r in entries}!=REQUIRED:raise ValueError("Unverified file inventory")
 for e in entries:
  if e["state"]=="TEMP_ACTIONS_ARTIFACT" and (not e.get("artifact_expires_at") or e["rights"].find("APPROVAL")<0):raise ValueError("Ephemeral file or rights not flagged")
  if e["class"] in ("raw-upstream-CMIP6-TAS","local-manuscripts") and e["archive_candidate"] is not False:raise ValueError("Forbidden inclusion in deposited materials")
 if d.get("release_gates",{}).get("DOI")!="NOT_ISSUED":raise ValueError("Invented DOI")
 return {"status":"PASS_RELEASE_BLOCKED_INVENTORY_ONLY","artifact_class_count":len(entries),
   "ephemeral_actions_artifact_classes":sum(x["state"]=="TEMP_ACTIONS_ARTIFACT" for x in entries),
   "release_authorized":False,"doi_published":False,
   "archive_contains_manuscript_or_source_tas":False,
   "source_json_sha256":hashlib.sha256(raw).hexdigest()}
def main():
 a=argparse.ArgumentParser();a.add_argument("--manifest",type=Path,required=True);a.add_argument("--output",type=Path,required=True);z=a.parse_args()
 out=audit(z.manifest.read_bytes())
 if z.output.exists():raise FileExistsError("Do not overwrite evidence")
 z.output.parent.mkdir(parents=True,exist_ok=True)
 z.output.write_text(json.dumps(out,indent=2)+"\n")
 print("PASS 8 classes, 4 temporary artifact classes, NO approved release, NO DOI.")
if __name__=="__main__":main()
