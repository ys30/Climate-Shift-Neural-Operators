"""v6.45 read ONLY authenticated v6.44 600-row Historical lead results.

Produce arm-specific lead event/temperature and P95-margin diagnostics with
joint calendar-year paired bootstrap. Never treat six arms as independent GCMs.
No source TAS, model checkpoints or SSP targets are read.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np

STATUS="v645_ARCHIVED_600_HISTORICAL_LEAD_EVENT_MARGIN_YEARPAIRED_AUDIT"
SOURCE="v644_REAL_HISTORICAL_FIVE_LEAD_EVENT_MISS_THRESHOLD_MARGIN_NOT_BLIND"
GCMS=("CESM2","CNRM-CM6-1")
SEEDS=(11,23,37)
EPOCHS=(2,6)
YEARS=tuple(range(2005,2015))
LEADS=(1,2,3,4,5)
BINS=(0,1,2,3)
COUNT_KEYS=("TP","FP","FN","TN")
REPS=10000
RNG_SEED=20261209

def safe_rate(num,den):
    n=np.asarray(num,dtype=float);d=np.asarray(den,dtype=float)
    return np.divide(n,d,out=np.full(np.broadcast_shapes(n.shape,d.shape),np.nan),where=d>0)

def verify(raw):
    d=json.loads(raw)
    if (d.get("status")!=SOURCE or d.get("number_annual_lead_rows")!=600
        or len(d.get("rows",[]))!=600
        or d.get("per_year_lead_confusion_and_aggregate_RMSE_reproduce_v640") is not True
        or d.get("original_2005_2014_tas_chunk_sha256_verified") is not True
        or d.get("original_v639_checkpoint_sha256_verified") is not True
        or d.get("original_v617_train_only_P95_sha256_verified") is not True
        or d.get("original_1970s_assessment_TAS_chunks_read")!=0
        or d.get("future_SSP_TAS_chunks_read")!=0
        or d.get("prospective_SSP_generalization") is not False
        or d.get("no_model_retraining") is not True
        or d.get("event_miss_uses_qualified_3day_streak_not_single_P95_exceedance") is not True
        or d.get("no_cross_launch_event_stitching") is not True
        or d.get("validation_Historical_previously_inspected") is not True):
        raise ValueError("Original v6.44 source provenance or freeze gate failed")
    seen={};refs={}
    for row in d["rows"]:
        try:key=(row["GCM"],row["seed"],row["epochs"],row["year"],row["lead"])
        except KeyError as e:raise ValueError("Missing original key") from e
        if (key in seen or key[0] not in GCMS or key[1] not in SEEDS
            or key[2] not in EPOCHS or key[3] not in YEARS or key[4] not in LEADS):
            raise ValueError("Duplicate/unexpected Historical arm/year/lead")
        seen[key]=row
        n=row["n_units"];pos=row["truth_event_positive"]
        if type(n) is not int or type(pos) is not int or not 0<=pos<=n:
            raise ValueError("Invalid total/positive denominator")
        for model in ("FNO","Persistence"):
            c=[row[f"{model}_{k}"] for k in COUNT_KEYS]
            if any(type(x) is not int or x<0 for x in c) or sum(c)!=n or c[0]+c[2]!=pos:
                raise ValueError("Per-lead original confusion counts inconsistent")
            rmse=row[f"{model}_RMSE_K"]
            bias=row[f"{model}_bias_K"]
            if not np.isfinite(rmse) or rmse<0 or not np.isfinite(bias):
                raise ValueError("Nonfinite original temperature errors")
        total_bin=0
        for b in BINS:
            number=row[f"event_margin_bin{b}_positive"]
            fmiss=row[f"event_margin_bin{b}_FNO_missed"]
            pmiss=row[f"event_margin_bin{b}_Persistence_missed"]
            if (any(type(x) is not int or x<0 for x in (number,fmiss,pmiss))
                or fmiss>number or pmiss>number):
                raise ValueError("Invalid source margin bins")
            total_bin+=number
        if total_bin!=pos or sum(row[f"event_margin_bin{b}_FNO_missed"] for b in BINS)!=row["FNO_FN"]:
            raise ValueError("Original source P95 margin bins fail reconciliation")
        if sum(row[f"event_margin_bin{b}_Persistence_missed"] for b in BINS)!=row["Persistence_FN"]:
            raise ValueError("Persistence P95-margin misses fail reconciliation")
        ref_key=(row["GCM"],row["year"],row["lead"])
        reference=refs.setdefault(ref_key,(n,pos,tuple(row[f"Persistence_{k}"] for k in COUNT_KEYS),
                tuple(row[f"event_margin_bin{b}_positive"] for b in BINS),
                tuple(row[f"event_margin_bin{b}_Persistence_missed"] for b in BINS),
                row["Persistence_RMSE_K"],row["Persistence_bias_K"]))
        current=(n,pos,tuple(row[f"Persistence_{k}"] for k in COUNT_KEYS),
                 tuple(row[f"event_margin_bin{b}_positive"] for b in BINS),
                 tuple(row[f"event_margin_bin{b}_Persistence_missed"] for b in BINS),
                 row["Persistence_RMSE_K"],row["Persistence_bias_K"])
        if reference!=current:raise ValueError("Matched source target/Persistence changed among seed/epoch arms")
    expected={(g,s,e,y,l) for g in GCMS for s in SEEDS for e in EPOCHS for y in YEARS for l in LEADS}
    if set(seen)!=expected:raise ValueError("Incomplete source-locked 600 Historical lead rows")
    return seen

def analyze(raw,reps=REPS,seed=RNG_SEED):
    if type(seed) is not int or not 100<=reps<=100000:
        raise ValueError("Bootstrap configuration outside preregistered bounds")
    rows=verify(raw)
    lead_results=[];margin_results=[];annual_discordance=[]
    for gi,g in enumerate(GCMS):
        # All arms within each GCM receive identical whole-year resamples.
        ids=np.random.default_rng(seed+gi).integers(0,10,size=(reps,10))
        for s in SEEDS:
            for e in EPOCHS:
                for l in LEADS:
                    group=[rows[(g,s,e,y,l)] for y in YEARS]
                    arr={model:np.asarray([[r[f"{model}_{k}"] for k in COUNT_KEYS] for r in group],dtype=np.int64)
                         for model in ("FNO","Persistence")}
                    num=np.asarray([r["truth_event_positive"] for r in group],dtype=np.int64)
                    f_tp=arr["FNO"][:,0];p_tp=arr["Persistence"][:,0]
                    positive=int(num.sum())
                    point=float(100*(f_tp.sum()-p_tp.sum())/positive) if positive else None
                    res_den=num[ids].sum(axis=1)
                    delta=safe_rate(f_tp[ids].sum(axis=1)-p_tp[ids].sum(axis=1),res_den)*100
                    good=delta[np.isfinite(delta)]
                    if len(good)<0.9*reps:raise ValueError("Too many undefined bootstrap lead recalls")
                    ci=np.quantile(good,[.025,.975])
                    lead_results.append({
                       "GCM":g,"seed":s,"epochs":e,"lead":l,
                       "event_positive_units":positive,
                       "FNO_TP":int(f_tp.sum()),"Persistence_TP":int(p_tp.sum()),
                       "FNO_Recall_percent":None if not positive else float(100*f_tp.sum()/positive),
                       "Persistence_Recall_percent":None if not positive else float(100*p_tp.sum()/positive),
                       "Recall_difference_pp":point,
                       "year_paired_CI_lower_pp":float(ci[0]),"year_paired_CI_upper_pp":float(ci[1]),
                       "bootstrap_defined_replicates":len(good),
                       "years_with_FNO_lower_RMSE":sum(r["FNO_RMSE_K"]<r["Persistence_RMSE_K"] for r in group),
                       "years_with_FNO_lower_Recall":sum(
                           r["FNO_TP"]<r["Persistence_TP"] for r in group if r["truth_event_positive"]>0),
                       "FNO_mean_annual_RMSE_K":float(np.mean([r["FNO_RMSE_K"] for r in group])),
                       "Persistence_mean_annual_RMSE_K":float(np.mean([r["Persistence_RMSE_K"] for r in group])),
                       "FNO_mean_annual_bias_K":float(np.mean([r["FNO_bias_K"] for r in group])),
                       "Persistence_mean_annual_bias_K":float(np.mean([r["Persistence_bias_K"] for r in group]))})
                    for r in group:
                        annual_discordance.append({
                          "GCM":g,"seed":s,"epochs":e,"year":r["year"],"lead":l,
                          "FNO_lower_RMSE":bool(r["FNO_RMSE_K"]<r["Persistence_RMSE_K"]),
                          "FNO_lower_Recall":None if not r["truth_event_positive"] else bool(r["FNO_TP"]<r["Persistence_TP"]),
                          "FNO_minus_Persistence_RMSE_K":float(r["FNO_RMSE_K"]-r["Persistence_RMSE_K"]),
                          "FNO_minus_Persistence_Recall_pp":None if not r["truth_event_positive"] else
                              float(100*(r["FNO_TP"]-r["Persistence_TP"])/r["truth_event_positive"])})
                group=[rows[(g,s,e,y,l)] for y in YEARS for l in LEADS]
                for b in BINS:
                    pos=sum(r[f"event_margin_bin{b}_positive"] for r in group)
                    fmiss=sum(r[f"event_margin_bin{b}_FNO_missed"] for r in group)
                    pmiss=sum(r[f"event_margin_bin{b}_Persistence_missed"] for r in group)
                    margin_results.append({
                       "GCM":g,"seed":s,"epochs":e,"P95_margin_bin":b,
                       "P95_margin_K":("[0,0.5)","[0.5,1)","[1,2)","[2,inf)")[b],
                       "qualified_truth_event_day_cells":pos,
                       "FNO_missed_event_day_cells":fmiss,
                       "Persistence_missed_event_day_cells":pmiss,
                       "FNO_miss_fraction":None if pos==0 else fmiss/pos,
                       "Persistence_miss_fraction":None if pos==0 else pmiss/pos})
    if len(lead_results)!=60 or len(margin_results)!=48 or len(annual_discordance)!=600:
        raise ValueError("Missing one or more original lead/margin records")
    return {"status":STATUS,"source_original_v644_JSON_SHA256":hashlib.sha256(raw).hexdigest(),
       "source_full_600_rows_reverified":True,
       "bootstrap_reps":reps,"bootstrap_first_seed":seed,
       "bootstrap_unit":"10 matched whole calendar years independently per source GCM",
       "year_blocks_shared_across_all_seed_epoch_leads_within_GCM":True,
       "undefined_lead_event_rate_bootstrap_replicates_excluded":True,
       "confidence_intervals_descriptive_no_year_serial_correction":True,
       "source_Historical_2005_2014_not_blind":True,
       "six_seed_epoch_arms_not_independent_climate_models":True,
       "event_miss_not_necessarily_single_day_threshold_failure":True,
       "no_1970s_TAS_read":True,"future_SSP_TAS_chunks_read":0,
       "new_inference":False,"new_training":False,"causal_mechanism_established":False,
       "lead_by_arm":lead_results,"margin_by_arm":margin_results,
       "annual_lead_discordance":annual_discordance}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v644",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    args=p.parse_args()
    d=analyze(args.v644.read_bytes())
    if args.output_dir.exists():raise FileExistsError("Original analysis cannot be overwritten")
    args.output_dir.mkdir(parents=True)
    (args.output_dir/"v645_original_600row_lead_event_margin_audit.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    for filename,key in (("S9_12arm_5lead_event_recall_yearpaired_CI.csv","lead_by_arm"),
                         ("S10_12arm_P95_margin_miss_rates.csv","margin_by_arm"),
                         ("S11_600_source_annual_lead_RMSE_Recall_discordance.csv","annual_lead_discordance")):
        x=d[key]
        with (args.output_dir/filename).open("w",newline="") as f:
            w=csv.DictWriter(f,fieldnames=list(x[0]))
            w.writeheader();w.writerows(x)
    print(d["status"],d["source_original_v644_JSON_SHA256"])
    for g in GCMS:
        for l in LEADS:
            q=[x for x in d["lead_by_arm"] if x["GCM"]==g and x["lead"]==l]
            print("LEAD",g,l,"all_arms_negative",all(x["Recall_difference_pp"] is not None and x["Recall_difference_pp"]<0 for x in q),
                  "range_pp",min(x["Recall_difference_pp"] for x in q),max(x["Recall_difference_pp"] for x in q),
                  "all_CI_upper_negative",all(x["year_paired_CI_upper_pp"]<0 for x in q))
    for g in GCMS:
        for b in BINS:
            q=[x for x in d["margin_by_arm"] if x["GCM"]==g and x["P95_margin_bin"]==b]
            print("MARGIN",g,b,"FNO_miss_fraction_range",
                  min(x["FNO_miss_fraction"] for x in q if x["FNO_miss_fraction"] is not None),
                  max(x["FNO_miss_fraction"] for x in q if x["FNO_miss_fraction"] is not None))
if __name__=="__main__":main()
