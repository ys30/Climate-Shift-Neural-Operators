"""E1 v5.42 CAMS original-frozen native same-pixel hot TAS episodes.

Identical predeclared same-pixel overlap / greedy one-to-one definition used
by v5.40 AWI and v5.41 BCC. Archived native three-day event-DAY scores
are a gate, not interchangeable with new EVENT-episode scores.
"""
from __future__ import annotations
import argparse,json
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v518_cams_frozen_ssp import inspect_frozen,manifest_for_CAMS
from scripts.audit_cmip6_catalog import read_catalog,select_pairs
from scripts.evaluate_cmip6_v520_cams_contiguous_summer import real_future_91,fixed_prediction
from scripts.evaluate_cmip6_v536_cams_duration_sensitivity import gate
from scripts.evaluate_cmip6_v534_awi_duration_sensitivity import (
    event,check_match,summarize,YEARS,SSPS,SEEDS,WEIGHTS)
from scripts.evaluate_cmip6_v540_awi_episode_objects import diagnostic,segments,match_one_pixel

STATUS="v542_CAMS_2040_2050_frozen_native_same_pixel_episode_matching"

def analyze(frozen,manifest,reference_2040,reference_2050):
    if len(frozen.get("checkpoints",{}))!=18:
        raise ValueError("Require all 18 original CAMS Historical-only checkpoints before SSP reads")
    for year,ref in ((2040,reference_2040),(2050,reference_2050)):
        gate(ref,year,frozen)
    row=manifest_for_CAMS(manifest,frozen)
    import torch
    torch.set_num_threads(1)
    sha={f"{m}_weight{w}_seed{s}":v["sha256"]
         for (m,w,s),v in frozen["checkpoints"].items()}
    records=[]
    for year,ref in ((2040,reference_2040),(2050,reference_2050)):
        for scenario in SSPS:
            X,Y,months,metadata=real_future_91(row[scenario]["store"],scenario,frozen,year=year)
            if X.shape!=Y.shape or X.ndim!=4 or X.shape[0]!=91 or X.shape[1]!=1 or X.shape[2:]!=frozen["shape"]:
                raise ValueError("CAMS original native 91-day field shape changed")
            threshold=frozen["p95"];latitude=frozen["lat"]
            old=ref["scenarios"][scenario]
            baseline=event(X,Y,months,threshold,latitude,3)
            for k in ("event_day_recall","event_day_precision"):
                check_match(baseline[k],old["persistence"][k],
                    f"CAMS/{year}/{scenario}/Persistence/{k}")
            records.append({"year":year,"scenario":scenario,"model":"persistence",
                "historical_multiplier":None,"seed":None,
                "three_day_event_day_recall":baseline["event_day_recall"],
                "three_day_event_day_precision":baseline["event_day_precision"],
                **diagnostic(X,Y,months,threshold,latitude)})
            for weight in WEIGHTS:
                seeds=[];rec=[];pre=[]
                for seed in SEEDS:
                    forecast=fixed_prediction(frozen,"fno",weight,seed,X)
                    d=diagnostic(forecast,Y,months,threshold,latitude)
                    day=event(forecast,Y,months,threshold,latitude,3)
                    rec.append(day["event_day_recall"])
                    pre.append(day["event_day_precision"])
                    seeds.append({"year":year,"scenario":scenario,"model":"fno",
                       "historical_multiplier":1+weight,"seed":seed,
                       "three_day_event_day_recall":day["event_day_recall"],
                       "three_day_event_day_precision":day["event_day_precision"],**d})
                reference=old["models"]["fno"][str(weight)]
                check_match(summarize([{"value":v} for v in rec],"value"),
                    reference["event_day_recall"]["mean"],
                    f"CAMS/{year}/{scenario}/FNO/{weight}/Recall")
                check_match(summarize([{"value":v} for v in pre],"value"),
                    reference["event_day_precision"]["mean"],
                    f"CAMS/{year}/{scenario}/FNO/{weight}/Precision")
                records.extend(seeds)
    if len(records)!=28:
        raise ValueError("Require 4 CAMS SSP-year cells each with Persistence and 6 frozen FNO seeds")
    return {"status":STATUS,"source_model":"CAMS-CSM1-0",
       "independent_GCM_count":1,"years":[2040,2050],"scenarios":list(SSPS),
       "three_day_reference_reproduced":True,"ssp_fitted":False,
       "original_frozen_checkpoint_sha":sha,"original_frozen_checkpoint_count":18,
       "records":records,"limitations":[
           "CAMS single original native GCM member with correlated 2040/2050 and SSP pathways",
           "All forecast episode matching uses the identical v5.40 same-grid-cell >=1-day overlap and one-to-one greedy max-overlap protocol",
           "All 3-seed FNO predictions are distinct repeated trainings, not independent GCM ensemble members",
           "Only uncensored interior one-to-one matched episodes contribute to signed and absolute duration bias",
           "Window-edge event lengths are incomplete; all source-target series are 91 summer target days",
           "These are local same-pixel TAS exceedance episodes, not spatial heatwave objects or observed tasmax/human exposure",
           "No future SSP fit, checkpoint selection, P95 change, or prospective pre-registration",
           "Only three original independent GCMs after separate AWI/BCC/CAMS validation"]}

def main():
    p=argparse.ArgumentParser()
    for name in ("historical","metadata","arm-dir","reference-2040","reference-2050","output"):
        p.add_argument("--"+name,required=True)
    a=vars(p.parse_args());output=Path(a["output"])
    if output.exists():raise FileExistsError("Refuse to overwrite original CAMS event episode evidence")
    f=inspect_frozen(a["historical"],a["metadata"],a["arm_dir"])
    catalog,sha=read_catalog()
    manifest=select_pairs(catalog,sha,max_models=12)
    result=analyze(f,manifest,json.loads(Path(a["reference_2040"]).read_text()),
                   json.loads(Path(a["reference_2050"]).read_text()))
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(json.dumps({"status":STATUS,"episode_records":len(result["records"]),
        "all_original_three_day_event_day_metrics_reproduced":True,
        "independent_GCM_count":1},indent=2))
if __name__=="__main__":main()
