"""v6.65 targeted retry for v6.64 inconclusive source chunks; analysis only.

A complete compressed-object SHA comparison is meaningful only when every
byte was fetched. Perform bounded HEAD/GET for exactly three previously
inconclusive ORIGINAL Historical Zarr objects. Never touch SSP, train models,
modify publication text, or claim the NetCDF DRS source version is verified.
"""
from __future__ import annotations
import argparse,hashlib,json,urllib.request,urllib.error,socket
from pathlib import Path
MAX_BYTES=225_000_000
RETRY_COUNT=3

def choose(original):
    if (original.get("status")!="V664_BOUNDED_REMOTE_HISTORICAL_ZARR_CHUNK_SHA_SPOT_CHECK"
        or original.get("checked_candidates")!=4
        or original.get("match_count")!=1
        or original.get("mismatch_count")!=0
        or original.get("inconclusive_count")!=3
        or len(original.get("rows",[]))!=4):
        raise ValueError("Not original v6.64 1-match/3-inconclusive source evidence")
    candidates=[]
    for row in original["rows"]:
        u=row.get("url","")
        if (not u.startswith("https://storage.googleapis.com/cmip6/CMIP6/CMIP/")
            or "/historical/" not in u or "/tas/" not in u
            or any(s in u for s in ("/ssp245/","/ssp585/","/ssp126/","/ssp370/"))):
            raise ValueError("Not strictly source Historical URL")
        if row.get("finding")=="MATCH":continue
        if row.get("finding") not in ("INCONCLUSIVE_NETWORK","INCONCLUSIVE_OVERSIZE"):
            raise ValueError("Only original inconclusive candidates can be retried")
        if (len(row.get("expected_original_SHA256",""))!=64
            or row.get("GCM") not in ("CESM2","CNRM-CM6-1")):
            raise ValueError("Unverified digest or GCM")
        candidates.append(row)
    if len(candidates)!=RETRY_COUNT:raise ValueError("Unexpected candidate count")
    return candidates

def read_remote(url,limit=MAX_BYTES):
    head_size=None;head_status="HEAD_UNAVAILABLE"
    try:
        req=urllib.request.Request(url,method="HEAD",
          headers={"User-Agent":"research-source-integrity-v665/1.0"})
        with urllib.request.urlopen(req,timeout=35) as response:
            size=response.headers.get("Content-Length")
            head_size=int(size) if size and size.isdigit() else None
            head_status="HEAD_OK"
    except (urllib.error.URLError,TimeoutError,socket.timeout,OSError):
        pass
    if head_size is not None and head_size>limit:
        return {"finding":"INCONCLUSIVE_SIZE_LIMIT","HEAD_bytes":head_size,
                "HEAD_status":head_status,"remote_SHA256":None,"download_bytes":0}
    try:
        req=urllib.request.Request(url,headers={"User-Agent":"research-source-integrity-v665/1.0"})
        h=hashlib.sha256();size=0
        with urllib.request.urlopen(req,timeout=120) as response:
            while True:
                block=response.read(1024*1024)
                if not block:break
                size+=len(block)
                if size>limit:
                    return {"finding":"INCONCLUSIVE_SIZE_LIMIT","HEAD_bytes":head_size,
                        "HEAD_status":head_status,"remote_SHA256":None,"download_bytes":size}
                h.update(block)
        return {"finding":"HASH_COMPUTED","HEAD_bytes":head_size,
            "HEAD_status":head_status,"remote_SHA256":h.hexdigest(),"download_bytes":size}
    except (urllib.error.URLError,TimeoutError,socket.timeout,OSError) as e:
        return {"finding":"INCONCLUSIVE_NETWORK","HEAD_bytes":head_size,
            "HEAD_status":head_status,"remote_SHA256":None,"download_bytes":None,
            "error_class":type(e).__name__}

def audit(original,fetcher=read_remote):
    choices=choose(original);rows=[]
    for row in choices:
        result=fetcher(row["url"])
        finding=result["finding"]
        if finding=="HASH_COMPUTED":
            finding=("MATCH" if result["remote_SHA256"]==row["expected_original_SHA256"]
                     else "HASH_MISMATCH")
        elif finding not in ("INCONCLUSIVE_SIZE_LIMIT","INCONCLUSIVE_NETWORK"):
            raise ValueError("Unexpected remote-result contract")
        rows.append({"GCM":row["GCM"],"chunk_index":row["chunk_index"],
          "url":row["url"],"original_v664_finding":row["finding"],
          "expected_original_SHA256":row["expected_original_SHA256"],
          **result,"finding":finding})
    return {"status":"V665_TARGETED_THREE_ORIGINAL_HISTORICAL_ZARR_SOURCE_RETRIES",
      "source_v664_original_match_count":1,
      "original_v664_matched_object_preserved_not_rechecked":True,
      "new_match_count":sum(x["finding"]=="MATCH" for x in rows),
      "new_mismatch_count":sum(x["finding"]=="HASH_MISMATCH" for x in rows),
      "new_inconclusive_count":sum(x["finding"].startswith("INCONCLUSIVE") for x in rows),
      "max_per_object_bytes":MAX_BYTES,"rechecked_original_inconclusives":len(rows),
      "original_ESGF_NetCDF_DRS_version_verified":False,
      "original_source_errata_version_resolved":False,
      "all_67_original_Zarr_chunks_verified":False,
      "own_research_DOI_issued":False,
      "no_SSP_reads_or_model_training_or_manuscript_changes":True,
      "rows":rows}

def main():
    p=argparse.ArgumentParser();p.add_argument("--v664",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    data=audit(json.loads(a.v664.read_text()))
    if a.output.exists():raise FileExistsError("Source result cannot be overwritten")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(data,indent=2)+"\n")
    for x in data["rows"]:
        print("ORIGINAL",x["GCM"],"chunk",x["chunk_index"],
              "before",x["original_v664_finding"],"after",x["finding"],
              "bytes",x.get("download_bytes"),"HEAD",x.get("HEAD_bytes"))
    print("TOTAL: new matches",data["new_match_count"],"mismatches",
          data["new_mismatch_count"],"inconclusive",data["new_inconclusive_count"])
    if data["new_mismatch_count"]:raise RuntimeError("Historical source content drift: investigate")
if __name__=="__main__":main()
