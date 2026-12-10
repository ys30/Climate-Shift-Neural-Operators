"""v6.64 bounded, independent spot revalidation of original Historical Zarr blobs.

Inputs: archived v6.63 immutable historical Zarr URL/chunk SHA manifest.
Re-read at most 2 different compressed chunks per GCM (1960s and 2010s
if available). No full native temperature decode, forecast, SSP or manuscript.
If unavailable/oversize, mark INCONCLUSIVE rather than silently success.
"""
from __future__ import annotations
import argparse,hashlib,json,urllib.request,urllib.error
from pathlib import Path
MAX_BYTES=40_000_000
EXPECTED={"CESM2":"r10i1p1f1","CNRM-CM6-1":"r1i1p1f2"}
def plan(ledger):
    if ledger.get("status")!="V663_SOURCE_BACKED_ZARR_CHUNK_FINGERPRINTS_NOT_ORIGINAL_NETCDF_VERSION" or ledger.get("source_Historical_summer_year_count")!=110 or ledger.get("original_unique_compressed_chunks_count")!=67:
        raise ValueError("Wrong original fingerprint source")
    original=ledger["original_source_metadata"]
    choices=[]
    for g in EXPECTED:
        root=original[g]["metadata_url"]
        if (not root.startswith("https://storage.googleapis.com/cmip6/CMIP6/CMIP/")
            or "/historical/" not in root or f"/{EXPECTED[g]}/" not in root
            or not root.endswith("/.zmetadata") or "/ssp" in root):
            raise ValueError("Not the locked original Historical source")
        chunklist=[x for x in ledger["original_chunk_SHA256_mapping"] if x["GCM"]==g]
        if len(chunklist)<2:raise ValueError("Insufficient original chunks")
        indices=[chunklist[0],chunklist[-1]]
        for item in indices:
            idx=item["chunk_index"];sha=item["SHA256"]
            if not isinstance(idx,int) or idx<0 or len(sha)!=64:
                raise ValueError("Invalid archived source chunk index/hash")
            choices.append({"GCM":g,"chunk_index":idx,"expected_original_SHA256":sha,
                            "url":root.removesuffix("/.zmetadata")+f"/tas/{idx}.0.0"})
    return choices
def fetch(url,limit=MAX_BYTES):
    req=urllib.request.Request(url,headers={"User-Agent":"research-source-integrity-v664/1.0"})
    with urllib.request.urlopen(req,timeout=75) as f:
        # Stream with bounded memory: if more than limit, explicitly inconclusive.
        h=hashlib.sha256();size=0
        while True:
            block=f.read(min(1_000_000,limit+1-size))
            if not block:break
            size+=len(block)
            if size>limit:return ("OVERSIZE_NOT_VERIFIED",None,size)
            h.update(block)
        return ("COMPLETE",h.hexdigest(),size)
def audit(ledger,loader=fetch):
    cases=plan(ledger);out=[]
    for case in cases:
        try:
            status,remote_sha,bytes_read=loader(case["url"])
            if status=="COMPLETE":
                match=remote_sha==case["expected_original_SHA256"]
                finding="MATCH" if match else "HASH_MISMATCH"
            elif status=="OVERSIZE_NOT_VERIFIED":
                finding="INCONCLUSIVE_OVERSIZE"
            else:
                raise ValueError("Unsupported fetch status")
        except (urllib.error.URLError,TimeoutError,OSError) as e:
            finding="INCONCLUSIVE_NETWORK"
            remote_sha=None;bytes_read=None
        out.append({**case,"finding":finding,"new_remote_SHA256":remote_sha,
                    "bytes_read":bytes_read})
    return {"status":"V664_BOUNDED_REMOTE_HISTORICAL_ZARR_CHUNK_SHA_SPOT_CHECK",
      "archived_ledger_SHA256_not_same_as_remote_content":True,
      "original_NetCDF_ESGF_DRS_version_verified":False,
      "CMIP6_errata_version_specific_resolution_complete":False,
      "all_67_Zarr_chunks_reverified":False,
      "no_SSP_reads":True,"no_training_or_inference":True,
      "no_own_research_DOI_issued":True,
      "checked_candidates":len(out),
      "match_count":sum(x["finding"]=="MATCH" for x in out),
      "mismatch_count":sum(x["finding"]=="HASH_MISMATCH" for x in out),
      "inconclusive_count":sum(x["finding"].startswith("INCONCLUSIVE") for x in out),
      "rows":out}
def main():
    p=argparse.ArgumentParser();p.add_argument("--source-ledger",type=Path,required=True);p.add_argument("--output",type=Path,required=True);args=p.parse_args()
    record=audit(json.loads(args.source_ledger.read_text()))
    if args.output.exists():raise FileExistsError("Refuse original output overwrite")
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_text(json.dumps(record,indent=2)+"\n")
    print("BOUNDED",record["checked_candidates"],"MATCH",record["match_count"],"MISMATCH",record["mismatch_count"],"INCONCLUSIVE",record["inconclusive_count"])
    if record["mismatch_count"]:raise RuntimeError("Original source drift detected; investigate")
if __name__=="__main__":main()
