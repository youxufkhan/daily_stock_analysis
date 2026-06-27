# Run Diagnostics and Data Reliability 1.0 (Phase 3)

This document records the delivery scope of #1391 Phase 3: without adding new configurations, complete the visibility of run diagnostics and backfill historical troubleshooting information into the backend context snapshot, facilitating rapid localization of anomalies in self-deployed environments.

## Current Round Scope

- A default-collapsed "Run Diagnostics / Data Reliability" section is added to the historical report details; after #1523, the Web display title is adjusted to "Run Diagnostics / Run Status", while the historical stage title remains unchanged.
- The task panel displays default-collapsed trace information for active tasks, making it easy to link with backend logs, SSE, and historical report diagnostics.
- Historical reports fetch diagnostic summaries via a read-only interface:

```http
GET /api/v1/history/{record_id}/diagnostics
```

- If the synchronous analysis response already contains `diagnostic_summary`, the frontend can display it directly without making an extra request to the history interface.
- The diagnostics panel supports copying backend-generated, desensitized `copy_text` for issue or deployment troubleshooting.
- The analysis pipeline completes tasks/Provider/LLM/notification diagnostics to `context_snapshot.diagnostics` after saving the history, and the historical diagnostic interfaces aggregate them into user-readable summaries.
- The homepage run flow panel reuses the same RunFlowSnapshot contract to display active tasks, completed reports, and market reviews; active tasks append real-time event streams via optional incremental events from the task SSE, and refetch the snapshot after completion or disconnection to ensure final consistency.

## Run Flow Real-time Increments

Run flow increments do not add an independent SSE endpoint, but continue to reuse:

```http
GET /api/v1/analysis/tasks/stream
```

Compatible contract:

- The event type remains `task_progress`.
- The original task payload fields remain unchanged.
- When this progress update comes from run diagnostics, the `flow_event` field is optionally appended; older clients can simply ignore this field.
- `flow_event` uses the same desensitized event structure as `RunFlowSnapshot.events[]`: `id`, `timestamp`, `severity`, `type`, `node_id`, `title`, `message`, `metadata`.
- Active tasks can append `provider_run_started` / `llm_run_started` real-time events; these events are only used for displaying running cards. Upon completion, they are overwritten by `provider_run` / `llm_run` result events with the same `node_id`. Historical diagnostics still rely on the final results.
- The backend TaskQueue only retains the most recent N run flow events for each active task to prevent infinite memory growth; the complete history still relies on `context_snapshot.diagnostics` and historical RunFlowSnapshot.

Example:

```json
{
  "task_id": "3f87...",
  "trace_id": "3f87...",
  "stock_code": "600519",
  "status": "processing",
  "progress": 64,
  "message": "LLM is generating analysis results",
  "flow_event": {
    "id": "flow_0002",
    "timestamp": "2026-06-08T22:30:24",
    "severity": "success",
    "type": "llm_run",
    "node_id": "llm_analysis_1",
    "title": "LLM Success",
    "message": "LLM deepseek-chat succeeded"
  }
}
```

The run diagnostics recording function will fail-open trigger the event sink after provider, LLM, history saving, and notification records are successfully written to memory diagnostics. Sink failures only log a warning and do not alter the success/failure determination of analysis, saving, or notifications.

News intelligence search is also included in the same provider diagnostic semantics: `SearchService.search_stock_news()` will record attempts, filtered result counts, cache hits, and failure reasons of search providers such as Tavily, SearXNG, Bocha, Brave, etc., with `data_type=news_search`. When multiple search providers are tried consecutively, the Web run flow main graph defaults to aggregating them into a single "News Sentiment" node. The card displays the provider chain and status, and the node details show the success/failure counts, fallback/retry counts; when troubleshooting is needed, this aggregated node can be expanded to view individual provider attempts.

The data source swimlanes for the run flow topology are sorted prioritarily by node start time; if provider / LLM nodes only have end times and durations, the `started_at` is derived using `ended_at - duration_ms` and the start time is shown on the card. Nodes without available times retain their original display order as a fallback. The main graph expresses the flow structure of "Entry -> Data Source -> ContextPack -> LLM -> Save/Notification"; complete troubleshooting details are preserved in the event stream, node details, and expanded states of aggregated nodes.

The Web run flow main graph uses a frontend-internal display model and does not change the backend `RunFlowSnapshot` contract:

- Provider attempts are aggregated into data source nodes based on `metadata.data_type`, e.g., real-time quotes, daily data, news sentiment.
- `context_block_*` nodes are collapsed by default into the `ContextPack` details to avoid mixing with provider attempts in the data source swimlane.
- Clicking an aggregated node shows the attempts table in the details section; clicking "Expand Attempts" returns the child provider nodes of the current aggregated group to the topology.
- The event stream still shows complete events; event-associated nodes are mapped to currently visible nodes, pointing to the aggregated node when collapsed, and pointing to the specific attempt when expanded.
- Topology lines use a multi-connection point strategy: the horizontal main process goes through left/right ports, the vertical relationships in the same swimlane go from bottom to top, and fallback/retry continue to be expressed using text labels and dashed lines.

## Run Flow API

```http
GET /api/v1/analysis/tasks/{task_id}/flow
GET /api/v1/history/{record_id}/flow
```

- Both interfaces return the same `RunFlowSnapshot` contract.
- If active tasks lack diagnostics, a skeleton flow is returned instead of forging provider / LLM events.
- If active tasks already have recent `flow_event`s, the snapshot returns these actual events and can fill in temporary nodes based on node metadata in the events.
- Completed history constructs the complete topology preferentially from `context_snapshot.diagnostics` and `analysis_context_pack_overview`.
- Market review historical records use `code=MARKET`, `report_type=market_review`, and also go through `/history/{record_id}/flow` and the Web run flow panel, providing no separate UI fork.
- `cancel_requested` and `cancelled` are valid run flow states; user cancellations should not be mapped to `failed`.

## Run Flow View

The run flow view is a visual troubleshooting entry point on top of the run diagnostics summary, used to link the general chain of an analysis from trigger, data retrieval, ContextPack assembly, LLM generation, to saving/notification. It does not replace the `copy_text` of the diagnostic summary, but organizes the same desensitized diagnostic evidence into nodes, connections, events, and summary metrics, facilitating fast localization of anomalies or degraded steps from the Web homepage.

The backend provides two read-only snapshot interfaces:

```http
GET /api/v1/analysis/tasks/{task_id}/flow
GET /api/v1/history/{record_id}/flow
```

- `tasks/{task_id}/flow` is for active tasks. While the task is still in the memory queue, it preferentially returns the current task snapshot; when the task is completed, it can attempt to read historical diagnostics using the same `task_id/query_id`. If diagnostics are missing, a skeleton flow is returned, without forging provider, LLM, or notification events.
- `history/{record_id}/flow` is for historical reports, supporting historical record primary key IDs or parseable `query_ids`. Stock analysis and `MARKET/market_review` market reviews reuse the same `RunFlowSnapshot` contract.
- When stock analysis is triggered on the same page, the stock flow can generate or reuse the market context of the day as needed; this is not an independent stock analysis step, but a Prompt background generation. The backend saves this market context with an independent `market_context_*` query_id and `scope=daily_market_context` to avoid sharing the query_id with stock reports.
- To maintain compatibility with early-written hybrid diagnostics, the run flow performs low-risk filtering based on report type when reading history: `MARKET/market_review` records hide stock行情, daily, technical, fundamental, and chip provider nodes; stock records hide market news searches prior to the first stock行情, as well as market save/notification nodes prior to the first stock LLM.
- When notifications are skipped or not configured, `attempts=0` is allowed; the run flow shows them as skipped, preventing `/flow` from returning 500 due to Pydantic validation failures.
- The snapshot top level contains `summary`, `lanes`, `nodes`, `edges`, `events`, and `generated_at`. Node statuses use `pending/running/success/failed/degraded/fallback/timeout/cancel_requested/cancelled/skipped/unknown`, where user-cancelled statuses are not mapped to `failed`.
- For old history, missing `context_snapshot.diagnostics`, or insufficient evidence, the backend returns `unknown` or skeleton nodes; the Web displays them as empty/unknown states without affecting the reading of report details.

Web Entry:

- The active task card on the homepage provides a run flow entry, which opens a drawer and fetches task snapshots by `task_id`.
- The historical report summary and run diagnostics area provide run flow entries, which open drawers and fetch historical snapshots by historical record ID.
- The panel displays summaries, basic topologies, event streams, and node details; complex topology aggregation, real-time incremental events, and layout polishing will continue to converge in subsequent phases.

Desensitization and Compatibility Boundaries:

- The run flow only reads low-sensitivity diagnostic fields in existing task information, historical results, and `context_snapshot.diagnostics`, without adding configuration items, changing database structures, or migrating old history.
- `model`, `provider`, and `fallback_model` are only used to display actual diagnostic call information; they do not participate in model selection, request routing, Base URL parsing, or configuration saving.
- `metadata`, error messages, and local paths will be cropped and desensitized by the backend to avoid exposing API keys, tokens, cookies, webhooks, prompt/raw responses, proxy headers, and local absolute paths.
- During rollback, Web entries and query paths can be removed; the addition of read-only snapshot interfaces in the backend does not alter the success/failure semantics of the original analysis, history, notification, or diagnostic summary interfaces.

## Status Text

Overall Status:

- `normal`: Normal
- `degraded`: Partially Degraded
- `failed`: Failed
- `unknown`: Unknown

Component Status:

- `ok`: Normal
- `degraded`: Degraded after recent failures
- `failed`: Failed
- `unknown`: Unknown
- `not_configured`: Not Configured
- `skipped`: Skipped

## Interaction Boundaries

- The diagnostics area is collapsed by default to avoid crowding the main content of the report.
- The first screen only displays the overall status, primary reason, and necessary trace information.
- Component statuses and advanced JSON fields are placed inside the expanded area; advanced fields are further collapsed under a secondary level to avoid information overload.
- `unknown` is displayed for old reports, interface failures, or insufficient evidence, without affecting report reading.

## Compatibility Boundaries

- No new `.env` configuration items will be added in this round, no database structure changes will be made, and no data migrations will be introduced.
- The Web only consumes optional fields and read-only diagnostics interfaces already appended in Phase 1/2; the backend completes the diagnostic persistence and refresh logic in `src/core/pipeline.py`, `src/services/run_diagnostics.py`, `src/storage.py`, and `src/services/history_service.py`, and provides readable endpoints through `api/v1/endpoints/history.py`.
- The backend changes cover task orchestration, post-saving writes for historical records, historical diagnostic queries, and notification result diagnostic logs; these paths only append `context_snapshot.diagnostics` diagnostic snapshots and summaries without altering the main analysis process, notification success/failure semantics, or main fields of historical reports.
- The copy text is generated and desensitized by the backend; the frontend is only responsible for displaying and copying.
- The Desktop reuses the Web build artifacts, without separate changes to the Electron main process or packaging scripts.
- The runtime compatibility semantics for configuration/model/provider/base_url remain unchanged: except for the diagnostic persistence path, provider priorities, LiteLLM routing, runtime cleanup, and configuration fallback logic are not modified.
- Compatibility rules for old history and old configurations remain unchanged: the addition of optional fields to historical diagnostic queries does not affect the parsing of existing historical query responses; the rollback method is to remove this round's displays and related frontend query paths, or restore models and configurations according to existing guides.
- Rollback Strategy: Prioritize rolling back frontend display and query entries; if the new paths need to be completely isolated, this round's PR can be rolled back (after rollback, the original response of historical records is retained, and the new diagnostic endpoints will no longer be displayed in the Web).

### Structured Detection Clarification

The structured detection of this round's review flagged external model/API compatibility and runtime configuration migration risks; after review, the conclusions are as follows:

- Model names/provider/Base URL: This round does not add, replace, or reorder any model names, providers, Base URLs, channels, or fallback default values, nor does it alter the parsing priorities of `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `LITELLM_FALLBACK_MODELS`, `OPENAI_*`, `GEMINI_*`, `ANTHROPIC_*`, `DEEPSEEK_*`.
- SDK/dependency defaults: This round does not modify dependency constraints in `requirements.txt`, `package.json`, or default parameters for LiteLLM/OpenAI-compatible calls; external sources still refer to official documents and currently locked dependency instructions recorded in `docs/llm-providers.md` and `docs/LLM_CONFIG_GUIDE*.md`.
- Pre-saving cleanup/configuration migration: This round does not trigger migration, cleanup, deletion, or write-back policy changes for `.env`, channel in the Web settings page, Desktop user data directory, Docker runtime configuration files, or old historical configurations.
- Actual runtime changes in this round only write existing analysis traces, provider/LLM/notification results, and desensitized error summaries into `context_snapshot.diagnostics`, displaying them through historical read-only interfaces and Web default-collapsed panels; diagnostic record failures are handled as fail-open, without altering the success/failure determination of analysis or notifications.
- Therefore, this is a structured detection false positive/document clarification; no new official sources, old configuration migration steps, or provider rollback paths need to be executed. If rollback is required, remove the diagnostic display/query entry according to the rollback strategy in this section, and the recovery path for models and runtime configurations remains unchanged.

## Compatibility Regression and Verification (Critical Evidence before PR Merge)

- Backend Regression Coverage:
  - `tests/test_pipeline_market_phase_context.py`
  - `tests/test_realtime_types.py`
  - `tests/test_scheduler_background.py`
  - `tests/test_analysis_api_contract.py` (Subset: diagnostic context input/output parameters & status query contract)
  - `tests/test_analysis_history.py` (Subset: history API and persistence path)
- Coverage Relationship: API contracts are covered by `tests/test_analysis_api_contract.py` and `tests/test_analysis_history.py`; task orchestration, history saving, and `context_snapshot.diagnostics` are covered by `tests/test_pipeline_market_phase_context.py`; notification paths are covered by existing notification regressions and import checks in `./scripts/ci_gate.sh`.
- Regression Command (ensure all pass before PR merge):

```bash
./scripts/ci_gate.sh
python -m pytest tests/test_realtime_types.py tests/test_scheduler_background.py tests/test_pipeline_market_phase_context.py tests/test_analysis_api_contract.py tests/test_analysis_history.py
cd apps/dsa-web && npm run lint && npm run build
```

## Verification Recommendations

```bash
cd apps/dsa-web
npm run lint
npm run build
```

Optional executions (non-blocking):

```bash
cd apps/dsa-web
npm test -- --run src/components/report/__tests__/ReportDiagnostics.test.tsx src/components/tasks/__tests__/TaskPanel.test.tsx src/hooks/__tests__/useTaskStream.test.tsx
```

Optional deterministic script validation:

```bash
python -m py_compile api/v1/endpoints/analysis.py api/v1/endpoints/history.py api/v1/schemas/analysis.py api/v1/schemas/history.py src/core/pipeline.py src/services/run_diagnostics.py src/storage.py
```

## Rollback

Minimal Rollback Method: Revert Phase 3 PR. Since this round consists of optional field and readable interface enhancements, backend historical snapshots and already-stored data are preserved after rollback, and the Web will no longer display the diagnostics panel or trace diagnostics entries.
