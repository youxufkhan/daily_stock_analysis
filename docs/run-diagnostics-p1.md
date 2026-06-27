# Run Diagnostics and Data Reliability 1.0 (Phase 1)

This document records the minimum runtime implementation scope for #1391 Phase 1: unifying `trace_id` and logging structured provider attempts for the first batch of critical data pipelines.

## Scope of This Round

- When creating API / Web asynchronous tasks, `TaskInfo` uses `task_id` as the default `trace_id`.
- The `trace_id` field is appended to task lists, task statuses, and SSE events; legacy clients can ignore this field.
- Synchronous analysis uses the current `query_id` as the default `trace_id`.
- The pipeline runtime establishes a lightweight diagnostic context that runs through daily data preparation and single-stock analysis.
- `data_provider/base.py` logs `ProviderRun` style events for the following pipelines:
  - `daily_data`
  - `realtime_quote`
- Diagnostic logs are written to the in-memory context and saved with the analysis `context_snapshot.diagnostics`; compatibility is maintained when older history records lack this field.

## `ProviderRun` Fields

The first version keeps the fields minimal:

- `trace_id`
- `data_type`
- `provider`
- `operation`
- `success`
- `latency_ms`
- `error_type`
- `error_message_sanitized`
- `fallback_to`
- `record_count`
- `created_at`

Error summaries will undergo basic sanitization to avoid outputting tokens, API keys, Authorization headers, Cookies, webhook URLs containing sensitive parameters, etc.

## Stability Boundaries

- Diagnostic logging failures will only log warnings and will not affect primary analysis, data source fallback, or history persistence.
- This round introduces no new configuration items, does not change data source priorities, and does not alter fallback strategies.
- This round does not add new Web display components; `trace_id` and provider runs are first included in API/SSE/history snapshots to be reused for aggregation and display in subsequent Phases 2/3.

## Verification Suggestions

```bash
python -m pytest tests/test_run_diagnostics_p1.py tests/test_analysis_api_contract.py::AnalysisApiContractTestCase::test_get_analysis_status_normalizes_completed_queue_result_contract
python -m py_compile src/services/run_diagnostics.py src/services/task_queue.py src/services/analysis_service.py src/core/pipeline.py data_provider/base.py api/v1/schemas/analysis.py api/v1/endpoints/analysis.py
```
