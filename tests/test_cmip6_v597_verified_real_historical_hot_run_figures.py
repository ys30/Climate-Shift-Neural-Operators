"""v5.97 require all original model/seed run bins before manuscript figures."""
import csv,json
import pytest
from scripts.render_cmip6_v597_verified_real_historical_hot_run_figures import read_and_verify,rows_for_plot,CLASS,METHODS,GCM

def sample(tmp_path):
    root=tmp_path/"original"
    root.mkdir()
    (root/"v596_original_hot_run_failure_taxonomy_manifest.json").write_text(json.dumps({
        "status":"v596_REAL_HISTORICAL_HOT_RUN_FAILURE_TAXONOMY_ORIGINAL_FROZEN",
        "source_actual_GCM_count":3,
        "original_7record_missed_and_retained_run_rates_replayed":True,
        "classification_exclusive":True,"new_model_fitted":False,
        "new_threshold_selected":False,"future_SSP_data_opened":False
    }))
    rows=[]
    for g in GCM:
        for model in METHODS:
            for seed in (("",) if model==METHODS[0] else ("11","22","33")):
                for i,cat in enumerate(CLASS):
                    rows.append({
                        "GCM":g,"model":model,"seed":seed,"category":cat,
                        "fraction_of_original_true_runs":0.25,
                        "fraction_no_interior_hot_days":0.5,
                        "fraction_interior_3day_retained":0.25
                    })
    path=root/"v596_84_original_hot_run_failure_category_records.csv"
    with path.open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader();writer.writerows(rows)
    return root,path

def test_model_seed_partition_and_paper_rows(tmp_path):
    root,_=sample(tmp_path)
    data,_,_,_=read_and_verify(root)
    assert len(data)==21
    rows=rows_for_plot(data)
    assert len(rows)==9
    assert all(abs(sum(row[c] for c in CLASS)-100)<1e-8 for row in rows)
    assert all(row["fully_omitted_original_run_pct"]==50 for row in rows)

def test_missing_original_seed_is_rejected(tmp_path):
    root,file=sample(tmp_path)
    rows=list(csv.DictReader(file.open()))
    rows.pop()
    with file.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]))
        w.writeheader();w.writerows(rows)
    with pytest.raises(ValueError,match="84"):
        read_and_verify(root)

def test_failed_original_CI_provenance_is_rejected(tmp_path):
    root,_=sample(tmp_path)
    path=root/"v596_original_hot_run_failure_taxonomy_manifest.json"
    m=json.loads(path.read_text())
    m["original_7record_missed_and_retained_run_rates_replayed"]=False
    path.write_text(json.dumps(m))
    with pytest.raises(ValueError,match="provenance"):
        read_and_verify(root)
