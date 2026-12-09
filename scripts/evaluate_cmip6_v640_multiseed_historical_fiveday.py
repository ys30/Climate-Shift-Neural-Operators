"""v6.40 real Historical v6.39 twelve-arm five-day event evaluation.

The 2005–2014 Historical years were previously inspected and are exploratory,
not blind; no 1970s or future SSP data are accessed. Never tune on this cohort.
"""
from __future__ import annotations
import argparse,hashlib,json,csv
from pathlib import Path
import numpy as np
from scripts.train_cmip6_v612_new_gcm_historical_coarse_fno_smoke import (
    refuse_future_and_verify,get_verified_summer,downsample_fields,
    WIDTH,MODES,DEPTH,GRID_TARGETS
)
from scripts.train_cmip6_v639_historical_multiseed_budget import (
    STATUS as V639_STATUS,fixed_plan
)
from scripts.train_cmip6_v613_full_historical_jja_fixed_coarse_fno import VALID_YEARS
from scripts.audit_cmip6_v607_historical_three_day_alignment_pilot import GCMS
from scripts.evaluate_cmip6_v619_frozen_Historical_fixed_offset_event_sensitivity import (
    per_year_event_scores,build_five_day_trajectories
)

STATUS="v640_NEW_MULTISEED_2005_2014_HISTORICAL_FIVEDAY_RECALL_EXPLORATORY_NOT_BLIND"
P95_STATUS="v617_TWO_GCM_FROZEN_HISTORICAL_JJA_MONTHLY_TRAIN_P95_FIVEDAY_EVENT_RUNS_NOT_BLIND"

def validate_manifest(m,chunk_source):
    if (m.get("status")!=V639_STATUS or m.get("new_training_arms")!=12
        or m.get("GCMs")!=list(GCMS) or m.get("seeds")!=[11,23,37]
        or m.get("epoch_budgets")!=[2,6]
        or len(m.get("results",[]))!=12
        or m.get("1970s_assessment_read") is not False
        or m.get("future_SSP_temperature_chunks_read")!=0
        or m.get("new_1970s_FNO_event_results") is not False
        or m.get("checkpoint_selection_based_on_validation") is not False
        or m.get("source_v611_SHA256")!=chunk_source):
        raise ValueError("Original v639 training evidence or no-future restrictions changed")
    expect={(g,s,e) for g in GCMS for s,e in fixed_plan()}
    got={(x["GCM"],x["seed"],x["epochs"]) for x in m["results"]}
    if len(got)!=12 or got!=expect:
        raise ValueError("Missing or duplicated GCM/seed/budget checkpoint")
    return m["results"]

def restore(g,rec,ckpt_dir):
    import torch
    from climate_shift.models import FNO2d
    p=Path(ckpt_dir)/rec["checkpoint"]
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest()!=rec["checkpoint_sha256"]:
        raise ValueError("Training arm checkpoint SHA mismatch")
    x=torch.load(p,map_location="cpu",weights_only=True)
    if (x.get("GCM")!=g or x.get("seed")!=rec["seed"]
        or x.get("epochs")!=rec["epochs"] or x.get("train_years")!=list(range(1980,2005))
        or x.get("validation_years")!=list(VALID_YEARS)
        or x.get("architecture")!={"width":WIDTH,"modes":MODES,"depth":DEPTH}
        or x.get("coarse_shape")!=list(GRID_TARGETS[g])
        or x.get("original_Historical_only") is not True
        or x.get("1970s_assessment_used_for_selection") is not False
        or x.get("future_SSP_targets_used") is not False):
        raise ValueError("Frozen v639 Historical checkpoint contract differs")
    model=FNO2d(in_channels=1,out_channels=1,width=WIDTH,
                 modes_y=MODES,modes_x=MODES,depth=DEPTH)
    model.load_state_dict(x["state_dict"],strict=True)
    model.eval()
    mean=float(x["train_only_mean_K"]);sd=float(x["train_only_std_K"])
    if not np.isfinite(mean) or not 1<sd<100:
        raise ValueError("Invalid train-only normalization")
    return model,mean,sd

def pooled_rates(counts):
    tp=sum(x["TP"] for x in counts);fp=sum(x["FP"] for x in counts)
    fn=sum(x["FN"] for x in counts);tn=sum(x["TN"] for x in counts)
    return {"TP":tp,"FP":fp,"FN":fn,"TN":tn,
            "Recall":tp/(tp+fn) if tp+fn else None,
            "Precision":tp/(tp+fp) if tp+fp else None,
            "FPR":fp/(fp+tn) if fp+tn else None}

def run(source_files,v617_file,v639_file,ckpt_dir,outdir):
    paths=[Path(p) for p in source_files]
    if len(paths)!=3:raise ValueError("Expected original v603/v604/v611")
    data=[json.loads(p.read_text()) for p in paths]
    source,times,original=refuse_future_and_verify(*data)
    sha611=hashlib.sha256(paths[2].read_bytes()).hexdigest()
    v639=json.loads(Path(v639_file).read_text())
    records=validate_manifest(v639,sha611)
    if any(v639.get("source_v"+n+"_SHA256")!=hashlib.sha256(paths[i].read_bytes()).hexdigest()
           for i,n in enumerate(("603","604","611"))):
        raise ValueError("v639 original source archive SHA chain differs")
    v617=json.loads(Path(v617_file).read_text())
    if (v617.get("status")!=P95_STATUS or v617.get("original_future_SSP_tas_chunks_read")!=0
        or len(v617.get("GCM_results",[]))!=2):
        raise ValueError("Original train-only P95 freeze source unverified")
    p95={x["GCM"]:x for x in v617["GCM_results"]}
    if set(p95)!=set(GCMS):raise ValueError("Missing original GCM thresholds")
    import torch
    torch.set_num_threads(2)
    result=[];annual=[]
    for g in GCMS:
        recs=[x for x in records if x["GCM"]==g]
        thresholds={}
        for m in (6,7,8):
            th=np.asarray(p95[g]["monthly_train_only_P95_K_by_coarse_cell"][str(m)],dtype=np.float64)
            if th.shape!=GRID_TARGETS[g] or hashlib.sha256(np.ascontiguousarray(th).tobytes()).hexdigest()!=p95[g]["monthly_train_only_P95_sha256"][str(m)]:
                raise ValueError("Frozen original train-only monthly P95 SHA differs")
            thresholds[m]=th
        models=[(x,*restore(g,x,ckpt_dir)) for x in recs]
        by_arm={(x["seed"],x["epochs"]):[] for x in recs}
        native_hashes={}
        for year in VALID_YEARS:
            native,ids=get_verified_summer(g,year,source[g],times[g]["experiments"]["historical"],original[(g,year)])
            native_hashes[str(year)]=ids
            coarse=downsample_fields(native,GRID_TARGETS[g])
            del native
            for record,model,center,scale in models:
                prediction,persist,truth=build_five_day_trajectories(model,coarse,center,scale)
                scores=per_year_event_scores(thresholds,prediction,persist,truth,offset=0.)
                key=(record["seed"],record["epochs"])
                by_arm[key].append(scores)
                annual.append({"GCM":g,"year":year,"seed":key[0],"epochs":key[1],
                  "checkpoint_sha256":record["checkpoint_sha256"],
                  "FNO":scores["FNO"],"Persistence":scores["Persistence"],
                  "truth_event_days":scores["observed_qualified_event_days"],
                  "denominator":int(prediction.size),
                  "five_day_mean_RMSE_FNO_K":float(np.sqrt(np.mean((prediction-truth).astype(np.float64)**2))),
                  "five_day_mean_RMSE_Persistence_K":float(np.sqrt(np.mean((persist-truth).astype(np.float64)**2)))})
                del prediction,persist,truth
            del coarse
        for r in recs:
            scores=by_arm[(r["seed"],r["epochs"])]
            f=pooled_rates([x["FNO"] for x in scores])
            p=pooled_rates([x["Persistence"] for x in scores])
            if f["Recall"] is None or p["Recall"] is None:
                raise ValueError("Undefined pooled event recall")
            result.append({"GCM":g,"seed":r["seed"],"epochs":r["epochs"],
              "checkpoint_sha256":r["checkpoint_sha256"],"FNO":f,"Persistence":p,
              "FNO_minus_Persistence_recall_pp":100*(f["Recall"]-p["Recall"]),
              "years_FNO_recall_higher":sum(x["FNO"]["recall"]>x["Persistence"]["recall"] for x in scores),
              "years_FNO_recall_lower":sum(x["FNO"]["recall"]<x["Persistence"]["recall"] for x in scores)})
        v639.setdefault("v640_validation_Historical_native_chunk_SHA256",{})[g]=native_hashes
    d={"status":STATUS,"predeclared_arms":12,"GCMs":list(GCMS),
       "years":list(VALID_YEARS),"original_v639_manifest_sha256":hashlib.sha256(Path(v639_file).read_bytes()).hexdigest(),
       "original_v617_P95_manifest_sha256":hashlib.sha256(Path(v617_file).read_bytes()).hexdigest(),
       "original_v611_archive_sha256":sha611,
       "source_per_year_Historical_chunk_SHA256":v639["v640_validation_Historical_native_chunk_SHA256"],
       "frozen_offset_K":0.,"source_original_train_only_monthly_P95_unchanged":True,
       "not_original_v626_1970s_assessment":True,
       "previously_inspected_validation_not_blind":True,
       "posthoc_seed_selection_performed":False,
       "1970s_assessment_temperature_chunks_read":0,"future_SSP_temperature_chunks_read":0,
       "prospective_SSP_validation_established":False,
       "arm_summaries":result,"annual_results":annual}
    out=Path(outdir)
    if out.exists():raise FileExistsError("Do not overwrite source-locked results")
    out.mkdir(parents=True)
    (out/"v640_new_12arm_Historical_2005_2014_five_day_FNO_event_metrics_NOT_BLIND.json").write_text(json.dumps(d,indent=2,allow_nan=False)+"\n")
    with (out/"v640_12arm_Historical_multiseed_five_day_event_summary.csv").open("w",newline="") as f:
        cols=("GCM","seed","epochs","FNO_Recall_percent","Persistence_Recall_percent","Recall_delta_pp",
              "FNO_FPR_percent","Persistence_FPR_percent","years_FNO_recall_lower")
        writer=csv.DictWriter(f,fieldnames=cols);writer.writeheader()
        for x in result:
            writer.writerow(dict(zip(cols,(x["GCM"],x["seed"],x["epochs"],
              100*x["FNO"]["Recall"],100*x["Persistence"]["Recall"],
              x["FNO_minus_Persistence_recall_pp"],100*x["FNO"]["FPR"],100*x["Persistence"]["FPR"],x["years_FNO_recall_lower"]))))
    return d

def main():
    p=argparse.ArgumentParser()
    for k in ("v603","v604","v611","v617","v639","checkpoint-dir","output-dir"):
        p.add_argument("--"+k,required=True)
    a=p.parse_args()
    d=run([a.v603,a.v604,a.v611],a.v617,a.v639,a.checkpoint_dir,a.output_dir)
    print(d["status"],len(d["arm_summaries"]),"arms",len(d["annual_results"]),"GCM-annual-arm rows")
if __name__=="__main__":main()
