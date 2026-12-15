"""v6.66 bounded parallel audit for ALL original Historical Zarr compressed chunks.

This is an analysis-only byte integrity check, not an original NetCDF DRS
version check or scientific re-inference. Four previous matches are reused by
SHA-authenticated v6.64 and v6.65 result manifests, then remaining chunks are
fetched independently. Every chunk has an explicit status; network/size failures
are INCONCLUSIVE and never silently marked as verified.

No manuscript or model output is written to the GitHub repository.
"""
from __future__ import annotations
import argparse,concurrent.futures,hashlib,json,socket,urllib.error,urllib.request
from pathlib import Path
from scripts.audit_cmip6_v665_targeted_remote_zarr import read_remote

STATUS="V666_ALL_ORIGINAL_ZARR_CHUNKS_REMOTE_BYTE_CHECK_NOT_NETCDF_VERSION"
MAX_PER_OBJECT=225_000_000
SHARDS=4
def check_inputs(ledger,v664,v665):
    if (ledger.get("status")!="V663_SOURCE_BACKED_ZARR_CHUNK_FINGERPRINTS_NOT_ORIGINAL_NETCDF_VERSION"
       or ledger.get("source_Historical_summer_year_count")!=110
       or ledger.get("original_unique_compressed_chunks_count")!=67
       or v664.get("status")!="V664_BOUNDED_REMOTE_HISTORICAL_ZARR_CHUNK_SHA_SPOT_CHECK"
       or v665.get("status")!="V665_TARGETED_THREE_ORIGINAL_HISTORICAL_ZARR_SOURCE_RETRIES"):
        raise ValueError("Wrong original evidence chain")
    if (v664.get("match_count")!=1 or v664.get("mismatch_count")!=0
        or v665.get("new_match_count")!=3 or v665.get("new_mismatch_count")!=0):
        raise ValueError("Prior 4 checks must all match")
    base=ledger["original_source_metadata"]
    exact={(x["GCM"],x["chunk_index"]):x["SHA256"] for x in ledger["original_chunk_SHA256_mapping"]}
    if len(exact)!=67 or {g for g,i in exact}!={"CESM2","CNRM-CM6-1"}:
        raise ValueError("67 original source identities not recovered")
    previously=[]
    for a in v664["rows"]:
        if a["finding"]=="MATCH":previously.append(a)
    for a in v665["rows"]:
        if a["finding"]=="MATCH":previously.append(a)
    if len(previously)!=4:raise ValueError("Expected exactly four previous matches")
    checked={}
    for a in previously:
        key=(a["GCM"],a["chunk_index"])
        if key not in exact or a["expected_original_SHA256"]!=exact[key] or key in checked:
            raise ValueError("Prior digest not authentic original source")
        if a.get("new_remote_SHA256",a.get("remote_SHA256"))!=exact[key]:
            raise ValueError("Prior remote digest missing or not same as original")
        checked[key]=a
    return base,exact,checked

def make_jobs(ledger,v664,v665):
    base,original,checked=check_inputs(ledger,v664,v665)
    jobs=[]
    for (g,i),expected in sorted(original.items()):
        if (g,i) in checked:continue
        src=base[g]
        url=src["metadata_url"].removesuffix("/.zmetadata")+f"/tas/{i}.0.0"
        if (not url.startswith("https://storage.googleapis.com/cmip6/CMIP6/CMIP/")
          or "/historical/" not in url or any(b in url for b in ("/ssp245/","/ssp585/","/ssp126/","/ssp370/"))
          or src["ensemble"] not in src["metadata_url"]
          or src["grid"] not in src["metadata_url"]):
            raise ValueError("Unapproved remote data URL")
        jobs.append({"GCM":g,"chunk_index":i,"original_SHA256":expected,"url":url})
    if len(jobs)!=63:raise ValueError("Original previously unchecked chunk count not 63")
    return jobs,checked

def run_shard(ledger,v664,v665,shard,fetcher=read_remote):
    if type(shard)!=int or shard<0 or shard>=SHARDS:raise ValueError("Invalid shard")
    jobs,previous=make_jobs(ledger,v664,v665)
    subset=[j for n,j in enumerate(jobs) if n%SHARDS==shard]
    def process(job):
        try:
            r=fetcher(job["url"],limit=MAX_PER_OBJECT)
            if r["finding"]=="HASH_COMPUTED":
                finding="MATCH" if r["remote_SHA256"]==job["original_SHA256"] else "HASH_MISMATCH"
            elif r["finding"]=="INCONCLUSIVE_SIZE_LIMIT":
                finding="INCONCLUSIVE_SIZE_LIMIT"
            elif r["finding"]=="INCONCLUSIVE_NETWORK":
                finding="INCONCLUSIVE_NETWORK"
            else:raise ValueError("Unexpected fetch status")
            return {**job,**r,"finding":finding}
        except (urllib.error.URLError,TimeoutError,socket.timeout,OSError) as e:
            return {**job,"finding":"INCONCLUSIVE_NETWORK","error_class":type(e).__name__}
    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        rows=list(ex.map(process,subset))
    if len(rows)!=len(subset):raise ValueError("Lost source candidates")
    return {"status":STATUS,"shard":shard,"shard_count":SHARDS,
      "previously_checked_original_chunks":len(previous),
      "newly_attempted_chunks":len(rows),
      "newly_matching":sum(r["finding"]=="MATCH" for r in rows),
      "newly_mismatched":sum(r["finding"]=="HASH_MISMATCH" for r in rows),
      "newly_inconclusive":sum(r["finding"].startswith("INCONCLUSIVE") for r in rows),
      "original_ESGF_NetCDF_DRS_version_verified":False,
      "version_specific_errata_verified":False,"own_research_DOI_issued":False,
      "future_SSP_TAS_chunks_read":0,"new_model_training_or_inference":False,
      "rows":rows}

def join(ledger,v664,v665,shards):
    jobs,old=make_jobs(ledger,v664,v665)
    expected={(r["GCM"],r["chunk_index"]):r for r in jobs}
    observed={}
    for x in shards:
        if x["status"]!=STATUS or x["shard_count"]!=SHARDS:
            raise ValueError("Wrong shard type")
        for r in x["rows"]:
            k=(r["GCM"],r["chunk_index"])
            if k not in expected or k in observed or r["original_SHA256"]!=expected[k]["original_SHA256"]:
                raise ValueError("Duplicate or unrelated source chunk")
            observed[k]=r
    if len(observed)!=63:raise ValueError(f"Incomplete shard coverage {len(observed)}/63")
    mismatch=[r for r in observed.values() if r["finding"]=="HASH_MISMATCH"]
    notchecked=[r for r in observed.values() if r["finding"].startswith("INCONCLUSIVE")]
    matched=[r for r in observed.values() if r["finding"]=="MATCH"]
    return {"status":STATUS,"original_total_chunks":67,
       "previously_verified_chunks":len(old),"newly_verified_chunks":len(matched),
       "total_verified_chunks":len(old)+len(matched),
       "mismatch_count":len(mismatch),"remaining_inconclusive_count":len(notchecked),
       "full_original_Zarr_chunk_byte_integrity_verified":len(old)+len(matched)==67 and not mismatch and not notchecked,
       "original_ESGF_NetCDF_DRS_version_verified":False,
       "version_specific_errata_verified":False,"own_research_DOI_issued":False,
       "source_inputs_only_no_SSP_or_retraining":True,
       "rows":list(observed.values())}

def main():
    p=argparse.ArgumentParser()
    for k in ("v663","v664","v665"):p.add_argument("--"+k,type=Path,required=True)
    p.add_argument("--shard",type=int)
    p.add_argument("--join",nargs=4,type=Path)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    ledger,v664,v665=(json.loads(getattr(a,k).read_text()) for k in ("v663","v664","v665"))
    if (a.shard is None)==(a.join is None):raise ValueError("Choose shard or join")
    out=(run_shard(ledger,v664,v665,a.shard) if a.shard is not None else
         join(ledger,v664,v665,[json.loads(p.read_text()) for p in a.join]))
    if a.output.exists():raise FileExistsError("No original result overwrite")
    a.output.parent.mkdir(parents=True,exist_ok=True)
    a.output.write_text(json.dumps(out,indent=2)+"\n")
    if a.join:
        print("FINAL verified",out["total_verified_chunks"],"/",out["original_total_chunks"],
          "mismatches",out["mismatch_count"],"inconclusive",out["remaining_inconclusive_count"])
        if out["mismatch_count"]:raise RuntimeError("Source bytes changed: STOP")
    else:
        print("SHARD",a.shard,"MATCH",out["newly_matching"],
            "MISMATCH",out["newly_mismatched"],"INCONCLUSIVE",out["newly_inconclusive"])
        if out["newly_mismatched"]:raise RuntimeError("Original remote chunk SHA mismatch")
if __name__=="__main__":main()
