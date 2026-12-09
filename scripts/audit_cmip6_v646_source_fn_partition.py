"""v6.46 source-statistical replay: FN local threshold vs run break.

Read original 600-row v6.46 JSON artifact ONLY. Use pooled count ratios,
joint same-year resampling per GCM, fixed six-arm results, no TAS or inference.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
STATUS="v646_AUTHENTIC_ARCHIVED_FN_BELOW_VS_RUN_BREAK_SOURCE_SUMMARY"
SOURCE="v646_REAL_HISTORICAL_FIVE_DAY_FN_SINGLE_DAY_VS_STREAK_BREAK_NOT_BLIND"
GCMS=("CESM2","CNRM-CM6-1")
SEEDS=(11,23,37)
EPOCHS=(2,6)
YEARS=tuple(range(2005,2015))
LEADS=(1,2,3,4,5)
REPS=10000
BOOT_SEED=20261209
A="FNO_FN_same_day_at_or_below_P95"
B="FNO_FN_same_day_above_P95_run_break"
R1="FNO_FN_run_break_streak_length_1"
R2="FNO_FN_run_break_streak_length_2"

def verify(raw):
    d=json.loads(raw)
    if (d.get("status")!=SOURCE or d.get("number_annual_lead_rows")!=600
        or len(d.get("rows",[]))!=600
        or d.get("all_original_FNO_FN_partitioned") is not True
        or d.get("same_day_hot_but_nonqualifying_run_length_1_or_2") is not True
        or d.get("per_year_lead_confusion_and_aggregate_RMSE_reproduce_v640") is not True
        or d.get("original_v639_checkpoint_sha256_verified") is not True
        or d.get("original_v617_train_only_P95_sha256_verified") is not True
        or d.get("original_2005_2014_tas_chunk_sha256_verified") is not True
        or d.get("original_1970s_assessment_TAS_chunks_read")!=0
        or d.get("future_SSP_TAS_chunks_read")!=0
        or d.get("prospective_SSP_generalization") is not False):
        raise ValueError("Original v6.46 source provenance changed")
    records={}
    for r in d["rows"]:
        key=(r["GCM"],r["seed"],r["epochs"],r["year"],r["lead"])
        if key in records or (key[0] not in GCMS or key[1] not in SEEDS
            or key[2] not in EPOCHS or key[3] not in YEARS or key[4] not in LEADS):
            raise ValueError("Unexpected or duplicate original row")
        for k in ("FNO_FN",A,B,R1,R2):
            if type(r.get(k)) is not int or r[k]<0:
                raise ValueError("Source counts corrupted")
        if r["FNO_FN"]!=r[A]+r[B] or r[B]!=r[R1]+r[R2]:
            raise ValueError("FN event classification does not reconcile")
        for b in range(4):
            if (r[f"event_margin_bin{b}_FNO_missed"] !=
                r[f"event_margin_bin{b}_FNO_FN_below"]+r[f"event_margin_bin{b}_FNO_FN_run_break"]):
                raise ValueError("P95 margin partition does not reconcile")
        records[key]=r
    if len(records)!=600:raise ValueError("Incomplete original 600 lead source")
    return records

def audit(raw,reps=REPS,seed=BOOT_SEED):
    if not 100<=reps<=100000 or type(seed) is not int:
        raise ValueError("Bootstrap policy invalid")
    rows=verify(raw)
    per_arm=[];per_lead=[];per_margin=[]
    for gi,g in enumerate(GCMS):
        # identical calendar-year draw across 6 model configurations
        ids=np.random.default_rng(seed+gi).integers(0,10,size=(reps,10))
        for s in SEEDS:
            for e in EPOCHS:
                years=[]
                for year in YEARS:
                    data=[rows[(g,s,e,year,lead)] for lead in LEADS]
                    years.append({k:sum(z[k] for z in data) for k in ("FNO_FN",A,B,R1,R2)})
                sums={k:sum(z[k] for z in years) for k in years[0]}
                fn=sums["FNO_FN"]
                if not fn:raise ValueError("No source FNO event FNs")
                vectors={k:np.asarray([y[k] for y in years],dtype=np.int64) for k in sums}
                boot_den=vectors["FNO_FN"][ids].sum(axis=1)
                if np.any(boot_den==0):raise ValueError("Undefined whole-year FN resample")
                boot_b=vectors[B][ids].sum(axis=1)/boot_den
                low,high=np.quantile(boot_b,[.025,.975])
                per_arm.append({"GCM":g,"seed":s,"epochs":e,
                    "source_original_FNO_FN":fn,
                    "local_at_or_below_P95_FNs":sums[A],
                    "same_day_above_P95_run_break_FNs":sums[B],
                    "one_day_run_FNs":sums[R1],"two_day_run_FNs":sums[R2],
                    "local_below_share_of_FNs":sums[A]/fn,
                    "run_break_share_of_FNs":sums[B]/fn,
                    "run_break_yearpaired_CI_low":float(low),
                    "run_break_yearpaired_CI_high":float(high),
                    "one_day_share_of_run_break":sums[R1]/sums[B] if sums[B] else None})
                for lead in LEADS:
                    group=[rows[(g,s,e,year,lead)] for year in YEARS]
                    nfn=sum(z["FNO_FN"] for z in group)
                    nb=sum(z[B] for z in group)
                    per_lead.append({"GCM":g,"seed":s,"epochs":e,"lead":lead,
                      "FNO_FN":nfn,"local_below_FNs":sum(z[A] for z in group),
                      "run_break_FNs":nb,
                      "run_break_share_of_FNs":nb/nfn if nfn else None})
                for bin_idx in range(4):
                    group=[rows[(g,s,e,y,l)] for y in YEARS for l in LEADS]
                    fno_miss=sum(z[f"event_margin_bin{bin_idx}_FNO_missed"] for z in group)
                    below=sum(z[f"event_margin_bin{bin_idx}_FNO_FN_below"] for z in group)
                    br=sum(z[f"event_margin_bin{bin_idx}_FNO_FN_run_break"] for z in group)
                    if fno_miss!=below+br:raise ValueError("Aggregated margin mismatch")
                    per_margin.append({"GCM":g,"seed":s,"epochs":e,
                        "margin_bin":bin_idx,
                        "margin_K":("[0,0.5)","[0.5,1)","[1,2)","[2,+inf)")[bin_idx],
                        "FNO_missed_event_days":fno_miss,
                        "local_at_or_below_P95_FNs":below,"run_break_FNs":br,
                        "run_break_share_of_FNs":br/fno_miss if fno_miss else None})
    if len(per_arm)!=12 or len(per_lead)!=60 or len(per_margin)!=48:
        raise ValueError("Source model arms incomplete")
    return {"status":STATUS,"source_original_v646_SHA256":hashlib.sha256(raw).hexdigest(),
       "original_600_count_rows_replayed":True,"bootstrap_reps":reps,
       "year_resample_indices_matched_within_GCM_across_models":True,
       "no_1970s_or_SSP_TAS_read":True,"no_model_inference":True,
       "not_blind_Historical_2005_2014":True,
       "no_causal_smoothing_claim":True,
       "per_arm":per_arm,"per_lead":per_lead,"per_margin":per_margin}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v646",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    a=p.parse_args()
    d=audit(a.v646.read_bytes())
    if a.output_dir.exists():raise FileExistsError("Refuse result overwrite")
    a.output_dir.mkdir(parents=True)
    (a.output_dir/"v646_authenticated_FN_partition_summary.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    for filename,key in (("S12_12arm_FN_decomposition.csv","per_arm"),
                         ("S13_60armlead_FN_decomposition.csv","per_lead"),
                         ("S14_48armmargin_FN_decomposition.csv","per_margin")):
        x=d[key]
        with (a.output_dir/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(x[0]));w.writeheader();w.writerows(x)
    print(d["status"],d["source_original_v646_SHA256"])
    for g in GCMS:
        q=[x for x in d["per_arm"] if x["GCM"]==g]
        print("GCM",g,"run_break_FN_share_range",min(x["run_break_share_of_FNs"] for x in q),max(x["run_break_share_of_FNs"] for x in q))
        for x in q:
            print("ARM",g,x["seed"],x["epochs"],"FN",x["source_original_FNO_FN"],
               "local",x["local_at_or_below_P95_FNs"],"run_break",x["same_day_above_P95_run_break_FNs"],
               "run_break_share",x["run_break_share_of_FNs"],
               "CI",x["run_break_yearpaired_CI_low"],x["run_break_yearpaired_CI_high"])
if __name__=="__main__":main()
