"""Offline reproducibility gates for v5.91 three-GCM real-source synthesis."""
import csv, json
import pytest
from scripts.synthesize_cmip6_v591_three_gcm_real_historical_holdouts import (
    GCM_CONFIG, MODELS, METRICS, run, validate_source,
)

def make_source(root):
    for gcm in ("AWI", "BCC", "CAMS"):
        folder = root / gcm.lower()
        folder.mkdir(parents=True)
        summary_file, detail_file, manifest_file = GCM_CONFIG[gcm]
        manifest = {
            "GCM": gcm,
            "historical_fit_years": [1960, 1969],
            "independent_Historical_holdout_years": [1970, 1979],
            "calibration_parameters_selected_without_1970s_truth": True,
            "validation_set_used_for_parameter_selection": False,
            "holdout_evaluated_once": True,
            "all_event_runs_scored_separately_by_year": True,
            "future_SSP_test_data_opened": False,
            "independent_future_SSP_generalization_established": False,
            "fitted_scalar_additive_bias_K_by_seed": {"11": 0.1, "22": -0.1, "33": 0.2},
        }
        (folder / manifest_file).write_text(json.dumps(manifest))
        rows = []
        for j, model in enumerate(MODELS):
            for seed in ([""] if j == 0 else ["11", "22", "33"]):
                row = {"GCM": gcm, "model": model, "seed": seed,
                       "heldout_Historical_years": 10}
                row.update({k: (3.0 - j * 0.1 if k.startswith("RMSE") else
                                0.1 + j * 0.02) for k in METRICS})
                rows.append(row)
        means = []
        for model in MODELS:
            group = [r for r in rows if r["model"] == model]
            rec = {"GCM": gcm, "model": model, "heldout_Historical_years": 10}
            rec.update({key: sum(row[key] for row in group) / len(group)
                        for key in METRICS})
            means.append(rec)
        for fname, records in ((summary_file, means), (detail_file, rows)):
            with (folder / fname).open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=list(records[0]))
                writer.writeheader()
                writer.writerows(records)

def test_three_sources_fully_verified_before_synthesis(tmp_path):
    root = tmp_path / "actual"
    make_source(root)
    output = tmp_path / "out"
    result = run(root, output)
    assert result["GCM_count"] == 3
    assert result["future_SSP_data_opened"] is False
    assert result["posthoc_GCM_significance_claimed"] is False
    with (output / "v591_1970s_three_GCM_9_methods.csv").open() as f:
        assert len(list(csv.DictReader(f))) == 9
    with pytest.raises(FileExistsError):
        run(root, output)

def test_fails_closed_on_rewritten_source_mean(tmp_path):
    root=tmp_path / "actual"
    make_source(root)
    file=root/"cams"/GCM_CONFIG["CAMS"][0]
    records=list(csv.DictReader(file.open()))
    records[1]["weighted_qualified_event_CSI"]="0.99"
    with file.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader();w.writerows(records)
    with pytest.raises(ValueError,match="does not match individual seeds"):
        validate_source("CAMS",root/"cams")

def test_fails_closed_on_holdout_tuning_flag(tmp_path):
    root=tmp_path/"actual"
    make_source(root)
    file=root/"awi"/GCM_CONFIG["AWI"][2]
    data=json.loads(file.read_text())
    data["validation_set_used_for_parameter_selection"]=True
    file.write_text(json.dumps(data))
    with pytest.raises(ValueError,match="contract failed"):
        run(root,tmp_path/"out")
