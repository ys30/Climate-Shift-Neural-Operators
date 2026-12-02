"""E1 v5.68 reproducible direct-native figures; 81/84 original equivalence NOT PASS."""
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

G=("AWI","BCC","CAMS")
W=(1,4)
O=(-1.0,-0.5,0.0,0.5,1.0)
COLORS={"AWI":"#2878B5","BCC":"#D38B34","CAMS":"#239A78"}

def load(path):
    with Path(path).open(newline="") as file:
        return list(csv.DictReader(file))

def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def render(raw_csv,means_csv,outdir):
    raw=load(raw_csv)
    means=load(means_csv)
    if len(raw)!=372 or len(means)!=30:
        raise ValueError("Require exact CI-reproduced 372 source rows and 30 means")
    # Explicitly guard the complete source cohort, not just row counts and
    # arithmetic averages. In particular, no synthetic or different export
    # may silently be relabeled as the pinned successful CI experiment.
    exporter_runs={"AWI":46744129282,"BCC":46737630758,
                   "CAMS":46744129159}
    observed=set()
    for row in raw:
        g=row["gcm"]
        if g not in exporter_runs or int(row["source_run_id"])!=exporter_runs[g]:
            raise ValueError("Source exporter run provenance differs from pinned CI data")
        y,ssp=int(row["year"]),row["scenario"]
        if y not in (2040,2050) or ssp not in ("ssp245","ssp585"):
            raise ValueError("Unexpected native GCM year/SSP condition")
        model=row["model"]
        o=float(row["offset_K"])
        if model=="persistence":
            if o!=0 or row["historical_multiplier"] not in ("","None") or row["seed"] not in ("","None"):
                raise ValueError("Invalid persistence baseline provenance")
            weight=None
            seed=None
        elif model=="fno":
            weight=int(row["historical_multiplier"])
            seed=int(row["seed"])
            if weight not in W or seed not in (11,22,33) or o not in O:
                raise ValueError("Invalid frozen FNO arm/seed/offset")
        else:
            raise ValueError("Unknown frozen original source model")
        for field in ("recall","fpr"):
            value=float(row[field])
            if not np.isfinite(value) or not 0<=value<=1:
                raise ValueError("Invalid event-day detection rate")
        observed.add((g,y,ssp,model,weight,seed,o))
    expected_raw={
        (g,y,ssp,"persistence",None,None,0.0)
        for g in G for y in (2040,2050) for ssp in ("ssp245","ssp585")
    }
    expected_raw.update(
        (g,y,ssp,"fno",w,seed,o)
        for g in G for y in (2040,2050) for ssp in ("ssp245","ssp585")
        for w in W for seed in (11,22,33) for o in O
    )
    if observed!=expected_raw:
        raise ValueError("Missing or duplicated original GCM/condition/seed/offset identity")
    if len({(r["gcm"],r["year"],r["scenario"],r["model"],
             r["historical_multiplier"],r["seed"],r["offset_K"]) for r in raw})!=372:
        raise ValueError("Duplicated native original seed or offset")
    expected={(g,w,o) for g in G for w in W for o in O}
    if {(r["gcm"],int(r["weight"]),float(r["offset_kelvin"])) for r in means}!=expected:
        raise ValueError("Incomplete GCM × weight × fixed-offset grid")
    d={}
    for row in means:
        g,w,o=row["gcm"],int(row["weight"]),float(row["offset_kelvin"])
        source=[r for r in raw if r["gcm"]==g and r["model"]=="fno"
                and int(r["historical_multiplier"])==w and float(r["offset_K"])==o]
        if len(source)!=12 or int(row["repeated_rows"])!=12:
            raise ValueError("Expected four correlated conditions × three seeds")
        for field,key in (("recall","mean_recall"),("fpr","mean_FPR")):
            if not np.isclose(np.mean([float(r[field]) for r in source]),
                              float(row[key]),atol=1e-12,rtol=0):
                raise ValueError("Means differ from source 372-row CSV")
        d[(g,w,o)]=row
    out=Path(outdir)
    if out.exists() and any(out.iterdir()):
        raise FileExistsError("Refuse to overwrite existing publication figures")
    out.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({"font.size":10,"axes.titlesize":12})
    def save(fig,name):
        fig.savefig(out/(name+".png"),dpi=220,bbox_inches="tight")
        fig.savefig(out/(name+".svg"),bbox_inches="tight")
        plt.close(fig)
    fig,ax=plt.subplots(figsize=(9,6.3))
    for g in G:
        for w in W:
            rows=[d[(g,w,o)] for o in O]
            xx=[100*float(r["mean_FPR"]) for r in rows]
            yy=[100*float(r["mean_recall"]) for r in rows]
            ax.plot(xx,yy,"o-" if w==4 else "s--",color=COLORS[g],
                    lw=2 if w==4 else 1.5,ms=5,label=f"{g} · FNO {w}×")
            ax.scatter(xx[2],yy[2],s=110,facecolors="none",
                       edgecolors=COLORS[g],linewidth=1.7,zorder=4)
    ax.set(xlabel="False-positive rate: FP/(FP+TN) (%)",
           ylabel="Three-day event-day Recall (%)",
           title="Direct-native FNO event detection vs false-alarm cost",
           ylim=(0,101),xlim=(0,None))
    ax.grid(alpha=.18)
    ax.legend(frameon=False,ncol=2,fontsize=8,loc="lower right")
    fig.text(.08,.01,"Three independent GCMs; conditions and seeds correlated. Fixed offsets, no calibration.\n"
             "Exploratory direct-native forecasts; original v5.65 equivalence remains FAILED (81/84).",
             fontsize=8)
    fig.tight_layout(rect=(0,.065,1,1))
    save(fig,"fig_v568_direct_native_Recall_FPR_fixed_offsets")
    fig,ax=plt.subplots(figsize=(9,6.2))
    for g in G:
        xx=[];yy=[]
        for offset in O:
            one,four=d[(g,1,offset)],d[(g,4,offset)]
            xx.append(100*(float(four["mean_FPR"])-float(one["mean_FPR"])))
            yy.append(100*(float(four["mean_recall"])-float(one["mean_recall"])))
        ax.plot(xx,yy,"o-",color=COLORS[g],label=g,lw=1.7,ms=6)
        ax.scatter(xx[2],yy[2],color=COLORS[g],marker="*",s=150,
                   edgecolors="black",linewidth=.4,zorder=4)
        for offset,x,y in zip(O,xx,yy):
            ax.annotate(f"{offset:+g} K",(x,y),xytext=(5,4),
                        textcoords="offset points",fontsize=8)
    ax.axhline(0,color="gray",lw=.8)
    ax.axvline(0,color="gray",lw=.8)
    ax.set(xlabel="FNO 4× minus 1× false-positive rate (percentage points)",
           ylabel="FNO 4× minus 1× Recall (percentage points)",
           title="Benefit–cost of high-tail weighting across fixed offsets")
    ax.grid(alpha=.18)
    ax.legend(frameon=False)
    fig.text(.08,.01,"Stars indicate 0 K. Connected offsets are NOT independent replicates.\n"
             "Exploratory direct-native; strict original-source equivalence FAILED (81/84).",fontsize=8)
    fig.tight_layout(rect=(0,.065,1,1))
    save(fig,"fig_v568_direct_native_4x_minus_1x_Recall_FPR_cost")
    manifest={"status":"DIRECT_NATIVE_EXPLORATORY_FIGURES_NOT_ORIGINAL_EQUIVALENT",
              "source_run_id":46774366850,"source_artifact_id":15555207262,
              "raw_csv_sha256":sha(raw_csv),"means_csv_sha256":sha(means_csv),
              "raw_rows":372,"mean_rows":30,"independent_GCM_count":3,
              "strict_original_equivalence_pass":False,"matched_original_rows":81,
              "historical_calibration_performed":False,
              "future_offset_optimization_performed":False}
    (out/"figures_manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    (out/"figure_captions.md").write_text(
       "Figure 1. Prespecified fixed forecast TAS perturbations (-1 to +1 K) "
       "trace descriptive event-day Recall-FPR operating points for frozen FNO 1× and 4× "
       "across three independent CMIP6 GCM members. Open circles denote 0 K. "
       "Means pool correlated conditions and seeds; no inferential uncertainty. "
       "Figure 2. Within-GCM 4× minus 1× Recall gains versus FPR increases, "
       "with stars marking 0 K. Original v5.65 source equivalence remains "
       "FAILED (81/84), so both figures are exploratory direct-native results "
       "and not Historical threshold calibration.\n")
    return manifest

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--raw-csv",required=True)
    parser.add_argument("--means-csv",required=True)
    parser.add_argument("--output-dir",required=True)
    args=parser.parse_args()
    print(json.dumps(render(args.raw_csv,args.means_csv,args.output_dir),indent=2))
