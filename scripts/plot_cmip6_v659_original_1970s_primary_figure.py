"""v6.59 source-authenticated 1970s primary result Figure 1 (analysis only).

Consumes ONLY original v6.50 source-authenticated 1970s confusion-count JSON
from archived CI #48408505747; no model inference, temperature source opens,
data interpolation, SSP forecast or manuscript file writes.
"""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

STATUS="v659_PRIMARY_1970S_SOURCE_AUTHENTICATED_FIGURE_NOT_PROSPECTIVE"
EXPECTED={"CESM2":(3758400,36994,9847,14111,92310,107857),
          "CNRM-CM6-1":(2227200,25091,7307,10746,34598,54458)}

def checked_data(raw:bytes):
    d=json.loads(raw)
    if (d.get("status")!="v650_AUTHENTIC_ORIGINAL_1970s_PREDICTED_POSITIVES_SOURCE_COUNTS_NOT_BLIND"
        or d.get("source_original_statistical_bootstrap_replayed") is not True
        or d.get("future_SSP_TAS_chunks_read")!=0
        or d.get("new_training_or_inference") is not False):
        raise ValueError("Unverified or wrong original 1970s confusion source")
    rows=d["original_per_GCM_counts"]
    if len(rows)!=2:raise ValueError("Expected two original GCMs")
    result={}
    for r in rows:
        g=r["GCM"]
        if g not in EXPECTED or g in result:raise ValueError("Unexpected/duplicate GCM")
        actual=(r["original_scored_units"],r["original_truth_event_positive"],
                r["FNO_TP"],r["Persistence_TP"],r["FNO_FP"],r["Persistence_FP"])
        if actual!=EXPECTED[g]:
            raise ValueError("Primary source counts changed; refuse figure")
        for model in ("FNO","Persistence"):
            if r[model+"_predicted_positive"]!=r[model+"_TP"]+r[model+"_FP"]:
                raise ValueError("Predicted positive not reconstructed from TP/FP")
            if r[model+"_TP"]+r[model+"_FN"]!=r["original_truth_event_positive"]:
                raise ValueError("Wrong original event truth")
        result[g]=r
    return result,hashlib.sha256(raw).hexdigest()

def generate(raw:bytes,out:Path):
    data,sha=checked_data(raw)
    if out.exists():raise FileExistsError("Refuse figure overwrite")
    out.mkdir(parents=True)
    labels=["CESM2","CNRM-CM6-1"]
    fig,axs=plt.subplots(1,2,figsize=(10.8,4.3),layout="constrained")
    metricnames=["Recall","False-positive rate","Precision"]
    for i,metric in enumerate(metricnames):
        ax=axs[0] if metric=="Recall" else axs[1]
        for j,g in enumerate(labels):
            row=data[g]
            if metric=="Recall":
                for k,model in enumerate(("FNO","Persistence")):
                    ax.bar(j*3+k,100*row[model+"_TP"]/row["original_truth_event_positive"],
                           width=.82,label=model if j==0 else None)
            elif metric=="False-positive rate":
                for k,model in enumerate(("FNO","Persistence")):
                    z=row[model+"_FP"]+row[model+"_TN"]
                    ax.bar(j*3+k,100*row[model+"_FP"]/z,width=.82,
                           label=model if j==0 else None)
    for ax,title in zip(axs,("Qualified-event Recall (%)","False-positive rate (%)")):
        ax.set_title(title);ax.set_xticks([.5,3.5],labels);ax.grid(axis="y",alpha=.15)
        ax.set_axisbelow(True)
    axs[0].legend(frameon=False)
    fig.suptitle("Original 1970–1979 Historical — frozen 0 K FNO vs same-origin Persistence",fontsize=11)
    for ext in ("png","svg","pdf"):
        fig.savefig(out/("Fig1_original_1970s_primary_recall_FPR."+ext),dpi=320)
    plt.close(fig)
    manifest={
      "status":STATUS,"original_source_ci_run":48408505747,
      "original_v650_json_sha256":sha,"source_years":"1970–1979",
      "calibration_years":"1960–1969","training_years":"1980–2004",
      "metric":"TP/(TP+FN) Recall, FP/(FP+TN) FPR",
      "plot_claim":"only two frozen FNO and Persistence operating points, NOT exactly FPR matched",
      "labels":"overlapping forecast-day/lead/coarse-cell units, not independent episodes",
      "new_training_or_inference":False,"future_SSP_TAS_reads":0,
      "figure_files":{}}
    for ext in ("png","svg","pdf"):
        p=out/("Fig1_original_1970s_primary_recall_FPR."+ext)
        manifest["figure_files"][p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    (out/"v659_primary_Fig1_source_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print("PASS v6.59 original 1970s Figure 1, 2 GCMs and 0 K policy, no SSP")
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--v650-original",type=Path,required=True)
    p.add_argument("--output-dir",type=Path,required=True)
    x=p.parse_args()
    generate(x.v650_original.read_bytes(),x.output_dir)
if __name__=="__main__":main()
