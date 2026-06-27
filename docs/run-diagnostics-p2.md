# Run Diagnostics and Data Reliability 1.0 (Phase 2)

This document records the backend implementation scope for #1391 Phase 2: generating user-readable run diagnostic summaries based on the `trace_id` and provider run records from Phase 1, and providing copyable, desensitized troubleshooting text.

## Scope of This Round

- Add `RunDiagnosticSummary` aggregation logic to output overall status:
  - `normal`
  - `degraded`
  - `failed`
  - `unknown`
- The summary covers the following key stages/pipelines:
  - Real-time stock quotes
  - Daily data
  - News search
  - LLM
  - Notifications
  - History preservation
- Append optional `diagnostic_summary` to sync/async task results of `AnalysisService`.
- Add new diagnostic API for historical reports:

```http
GET /api/v1/history/{record_id}/diagnostics
```

`record_id` supports historical record primary key ID or `query_id`, returning diagnostic summary and `copy_text`.

## Copying Troubleshooting Information

`copy_text` is plain text oriented towards issues/troubleshooting, containing:

- `trace_id`
- `query_id`
- `stock_code`
- `trigger_source`
- Overall `data_status`
- Brief status of real-time quotes, daily data, news, LLMs, notifications, and history preservation
- Primary reason

Before generation, the run diagnostic desensitization rules will be reused to avoid outputting sensitive information such as tokens, API keys, Authorization, Cookies, webhook URLs, email passwords, and proxy credentials.

## Compatibility Boundaries

- This round does not add new configuration options, change data source priorities, or change fallback policies.
- This round does not alter any LLM/provider/Base URL/configuration migration semantics, but only adds diagnostic fields and query interfaces in historical snapshots.
- The API only appends optional fields and adds new read-only interfaces; older clients can ignore them.
- If old reports do not have `context_snapshot.diagnostics`, it returns `unknown` without raising errors.
- Notification diagnostics are recorded in the current task context; if there is no notification evidence when the historical report is saved, the notification result will show as unknown in the summary.
- Failure to generate diagnostic summaries must not affect report reading or the main analysis workflow.

### Structured Detection Alert Clarification

- The "model/provider/base URL compatibility risk" flagged by automated checks arises from: `src/agent/factory.py` adding **numeric safety fallbacks** (`_coerce_config_int`) for `agent_max_steps` and `agent_orchestrator_timeout_s`. Consequently, scanning might misidentify it as a configuration-sensitive path; this hit belongs to testing and routing protection triggers, rather than runtime configurations or compatibility semantic changes.
- When numerical configurations have invalid values, the system logs a `warning` in the `src.agent.factory` logs (example: `[AgentFactory] Invalid value for agent_max_steps...`) and falls back to default values; the logs are used to locate "parameters not taking effect" issues, independent of model/provider/base URL compatibility.
- This round confirms no silent migration/clearing/rewriting:
  - `src/core/pipeline.py` and `src/services/analysis_service.py` only append diagnostic records and do not modify any `litellm_model`, `agent_litellm_model`, `openai_base_url`, or channel `LLM_*` fields in `Config`.
  - `_coerce_config_int` in `src/agent/factory.py` only calculates `max_steps` and `timeout_seconds` when building execution parameters, and does not write back to the `config` object; the original values of `litellm_model`, `agent_litellm_model`, and `openai_base_url` are fully passed through the constructor chain.
  - This round does not trigger runtime cleanup, persistence writebacks, or migration flows for `Config`, so there is no risk of overwriting runtime configuration due to writing back.
- Regression verification: `tests/test_agent_pipeline.py::TestAgentConfig::test_build_agent_executor_does_not_mutate_llm_route_config` and `tests/test_agent_pipeline.py::TestAgentConfig::test_build_agent_executor_multi_arch_does_not_mutate_llm_route_config` explicitly assert that the aforementioned fields maintain their original values after `build_agent_executor`.
- Rollback path: To restore old behavior, remove commits related to this round; or remove `diag_*` fields from the deserialization chains of `context_snapshot`/`RunDiagnosticSummary`. The main pipeline and model/provider configurations require no extra migration or fixes.

## Recommended Verification

```bash
python -m pytest tests/test_run_diagnostics_p2.py tests/test_run_diagnostics_p1.py
python -m py_compile src/services/run_diagnostics.py src/services/history_service.py api/v1/endpoints/history.py api/v1/schemas/history.py
```
