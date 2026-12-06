"""v5.94 source-locked incremental effect of 1960s scalar correction.

Compare EXACT original frozen FNO4x seeds to the SAME seeds after the
1960s-fit single additive Kelvin bias. Matched 1970s summer-year bootstrap
is conditional exploratory uncertainty, NOT future SSP inference.
"""
from __future__ import annotations
import argparse,csv,json,hashlib
from pathlib import Path
import numpy as np
from scripts.sensitivity_cmip6_v593_three_gcm_leave_one_year_out import (
    verified_annual, GCM_CELLS, YEARS, SEEDS, metrics, MODELS
)

STATUS="v594_FROZEN_ORIGINAL_FNO_VS_FIT_ONLY_SCALAR_BIAS_1970S_PAIRED_EXPLORATORY"
METRICS=("RMSE_K","qualified_hot_event_recall","qualified_hot_event_FPR","qualified_hot_event_CSI")
RAW="FNO 4x original"
CORR="FNO 4x fit-only scalar offset"

def compare(original,iterations=2000,random_seed=59401):
    if not 100<=iterations<=100000:
        raise ValueError("Bootstrap iterations outside prespecified bounds")
    rng=np.random.default_rng(random_seed)
    contrasts=[]
    for gcm,cells in GCM_CELLS.items():
        raw=original[gcm][RAW]
        corrected=original[gcm][CORR]
        if len(raw)!=3 or len(corrected)!=3:
            raise ValueError("Exactly 3 matched original frozen FNO seed pairs required")
        point=np.mean([metrics(corrected[s],np.arange(10),cells)-
                       metrics(raw[s],np.arange(10),cells)
                       for s in range(3)],axis=0)
        draws=np.zeros((iterations,4),dtype=float)
        for n in range(iterations):
            # Identical ten-year index set for each original frozen model seed;
            # never treat pixels, days, or correlated seed estimates as independent draws.
            ids=rng.integers(0,10,size=10)
            draws[n]=np.mean([
                metrics(corrected[s],ids,cells)-metrics(raw[s],ids,cells)
                for s in range(3)
            ],axis=0)
        for k,name in enumerate(METRICS):
            lo,hi=np.quantile(draws[:,k],[0.025,0.975])
            contrasts.append({
                "GCM":gcm,"contrast":"same frozen FNO seed, 1960s-fit corrected minus original",
                "metric":name,"point_delta":float(point[k]),
                "paired_year_95pct_lower":float(lo),
                "paired_year_95pct_upper":float(hi),
                "bootstrap_draws":iterations,
                "fixed_original_seed_count":3,
                "corrected_and_raw_original_forecast_seed_matched":True,
                "bias_parameter_refitted_from_1970s":False,
                "future_SSP_data_read":False,
                "population_significance_claimed":False,
            })
    if len(contrasts)!=12:
        raise ValueError("Require 3 GCM x 4 directly matched correction effects")
    return contrasts

def run(annual,manifest,outdir,iterations=2000):
    source=Path(annual);source_manifest=Path(manifest);output=Path(outdir)
    if output.exists():
        raise FileExistsError("Original v5.94 incremental-correction outputs must not be overwritten")
    originals=verified_annual(source,source_manifest)
    contrast=compare(originals,iterations)
    output.mkdir(parents=True)
    path=output/"v594_three_GCM_12_bias_correction_vs_original_FNO_paired_contrasts.csv"
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(contrast[0]))
        w.writeheader();w.writerows(contrast)
    proof={
        "status":STATUS,"GCM_count":3,"source_original_v592_annual_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
        "source_original_v592_manifest_sha256":hashlib.sha256(source_manifest.read_bytes()).hexdigest(),
        "original_years":list(YEARS),"1990s_or_future_fit_used":False,
        "bias_fit_only_years":[1960,1969],"original_prediction_holdout_years":[1970,1979],
        "original_FNO_training_years":[1980,2004],"original_checkpoint_selection_years":[2005,2014],
        "contrast_count":12,"bootstrap_draws":iterations,
        "paired_year_unit":"year within GCM, three fixed seed identities",
        "new_model_or_bias_fitted":False,"future_SSP_targets_opened":False,
        "prospective_climate_generalization_claimed":False,
        "statistical_population_pvalue_claimed":False,
        "contrast_csv_sha256":hashlib.sha256(path.read_bytes()).hexdigest(),
    }
    (output/"v594_fit_only_bias_incremental_contrast_manifest.json").write_text(
        json.dumps(proof,indent=2)+"\n")
    return proof

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--annual",required=True)
    p.add_argument("--manifest",required=True)
    p.add_argument("--output-dir",required=True)
    p.add_argument("--bootstrap-iterations",type=int,default=2000)
    a=p.parse_args()
    print(json.dumps(run(a.annual,a.manifest,a.output_dir,a.bootstrap_iterations),indent=2))
