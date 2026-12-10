"""Source-only audit of two CMIP6 official model data citations (no manuscript edits).

Public dataset DOI is NOT the research-result DOI. Model-level current licence
does not establish the ingested historical source file versions or their hashes.
"""
import argparse,json,hashlib
from pathlib import Path
D={
"CESM2":("r10i1p1f1","gn","10.22033/ESGF/CMIP6.7627"),
"CNRM-CM6-1":("r1i1p1f2","gr","10.22033/ESGF/CMIP6.4066")}
def audit(p):
    x=json.loads(p.read_text())
    if x.get("status")!="V662_OFFICIAL_CMIP6_MODEL_DATASET_CITATION_AUDIT_NOT_FILE_LEVEL_REPRODUCTION":
        raise ValueError("Not an audited citation scope")
    if (x.get("exact_original_file_versions_verified") is not False
        or x.get("exact_original_file_paths_verified") is not False
        or x.get("own_software_or_data_DOI_issued") is not False
        or x.get("original_CMIP6_TAS_redistributed") is not False):
        raise ValueError("Misrepresented original source version or research release")
    sources=x.get("sources",[])
    if len(sources)!=2 or {a["model"] for a in sources}!=set(D):
        raise ValueError("Incorrect original model roster")
    for a in sources:
        if ((a["variant_label"],a["grid_label"],a["dataset_doi"])!=D[a["model"]]
            or (a["variable"],a["frequency"],a["experiment"])!=("tas","day","historical")
            or a["license_for_source_id"]!="CC BY 4.0"
            or "catalogue.ceda.ac.uk" not in a["catalogue"]
            or "NOT verified" not in a["license_note"]):
            raise ValueError("Unsupported citation/model-level license claim")
    return {"status":"PASS_CITATION_LEVEL_ONLY","own_research_DOI_issued":False,
        "original_file_versions_verified":False,
        "original_CMIP6_TAS_copied":False,
        "source_count":2,"manifest_sha256":hashlib.sha256(p.read_bytes()).hexdigest()}
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--manifest",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    out=audit(a.manifest)
    if a.output.exists():raise FileExistsError("Refuse overwrite")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2)+"\n")
    print("PASS official upstream DOI IDs, provenance not version-level, NO own archive DOI")
if __name__=="__main__":main()
