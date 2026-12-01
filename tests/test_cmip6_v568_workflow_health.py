"""Synthetic GitHub Actions snapshots only, never evidence of a real run."""
from scripts.report_cmip6_v568_workflow_health import summarize, WORKFLOWS

def test_no_runs_must_not_be_success():
    result=summarize({})
    assert len(result["workflows"])==7
    assert all(r["status"]=="NO_RUN_FOUND" for r in result["workflows"].values())
    assert result["all_source_exporters_success"] is False
    assert result["zero_offset_84row_verified"] is False

def test_only_three_exporter_successes_do_not_prove_84row_replay():
    snapshot={
        label:[{"databaseId":100+i,"status":"completed","conclusion":"success",
                "createdAt":"2026-11-30T01:00:00Z","url":"https://example.invalid"}]
        for i,label in enumerate(("AWI_daily_export","BCC_daily_export","CAMS_daily_export"))
    }
    result=summarize(snapshot)
    assert result["all_source_exporters_success"] is True
    assert result["zero_offset_84row_verified"] is False
    assert result["zero_offset_84row_workflow_success"] is False

def test_latest_failed_run_not_hidden_by_older_success():
    snapshot={"AWI_daily_export":[
        {"databaseId":10,"status":"completed","conclusion":"success",
         "createdAt":"2026-11-29T00:00:00Z"},
        {"databaseId":20,"status":"completed","conclusion":"failure",
         "createdAt":"2026-11-30T00:00:00Z"}]}
    result=summarize(snapshot)
    assert result["workflows"]["AWI_daily_export"]["run_id"]==20
    assert result["workflows"]["AWI_daily_export"]["conclusion"]=="failure"
    assert result["all_source_exporters_success"] is False

def test_query_failure_is_not_a_missing_run_or_a_success():
    result=summarize({
        "CAMS_daily_export":{
            "query_failed":True,
            "query_error":"GitHub API access denied",
            "runs":[],
        }
    })
    row=result["workflows"]["CAMS_daily_export"]
    assert row["status"]=="QUERY_FAILED"
    assert row["query_error"]=="GitHub API access denied"
    assert result["all_source_exporters_success"] is False
    assert result["zero_offset_84row_verified"] is False

def test_exploratory_sweep_is_tracked_but_never_implies_source_verification():
    result=summarize({
        "372row_fixed_offsets":[{
            "databaseId":568372,"status":"completed",
            "conclusion":"success","createdAt":"2026-11-30T10:00:00Z"
        }]
    })
    assert result["workflows"]["372row_fixed_offsets"]["run_id"]==568372
    assert result["all_source_exporters_success"] is False
    assert result["zero_offset_84row_verified"] is False

def test_query_failure_with_stale_cached_success_is_never_reported_as_healthy():
    latest={"databaseId":991,"status":"completed","conclusion":"success",
            "createdAt":"2026-11-30T01:00:00Z"}
    snapshot={label:[latest] for label in
              ("AWI_daily_export","BCC_daily_export","CAMS_daily_export")}
    snapshot["BCC_daily_export"]={
        "query_failed":True,"query_error":"permission denied",
        "runs":[latest],
    }
    result=summarize(snapshot)
    assert result["all_source_exporters_success"] is False
    assert result["workflows"]["BCC_daily_export"]["query_error"]=="permission denied"

def test_incomplete_exporter_run_is_not_success_even_with_success_conclusion():
    latest={"databaseId":992,"status":"in_progress","conclusion":"success",
            "createdAt":"2026-11-30T01:00:00Z"}
    snapshot={label:[latest] for label in
              ("AWI_daily_export","BCC_daily_export","CAMS_daily_export")}
    assert summarize(snapshot)["all_source_exporters_success"] is False
