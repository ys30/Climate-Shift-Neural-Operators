"""AWI 2040 SSP245 original-frozen 1/3/5 day FNO rollout pilot.

Source/model checkpoint parity: original source exporter #46744129282 and
original Historical-only training artifacts. This is ONE GCM and ONE case,
not three independent GCMs or the complete v5.69 paper experiment.
No teacher forcing: every step after forecast origin is model-predicted.
"""
from __future__ import annotations
import argparse,csv,hashlib,json
from pathlib import Path
import numpy as np
from scripts.evaluate_cmip6_v529_awi_2040_contiguous_holdout import verified_frozen
from scripts.evaluate_cmip6_v524_awi_contiguous_summer import predict
from scripts.analyze_cmip6_v569_multilead_persistence_reference import metrics

STATUS="v569_AWI_2040_SSP245_FNO_RECURSIVE_PILOT_ONLY_NOT_3GCM"

def hash_file(p):
    h=hashlib.sha256()
    with Path(p).open("rb") as f:
        for part in iter(lambda:f.read(1<<20),b""):
            h.update(part)
    return h.hexdigest()

def recursive_predict(frozen,weight,seed,origin,horizon):
    """Origin [87,1,26,27]. No reference after origin is read here."""
    if horizon not in (1,3,5) or origin.shape!=(87,1,26,27):
        raise ValueError("Require prespecified horizon and 87×1×26×27 origin")
    state=np.asarray(origin,dtype=np.float32).copy()
    for _ in range(horizon):
        state=predict(frozen,"fno",weight,seed,state)
        if state.shape!=(87,1,26,27) or not np.all(np.isfinite(state)):
            raise ValueError("Nonfinite or wrong-shape autoregressive FNO output")
    return state[:,0]

def run(historical,arm_dir,source_npz,output_dir):
    frozen=verified_frozen(historical,arm_dir)
    if len(frozen["models"])!=18 or len(frozen["checkpoint_sha256_by_arm"])!=18:
        raise ValueError("Frozen AWI original training checkpoints unverified")
    import torch
    torch.set_num_threads(1)
    with np.load(source_npz,allow_pickle=False) as z:
        x=np.asarray(z["persistence_TAS_K"])
        y=np.asarray(z["reference_TAS_K"])
        months=np.asarray(z["target_month"])
        lat=np.asarray(z["native_latitude_degrees"])
        p95=np.asarray(z["historical_monthly_p95_K"])
        if x.shape!=(91,26,27) or y.shape!=x.shape or p95.shape!=(12,26,27):
            raise ValueError("Original AWI native shape missing")
        if not np.array_equal(x[1:],y[:-1]):
            raise ValueError("Original AWI source lag identity broken")
        if not np.array_equal(months,np.array([6]*29+[7]*31+[8]*31)):
            raise ValueError("Original native target date sequence broken")
        original={}
        for w in (0,3): # original weights 0=>1×, 3=>4×
            for seed in (11,22,33):
                key=f"fno_weight_{w}_seed_{seed}_TAS_K"
                original[(w,seed)]=np.asarray(z[key]).copy()
    seq=np.concatenate((x[:1],y),axis=0) # June1..Aug31
    common_y=seq[5:]
    if len(common_y)!=87 or not np.array_equal(common_y,y[4:]):
        raise ValueError("Common 87 target-day alignment failed")
    target_months=months[4:]
    rows=[]
    for w in (0,3):
        for seed in (11,22,33):
            for horizon in (1,3,5):
                origin=seq[5-horizon:92-horizon,None]
                if origin.shape!=(87,1,26,27):
                    raise ValueError("Model origin time shift changed")
                predicted=recursive_predict(frozen,w,seed,origin,horizon)
                original_diff=float("nan")
                near_equal_count=0
                if horizon==1:
                    archived=original[(w,seed)][4:]
                    if archived.shape!=predicted.shape:
                        raise ValueError("One-day original FNO source target shape mismatch")
                    difference=np.abs(predicted.astype(np.float64)-archived.astype(np.float64))
                    original_diff=float(np.max(difference))
                    near_equal_count=int(np.count_nonzero(difference<=1e-5))
                    # Protect original alignment without claiming exact floating-point
                    # equality of PyTorch cross-environment inference near P95.
                    if original_diff>1e-3:
                        raise ValueError(
                            "Original one-step frozen model output not reproduced "
                            "within 1mK; do not publish recursive pilot as valid.")
                m=metrics(predicted,common_y,p95,target_months,lat)
                rows.append({
                    "gcm":"AWI","year":2040,"scenario":"ssp245",
                    "weight_label":"1x" if w==0 else "4x",
                    "original_weight_id":w,"seed":seed,
                    "lead_days":horizon,"common_target_days":87,
                    "model_type":"FNO2d-original-frozen-autoregressive",
                    "teacher_forcing_after_origin":False,
                    "fno_one_day_max_abs_difference_to_archived_K":
                        original_diff if horizon==1 else "",
                    "fno_one_day_gridcells_within_1e5_K":
                        near_equal_count if horizon==1 else "",
                    **m
                })
    if len(rows)!=18 or len([r for r in rows if r["lead_days"]==1])!=6:
        raise ValueError("Original AWI pilot 18 rows incomplete")
    dest=Path(output_dir)
    if dest.exists():raise FileExistsError("Source output cannot be overwritten")
    dest.mkdir(parents=True)
    with (dest/"awi_2040_ssp245_recursive_fno_1_3_5_leads.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    manifest={
        "status":STATUS,"independent_GCM_count":1,
        "year":2040,"scenario":"ssp245",
        "source_exporter_run_id":46744129282,
        "source_native_npz_sha256":hash_file(source_npz),
        "historical_source_sha256":hash_file(historical),
        "historical_checkpoint_shas":{str(k):v for k,v in frozen["checkpoint_sha256_by_arm"].items()},
        "same_target_days_all_horizons":87,
        "horizons_days":[1,3,5],"fno_original_model_arms":6,
        "source_rows":18,"one_day_source_replay_checks":6,
        "autoregressive_no_teacher_forcing":True,
        "original_84row_exact_source_replay_pass":False,
        "source_original_equivalent_count":81,
        "calibration_performed":False,"retrained":False,
        "three_GCM_multilead_FNO_completed":False,
        "interpretation":"One source (AWI 2040 SSP245), one source member. Provisional pilot only."
    }
    (dest/"awi_recursive_fno_pilot_provenance.json").write_text(json.dumps(manifest,indent=2,allow_nan=False)+"\n")
    return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser()
    for arg in ("historical","arm-dir","source-npz","output-dir"):
        p.add_argument("--"+arg,required=True)
    a=p.parse_args()
    print(json.dumps(run(a.historical,a.arm_dir,a.source_npz,a.output_dir),indent=2))
