# AnalysisContextPack: P0 Assessment, P1/P2 Contracts, P3 Runtime Consumption, P4 Visibility, P5 Data Quality, #1386 P6 Integration & #1389 P6 Migration and Rollback

This page is the dedicated documentation for Issue #1389, used to record the actual sources, consumption paths, and field status boundaries of the current DSA analysis context, as well as the internal contract, builder, runtime consumption, low-sensitivity visibility, data quality scoring, and integration with alerts/portfolio/history/backtesting, migration, and rollback boundaries of `AnalysisContextPack`. P0 is responsible for the status assessment and contract boundaries; P1 only adds the internal schema/envelope, block catalog, type conventions, and desensitized serialization; P2 only assembles the pack from existing pipeline artifacts; P3 only integrates the low-sensitivity summary into normal analysis and the Agent's initial prompt; P4 only integrates the low-sensitivity overview into history details, synchronous analysis responses, completed task status, and the Web report page; P5 supplements the data quality scores, `fetch_failed` state, Prompt data limits, and low-sensitivity overview display within the same `PACK_VERSION = "1.0"`; #1386 P6 reuses the same public overview for alerts, portfolios, history, backtesting, and notification integrations, and adds an optional auxiliary `portfolio` block during manual portfolio analysis; #1389 P6 only supplements the documentation, config visibility, migration, and rollback instructions without adding new pack runtimes, pack feature flags, DB migrations, or schema versions.

## Terminology and Boundaries

There are currently multiple data planes named context / snapshot in the repository. P0 must first disambiguate them to avoid mistakenly writing existing runtime structures as the future pack.

| Terminology | Current Meaning | Current Major Consumers | P0 Boundary |
| --- | --- | --- | --- |
| `storage.get_analysis_context()` | Simple technical indicators context generated in `src/storage.py` from database OHLCV data of the last two days, containing `today`, `yesterday`, `volume_change_ratio`, `price_change_ratio`, `ma_status`, etc. The current implementation accepts `target_date`, but in practice it still fetches the latest two days of data. | Normal analysis main pipeline, Agent tool `get_analysis_context` | Recorded as the historical technical indicator input source, do not equate it directly to the future pack. |
| `enhanced_context` | Prompt context in normal analysis, enhanced by `src/core/pipeline.py` based on the database simple context, real-time quotes, chip distribution, trends, fundamentals, and language information. | `src/analyzer.py` prompt rendering, `_build_context_snapshot()` | Recorded as the current prompt input plane; P0 does not change field names or structure. |
| `analysis_history.context_snapshot` | Persistent snapshot written to the history table after analysis is completed. Normal analysis usually contains `enhanced_context`, `news_content`, `realtime_quote_raw`, `chip_distribution_raw`; Agent pipeline saves `initial_context`. | History details, synchronous analysis/status responses, backtesting, some fundamental fallback displays | Recorded as the persistent consumption plane; must preserve compatibility with `context_snapshot.enhanced_context.date`. |
| Agent executor message context | Context injected into the first round of user messages by `AgentExecutor._build_user_message()`, applicable to the `AGENT_ARCH=single` pipeline, currently containing stock symbols, report types, output languages, `realtime_quote`, `chip_distribution`, `news_context`. | Single-Agent first-round LLM messages | Recorded as the current first-round visible fields; P0 does not supplement runtime injection. |
| Agent orchestrator `AgentContext` | Shared multi-Agent context written by `AgentOrchestrator._build_context()`, applicable to the `AGENT_ARCH=multi` pipeline, pre-injected with `realtime_quote`, `daily_history`, `chip_distribution`, `trend_result`, `news_context`. | Technical / Intel / Risk / Decision multi-Agent pipelines | Recorded as the orchestrator's internal shared data plane; does not pre-inject `fundamental_context`, whether `trend_result` exists depends on whether the caller passes it in. |

## P0 Scope and Non-Goals

The goal of P0 is to allow subsequent P1/P2/P3 to design `AnalysisContextPack` based on real repository boundaries, rather than modifying the runtime in advance.

- P0 covers context assessments across seven pipelines: normal analysis, Agent, alerts, portfolios, backtesting, history, and notifications.
- P0 finalizes the field quality status terms; P1 has added the internal schema for `AnalysisContextPack`, but still does not add the builder, integrate with runtime, or expose the complete pack.
- P0 does not add a builder, config options, database fields, or change API, report, history, or notification payloads.
- P0 does not integrate with runtime or modify the analysis, Agent, alerts, portfolios, backtesting, or notification logic in `src/`.
- P0 does not pack-ize snapshot data for `market_review`, `market_light`, or market red/green traffic lights; these are only recorded as other `report_kind` / special topic consumption boundaries in historical snapshots.
- P0 did not add `fetch_failed` to the field quality status terms at that time; P5 has appended this state in the same 1.0 umbrella to distinguish clearly between "not supported" and "fetch failed this time".
- P0 does not elaborate on implementation details in the README; this page serves as a dedicated topic document, discoverable from the `docs/INDEX.md` / `docs/INDEX_EN.md` entry point.

## P1 Internal Contract

P1 implements `src/schemas/analysis_context_pack.py` to define the internal schema/envelope only, making it easy for the P2 builder and P3 runtime consumption to reuse the same structure. P1 does not fill in runtime data, add new fetchers, change prompts, write to history/task/report metadata, or expose the complete pack to the API, Web, Bot, Desktop, or notifications.

The P1 schema includes:

- `PACK_VERSION = "1.0"`, marking the contract version via `AnalysisContextPack.pack_version`.
- `ContextFieldStatus`: The first version of P1 only allowed `available`, `missing`, `not_supported`, `fallback`, `stale`, `estimated`, `partial`; P5 has appended `fetch_failed`, indicating that the field or block explicitly failed to fetch this time, which does not represent the failure of the entire analysis.
- `AnalysisSubject`: Top-level identity slot, containing only `code`, `stock_name`, `market`; `exchange`, `currency`, `industry` are reserved for subsequent expansion, and the P2 builder does not expand the P1 schema or repeatedly add `identity` blocks.
- `AnalysisContextItem`: Field-level input item, containing `status`, `value`, `source`, `timestamp`, `fallback_from`, `missing_reason`, `warnings`, `metadata`.
- `AnalysisContextBlock`: Block-level group, containing `status`, `items`, `source`, `timestamp`, `warnings`, `metadata`, where `items` is a `Dict[str, AnalysisContextItem]`.
- `DataQuality`: P1 only keeps the `warnings` and `metadata` containers; P5 has appended `overall_score`, `level`, `block_scores`, and `limitations`, remaining low-sensitivity and not carrying raw payloads.
- `AnalysisContextPack`: Top-level envelope, containing `pack_version`, `subject`, `phase`, `blocks`, `data_quality`, `metadata`, `created_at`.

Time field conventions:

- `AnalysisContextPack.created_at` uses `datetime`, outputting an ISO 8601 string through `model_dump(mode="json")`.
- `AnalysisContextItem.timestamp` and `AnalysisContextBlock.timestamp` use `Optional[str]`, agreed to be ISO 8601 datetime strings; the P1 schema validates this format during construction, rejecting date-only, natural language time, or slash-separated dates; the P2 builder does not enforce secondary conversion when reusing existing artifact timestamps.

Status semantics:

- `block.status` represents block-level availability.
- `item.status` represents field-level quality.
- P1 does not implement automatic aggregation deduction from `item.status` to `block.status`.

P1 Block Catalog:

| block key | P1 Semantics | P1 Boundary |
| --- | --- | --- |
| `quote` | Real-time quote and pricing related inputs | Only defines where it can express, does not fetch or populate data. |
| `daily_bars` | Complete daily bar window and latest complete daily bar date | P1 does not determine partial bars. |
| `technical` | Technical indicators, volume-price structures, and patterns | P1 does not generate indicators. |
| `fundamentals` | Valuation, growth, profitability, financial reports, and shareholder returns | P1 does not add fundamental fetchers. |
| `news` | News, announcements, public sentiment, and catalyst event inputs | P1 does not modify news search. |
| `portfolio` | Holding status, account summary, cost, quantity, position size, and stale summary | P1 does not include transaction logs, cash flows, or complete account privacy data. |
| `chip` / `capital_flow` | Chip distribution, capital flow, and main force behavior | Subsequent expansion keys, P1 only allows contract expression. |
| `events` / `market_context` | Risk events, market breadth, index, sector, and hot spot environment | Subsequent expansion keys, does not treat `market_review` / `market_light` as the first-version single-stock pack. |

The `phase` field only accepts the output of #1386 `MarketPhaseContext.to_dict()`, remaining as `Dict[str, Any]` and not redefining phase enums or phase sub-models.

Desensitization boundaries:

- `AnalysisContextPack.to_safe_dict()` first runs `model_dump(mode="json")`, then calls `redact_sensitive_mapping()`.
- `redact_sensitive_mapping()` only performs recursive key-based desensitization on dict/list. When it matches sensitive keys or phrases like `api_key`, `access_token`, `refresh_token`, `authorization_header`, `webhook_url`, `password`, `cookie`, `secret`, `token`, `sendkey`, `license_key`, it replaces the value with `[REDACTED]`.
- P1 does not scan ordinary string values, perform regex desensitization on URLs, or treat `data_api` or bare `api` / `key` as sensitive matches, to avoid expanding this contract into a general secrets engine.

## P2 Builder Contract

P2 adds `AnalysisContextBuilder`, but the first version acts only as an assembler: assembling the internal `AnalysisContextPack` from artifacts already retrieved by the normal analysis pipeline. The "reusing existing data sources" in the issue acceptance criteria is interpreted in this slice as reusing artifacts fetched by the pipeline, such as `realtime_quote`, `base_context`, `enhanced_context`, `trend_result`, `chip_data`, `fundamental_context`, `news_context`, etc. The builder itself is zero-fetch, and does not call the DB, fetchers, SearchService, Agent tools, or specific providers.

The P2 input contract uses `PipelineAnalysisArtifacts`: `code`, `stock_name`, `market`, `phase`, `base_context`, `enhanced_context`, `realtime_quote`, `trend_result`, `chip_data`, `fundamental_context`, `news_context`, `news_result_count`, `metadata`. Single-stock `build()` and batch `build_batch()` reuse the same structure, avoiding signature changes when P3 runtime integration occurs.

P2 block assembly boundaries:

- `subject` still only writes three fields `code`, `stock_name`, `market`, and does not expand `AnalysisSubject`.
- `phase` only accepts the passed `MarketPhaseContext.to_dict()` object, without inferring it from `enhanced_context`.
- `quote` is assembled from `realtime_quote`; missing values are set to `missing`; `source=fallback` or explicit `fallback_from` maps to `fallback`, but `source` retains the true successful source; `fallback_from` is only populated when explicitly provided in artifact/metadata, otherwise only a stable warning code is recorded without fabricating a provider chain.
- `quote` will pass through #1386 P3's `fetched_at`, `provider_timestamp`, `is_stale`, `stale_seconds`, `fallback_from`. The status priority is fixed to `STALE > FALLBACK > AVAILABLE`: explicit markers like `is_stale=True`, `price_stale`, `quote_stale`, `quote_stale_seconds` are marked as `stale`; `stale_seconds` when `is_stale=False` is only metadata and does not independently infer stale status. The builder only maps upstream artifacts and does not perform quality scoring.
- `daily_bars` only expresses the complete daily K-line window, prioritizing reading `base_context.today`, `base_context.yesterday`, `base_context.date`, `base_context.data_missing`; date-only is placed in `value` or `metadata`, not written to `timestamp`.
- `is_partial_bar`, `is_estimated`, `estimated_fields` in `enhanced_context.today` prioritize entering `technical`; when missing, it still remains compatible with the old heuristic where `enhanced_context.today.data_source` is `realtime:*`. partial/estimated only enter `technical`, `daily_bars` does not carry partial/estimated, and the warning uses `intraday_realtime_overlay`.
- `technical` prioritizes reusing `trend_result.to_dict()`; it is `missing` when no trend artifact is present.
- `chip` reuses `chip_data.to_dict()`; default `missing` when there is no chip artifact, and only marked as `not_supported` when input metadata/artifact explicitly specifies `not_supported`.
- `fundamentals` only reads `fundamental_context` parameter; `ok` maps to `available`, `not_supported` maps to `not_supported`, `partial` maps to `partial`, and after P5, `failed` maps to `fetch_failed` + stable reason code `fundamental_pipeline_failed`; the original error message text is not written into `errors[]`.
- `news` is `available` for non-blank strings, `missing` for blank or missing; `news_result_count` is written to pack metadata.

P2 does not assemble `portfolio`, `events`, `market_context`, or split `capital_flow` into an independent block; the first version only keeps it in the coverage/source chain metadata of fundamentals. P2 also did not change the Prompt, let the normal analysis or Agent runtime consume the pack, write history/task/report metadata, or expose the complete pack to API/Web/Bot/Desktop/notifications; P5 only appends low-sensitivity scoring, `fetch_failed` subdivision, and Prompt limits on the existing builder, without adding new fetchers.

## P3 Runtime Consumption

P3 integrates runtime consumption after P2 `AnalysisContextBuilder`, but the consumption plane is limited to the low-sensitivity `analysis_context_pack_summary`. `StockAnalysisPipeline` is the sole producer of the summary: performing `PipelineAnalysisArtifacts` -> `AnalysisContextBuilder.build()` -> `format_analysis_context_pack_prompt_section()` in the normal analysis and Agent pipelines. Downstream analyzers, single-agent, and multi-agent only receive the summary string, do not construct the complete pack themselves, and do not read the raw values of block items in `AnalysisContextPack.to_safe_dict()`.

The sequence of the normal analysis Prompt is fixed as: basic information -> #1386 `market_phase_context` rendering block -> `analysis_context_pack_summary` -> existing blocks like technical, real-time quotes, news, etc. `analysis_context_pack_summary` only contains subject, `pack_version`, block `status` / `source` / `warnings` / `missing_reason`, `metadata.news_result_count`, `data_quality.warnings`, and P5 low-sensitivity data limits, and must not output raw payloads like `news.content`, `trend_result`, `chip`, `fundamental_context`, etc.

The Agent pipeline likewise only passes the summary. `AgentExecutor._build_user_message()` inserts the summary after the market phase section and before the pre-fetched JSON; `AgentOrchestrator._build_context()` only places the summary into `ctx.meta["analysis_context_pack_summary"]`, forbidding writing to `ctx.data`; `BaseAgent._build_messages()` inserts the summary after the market phase user message and before `_inject_cached_data()`. The Agent pipeline will read `storage.get_analysis_context()` once as the low-sensitivity state source of `daily_bars` after `_ensure_agent_history()` pre-fetching, and mark `daily_bars_missing` only when the read fails or there is no available context; this read is fail-open and does not write the raw daily bar payload into the Agent runtime context. The Agent's first round does not reuse the normal analysis news search, so it is the expected status in P3 for the `news` block to be `missing`.

P3 did not persist the complete pack at that time, add new API/Web/Bot/Desktop fields, change the report JSON schema, or write the summary to `analysis_history.context_snapshot`, task status, or report metadata; history snapshots and diagnostic snapshots strip runtime prompt keys like `market_phase_context`, `analysis_context_pack`, `analysis_context_pack_summary`. P4 adds the low-sensitivity overview based on this, with visibility covering only history details, synchronous analysis responses, completed task status, and the Web report page; P5 continues to reuse the summary consumption path without modifying the LLM output JSON schema. Agent tool-level pack cache reuse remains future work.

## #1381 Daily Market Context

#1381 adds a small daily market context summary channel outside of AnalysisContextPack, avoiding packing `market_review` / `market_light` directly. `DAILY_MARKET_CONTEXT_ENABLED` is enabled by default; when `MARKET_REVIEW_ENABLED=true` and `DAILY_MARKET_CONTEXT_ENABLED=true`, `StockAnalysisPipeline` will load the daily market context based on the stock's market (`cn` / `hk` / `us`): prioritizing reusing the same-day same-market record in `analysis_history(code=MARKET, report_type=market_review)`; generating this context only when no same-day record exists by calling `run_market_review(..., return_structured=True, send_notification=False)`, avoiding duplicate generation in the same Pipeline via in-process cache, and serializing generation via market review lock in CLI/scheduled task concurrent paths. `DAILY_MARKET_CONTEXT_ENABLED=false` only disables the low-sensitivity summary injection and conservative guardrails of stock analysis, without disabling the market review itself.

**Background:** `#1381` focuses on the reuse and fallback control of the current day's market context in single-stock analysis, without modifying the existing intraday phase, daily report, or status modeling architecture. This section is consistent with the `#1381` entry in the `docs/CHANGELOG.md` [Unreleased] section, serving as the convergence boundary for this round of change description.

**Scope (Scope of this implementation round):** `#1381` only covers the market context injection, same-day/target trading day reuse control, and conservative guardrails in the backend runtime; it does not include independent APIs, separate Web phase result displays, structured persistence of four-phase daily reports, or new daily report status tables. Affected primary entry points are `main.py` (scheduling and `--no-market-review`), `src/core/pipeline.py`, `src/core/market_review.py`, `src/services/daily_market_context.py`, `src/analyzer.py`, `src/analysis_context_pack_overview.py`, `src/agent/executor.py`, `src/agent/orchestrator.py`, `src/agent/agents/base_agent.py`, `src/daily_market_context_guardrail.py`; the Web side only synchronizes the text/help info for the `DAILY_MARKET_CONTEXT_ENABLED` configuration item, without adding phase result display.

**Acceptance Closed-loop Boundary:** This PR only corresponds to the runtime integration and guardrail sub-goals of `#1381`; unless independent API, Web phase display, four-phase daily report persistence, and daily report status table are landed and verified in subsequent changes, Issue #1381 must not be marked as fully accepted and passed.

**Acceptance Criteria:** This round only verifies according to runtime and configuration entry points, not including the API/Web UI independent phase display verification in the PR process. Current validation paths are limited to `tests/test_main_schedule_mode.py`, `tests/test_pipeline_daily_market_context.py`, `tests/test_daily_market_context.py`, `tests/test_daily_market_context_guardrail.py`, `tests/test_agent_executor.py`, `tests/test_config_env_compat.py`, `tests/test_config_registry.py` and `apps/dsa-web/tests/system_config_i18n.test.ts`. Focus coverage areas: `--no-market-review` forbids triggering market review generation, `DAILY_MARKET_CONTEXT_ENABLED=false` disables stock context injection but retains market reviews, single schedule reuse of the same `target_date`, multi-market context loading (`cn,us`), `daily_market_context` is injected only once in the same main analysis pipeline, normal analysis and Agent paths apply guardrails and do not leak raw `market_review_payload`.

**Compatibility/Risk:** `#1381` does not change `provider/model/base_url`, default model, or configuration cleanup/backfill/migration semantics; it does not add database or runtime configuration table changes. `main.py::_bootstrap_environment`, `src/core/pipeline.py`, `src/analyzer.py`, `src/agent/executor.py`, `src/agent/orchestrator.py`, `src/agent/agents/base_agent.py`, `src/services/daily_market_context.py`, `src/daily_market_context_guardrail.py` only consume LLM and market review contexts in the existing read pipeline, without adding saving or writing branches in `SystemConfig`. Official compatibility basis follows `LiteLLM OpenAI-compatible` and `OpenAI Chat Completion` (see "Compatibility Evidence and Verification Boundary" below); rollback is performed through conventional release rollback (reverting related commits), if necessary paired with restarting and cleaning up `env_file` / `--env-file` / process-level same-name environment overrides to restore the user's historical persistent configurations.

**Compatibility Evidence and Verification Boundary:** This round only reuses the existing LLM configuration pipeline to read configuration, without adding `.env` write branches, and without adding config migration/cleanup/writeback entries. Official reference follows: `LiteLLM OpenAI-compatible` <https://docs.litellm.ai/docs/providers/openai_compatible>, `OpenAI Chat Completion` <https://platform.openai.com/docs/api-reference/chat/create>; version constraints are listed in the current window of `requirements.txt` (`litellm`, `openai`). Traceable code paths: `main.py::_bootstrap_environment`, `src/analyzer.py::_init_litellm`, `src/agent/agents/base_agent.py::_get_analyzer_config` (read-only), `src/agent/executor.py`, `src/agent/orchestrator.py`, `src/core/pipeline.py`, `src/services/daily_market_context.py`, `src/daily_market_context_guardrail.py`. Regression verification targets: `tests/test_config_env_compat.py`, `tests/test_config_registry.py`, `tests/test_system_config_service.py`, `tests/test_system_config_api.py`, `tests/test_llm_channel_config.py`, `tests/test_market_review_runtime.py`.

Normal analysis and Agent analysis only receive low-sensitivity fields: `daily_market_context` (region, trade_date, summary, risk_tags, source, optional position_cap) and the `daily_market_context_summary` Prompt section, without passing the complete `market_review_payload`, raw news, secret keys, or notification configurations. The normal analysis Prompt inserts the market summary after the market phase section and before technical indicators data; the Agent single and multi-Agent paths insert the same summary after the market phase and before pre-fetched data. Agent free-chatting only injects when the caller has already provided `daily_market_context` / `daily_market_context_summary`, and does not automatically trigger market reviews for every chat.

Results post-processing adds conservative market environment guardrails: when the summary or tags indicate `high_risk`, `market_cooling`, `conservative`, `low_position_cap`, and are under a conservative/high-risk context, a model's `buy` decision (including suggestions to buy immediately / chase high prices / add positions aggressively) will be softened to wait-and-see or wait for confirmation with small positions, reducing high confidence to medium. This guardrail only modifies the current `AnalysisResult` and low-sensitivity limitation descriptions in the dashboard, without adding new database tables or API fields. The rollback method is to revert #1381 related services, Prompt injections, and guardrail codes; existing market review historical records remain compatible.

## P4 History, Task Status, and Web Visibility

P4 projects the built `AnalysisContextPack` into a public low-sensitivity `analysis_context_pack_overview`. This overview is generated by a dedicated renderer, and the public API is not allowed to directly return `AnalysisContextPack.to_safe_dict()` or the complete pack dump. The renderer only outputs whitelisted fields: `pack_version`, `created_at`, `subject.code` / `stock_name` / `market`, block `key` / `label` / `status` / `source` / `warnings` / `missing_reasons`, `counts` counted by block status, top-level `data_quality.warnings`, and `metadata.trigger_source` / `metadata.news_result_count`. P5 appends the `data_quality` low-sensitivity object to the same overview without repeating top-level `warnings`.

The overview does not output raw payloads like `blocks.*.items`, `items.value`, `news.content`, `trend_result`, `chip`, `fundamental_context`, nor does it output sensitive keys or values like `api_key`, `token`, `cookie`, `webhook_url`, `password`, `secret`, `authorization`, `sendkey`, `license_key`.

The persistent plane of P4 only writes `analysis_context_pack_overview` at the top level of `analysis_history.context_snapshot`. Runtime prompt fields will still be stripped from `enhanced_context` and history snapshots: `market_phase_context`, `analysis_context_pack`, `analysis_context_pack_summary` do not enter public history details or task status. When `SAVE_CONTEXT_SNAPSHOT=false`, the entire `analysis_history.context_snapshot` is not persisted, so the overview, `market_phase_summary`, `enhanced_context`, or raw snapshot fields will not be saved to the database; old records or records missing the overview continue to return empty fields, which does not affect reading history details.

The public API field is fixed as `report.details.analysis_context_pack_overview`, and the Web side reads `analysisContextPackOverview` after deep camelCase conversion. The connection interface includes:

- `GET /api/v1/history/{record_id}` history details.
- Synchronous `POST /api/v1/analysis/analyze` returning `AnalysisResultResponse.report.details`, but the overview depends on the persisted `analysis_history.context_snapshot`; when `SAVE_CONTEXT_SNAPSHOT=false`, new records are not guaranteed to return the overview.
- completed `GET /api/v1/analysis/status/{task_id}`, including in-memory queue enrichment and DB completed fallback.

The `details.context_snapshot` returned by the API to the Web will strip the top-level `analysis_context_pack_overview` via `sanitize_context_snapshot_for_api()`, avoiding duplicate display on the raw snapshot panel or being exported as complete context; the overview is extracted separately via `extract_analysis_context_pack_overview()`. The Agent pipeline and normal analysis pipeline write to the same overview shape, and `metadata.news_result_count` can be null when the Agent has no news count.

P4 Web display renders `AnalysisContextSummary` only on the report details page, placed after strategic points and information, and before runtime diagnostics; this section is collapsed by default. The collapsed header displays available count, missing count, other non-zero status count, and trigger source; when expanded, it displays block status badges, source, warning, missing reason, status counts, and news results count. After P5, the collapsed header also displays the quality score/level, and the expanded view displays `limitations` and `fetch_failed` status. When there is no overview, no placeholder is rendered. In #1386 P4b, the Web will display the phase tag of `report.meta.market_phase_summary` on the same report details page, and continue to reuse this low-sensitivity data quality summary; it does not expand the public exposure of the complete pack, Prompt summary, raw payload, or inner fields of the snapshot. P4/P5 does not cover the data quality summary of the pending/processing TaskPanel or SSE in-progress overview visibility, nor does it modify notification summaries, Bot/Desktop exclusive displays, or the `market_review` overview.

## P5 Data Quality Scoring and Prompt Data Limits

P5 completes three things under the hood without upgrading `PACK_VERSION`, adding fetchers, adding config items, or performing history migration: internal low-sensitivity data quality scoring, cross-model general Prompt data limit sections, and expanding the low-sensitivity visibility of the existing `analysis_context_pack_overview`. #1389 P5 still does not change the LLM output JSON schema, nor does it perform post-processing forced rewriting; #1386 P5 will consume the low-sensitivity input quality here, outputting trading intraday action fields and quality guardrail results in the report `dashboard.phase_decision`.

The status contract adds `fetch_failed`, used for "the current field or data block explicitly failed to fetch this time". The first version only uses it when an existing artifact explicitly failed, e.g., `fundamental_context.status == "failed"`; empty news, unconfigured search, no real-time quote artifact, or missing chip distribution still maintain the existing `missing` / `not_supported` semantics to avoid misreporting disabled capabilities as fetch failures. `fetch_failed` does not represent the failure of the entire analysis.

`DataQuality` appends the following low-sensitivity fields, while retaining the old `warnings` / `metadata`:

- `overall_score: Optional[int]`: 0-100 total score.
- `level: Optional["good"|"usable"|"limited"|"poor"]`: `good` for `>=85`, `usable` for `>=70`, `limited` for `>=55`, otherwise `poor`.
- `block_scores: Dict[str, int]`: status scores for the fixed six blocks.
- `limitations: List[str]`: maximum of 5 stable limitation descriptions, formatted as `block: status`.

The scoring only calculates the fixed six blocks and does not re-normalize when auxiliary blocks are missing, so future added blocks do not automatically affect the total score. The weights are fixed at `quote=25`, `daily_bars=25`, `technical=25`, `news=10`, `fundamentals=10`, `chip=5`; status scores are fixed at `available=100`, `partial=75`, `estimated=75`, `not_supported=70`, `fallback=65`, `stale=50`, `missing=35`, `fetch_failed=25`. The total score formula is `round(sum(block_score * weight) / 100)`.

`limitations` prioritizes listing `stale`, `fallback`, `missing`, `fetch_failed`, `partial`, `estimated` of the core blocks `quote` / `daily_bars` / `technical`; followed by `fetch_failed`, `fallback`, `stale` of the auxiliary blocks `news` / `fundamentals` / `chip`. Pure missing auxiliary blocks do not enter the limitation list, avoiding interpreting missing news, unconfigured search, or unsupported capabilities as positive/negative signals.

Prompt data limits are rendered only inside `format_analysis_context_pack_prompt_section()`, immediately following the pack summary, so normal analysis, single Agent, and multi-Agent reuse the same consumption path. Chinese outputs `数据限制`, English outputs `Data Limitations`; the score line is output only when the actual score exists. If `quote`, `daily_bars`, or `technical` is in a degraded state, the Prompt explicitly requires that the final JSON's `confidence_level` must not be `高` / `High`. The Prompt continues to use status/source/warnings/missing_reason/low-sensitivity scores only, without outputting raw payload, news text, raw trend values, secrets, tokens, or webhooks.

#1386 P2-full appends the minimum `phase × degraded data` cross-constraint after the P5 score/limitations and before confidence/safety: when `AnalysisContextPack.phase` comes from a valid `MarketPhaseContext` and `quote`, `daily_bars`, or `technical` has a degraded status, the Prompt only supplements how data quality limits intraday judgment, opening plan, or conservative analysis under the current phase; it does not replace P5's confidence/safety rules, nor does it repeat the phase-only text of `market_phase_context`. When `pack.phase` is missing, not a dict, or contains an invalid phase, it fails open, retaining only the P5 general data limitations.

The overview only expands the existing public face: the whitelist of `analysis_context_pack_overview.data_quality` contains `overall_score`, `level`, `block_scores`, `limitations`, without repeating public `warnings`. `render_analysis_context_pack_overview()` and `extract_analysis_context_pack_overview()` / persisted sanitizer will clean this object; old overviews missing `data_quality` can still be read normally. `details.context_snapshot` continues to strip the top-level `analysis_context_pack_overview`, without exposing the complete pack.

## P6 Alert, Portfolio, History, and Backtesting Integration

#1386 P6 does not add a pack version, nor does it expose the complete pack to more public faces. It only reuses the `analysis_context_pack_overview` defined in P4/P5 and the `market_phase_summary` defined in #1386:

- Alert trigger records are still written to the existing `alert_triggers.diagnostics` text field; when diagnostics can be parsed as JSON, the worker will merge `analysis_visibility.analysis_context_pack_overview`, where the source is only allowed to be from the evaluator already containing the overview or the latest 30-day history snapshot. Old plain text diagnostics will not be overwritten, and the API derived fields will be empty with source `legacy_text`.
- Portfolio manual analysis constructs a low-sensitivity `portfolio_context` through the API and passes it to the pipeline; the builder will add an optional `portfolio` block in the pack. This block contains only the account ID/name, symbol, market, currency, quantity, avg cost, total cost, unrealized PnL, price source/provider/date/stale/available, and cost method, without containing transaction logs, cash flows, news text, Prompt, secrets, or webhooks.
- The `portfolio` block is an auxiliary block, marked with `metadata={"auxiliary": true, "quality_weighted": false}`, and does not change the weights, total score, or limitations scope of the P5 fixed six blocks: `quote`, `daily_bars`, `technical`, `news`, `fundamentals`, `chip`.
- `portfolio_context` is only passed internally during task execution; `TaskInfo.to_dict()`, task list, and SSE `task_created/task_started/task_completed/task_failed/task_progress` payloads do not expose this object.
- The history list, single-stock history, StockBar, and backtest results only read the public `market_phase_summary` at the top level of `context_snapshot`; old records, `SAVE_CONTEXT_SNAPSHOT=false`, or parsing failures return `null` / `unknown` without failing.
- Backtest phase filters only bucket based on the public summary: `premarket` remains premarket, `intraday|lunch_break|closing_auction` are grouped into intraday, `postmarket` remains postmarket, and `non_trading|missing|invalid` are grouped into unknown. When phase filtering is applied, the repository first reads results and snapshots in bulk via SQL conditions, and the service layer buckets them before pagination and statistics, avoiding temporary filtering after API-level pagination.
- Notification summaries only consume `market_phase_summary` and `analysis_context_pack_overview.data_quality`, outputting the phase, trigger source, partial-bar warning, quality level, and the first two limitations; they do not output raw packs, `analysis_context_pack_summary` Prompt strings, news text, or sensitive details of portfolios.

## P6 Documentation, Migration, and Rollback

P6 does not change the runtime behavior of P1-P5, but documents the established contracts, visibility, configurations, migration, and rollback boundaries. It does not add pack enable/disable feature flags, upgrade `PACK_VERSION = "1.0"`, add API parameters, change the report JSON schema, or perform database migrations.

The four data planes must be understood separately:

| Data Plane | Location | Visibility | P6 Boundary |
| --- | --- | --- | --- |
| Internal Complete Pack | `AnalysisContextPack` / `AnalysisContextBuilder` products | Used only internally at runtime | Not exposed as a public API, not written to history, no external stable wire contract promised. |
| LLM Low-Sensitivity Summary | `analysis_context_pack_summary` | Normal analysis, single Agent, multi-agent Prompt | Contains only subject, pack version, block status/source/warnings/missing reason, news result count, and data limits; does not contain `items.value`, news text, trend/chip/fundamentals raw payload, secrets, tokens, or webhooks. |
| Public Low-Sensitivity Overview | `report.details.analysis_context_pack_overview` | History details, synchronous analysis responses, completed task status, Web report page | Outputs only whitelisted fields and `data_quality` low-sensitivity scores; does not output complete pack, Prompt summary, or raw payload. |
| Historical Context Snapshot | `analysis_history.context_snapshot` | Persistent, for history/API/Web/diagnostic reading | `details.context_snapshot` is stripped of `analysis_context_pack_overview` and `market_phase_summary` via `sanitize_context_snapshot_for_api()`, avoiding duplicate exposure of stable summaries on raw panels. |

Summary Visibility Matrix:

| Consumption Plane | Exposed Content | Unexposed Content |
| --- | --- | --- |
| LLM Prompt | `analysis_context_pack_summary` low-sensitivity status summary and data limits | Complete pack, `items.value`, news text, trend/chip/fundamentals raw payload, secrets/tokens/webhooks |
| `GET /api/v1/history/{record_id}` | `report.details.analysis_context_pack_overview` | Complete pack, Prompt summary, raw `analysis_context_pack_overview` duplicate |
| Synchronous `POST /api/v1/analysis/analyze` | `report.details.analysis_context_pack_overview`, provided that the current history has persisted `analysis_history.context_snapshot` | Complete pack, Prompt summary |
| completed `GET /api/v1/analysis/status/{task_id}` | `status.result.report.details.analysis_context_pack_overview` | Complete pack, Prompt summary |
| Web report page | `AnalysisContextSummary` (collapsed by default), showing block status, source, missing reason, quality score, and limitations | Complete pack, raw payload, Prompt summary |
| raw `details.context_snapshot` | Stripped historical snapshot | Top-level `analysis_context_pack_overview`, `market_phase_summary` |
| Notification, Bot, Desktop exclusive display | P6 does not add exclusive displays | Complete pack, Prompt summary, raw payload |

The full set of field quality statuses remains `available`, `missing`, `not_supported`, `fallback`, `stale`, `estimated`, `partial`, `fetch_failed`. These statuses explain input data quality, and do not represent the success or failure of the analysis task, alerts, backtesting, or notification delivery itself.

Desensitization boundaries:

- The complete `AnalysisContextPack` does not enter public APIs, Web, notifications, Bots, or Desktop-exclusive displays.
- `AnalysisContextPack.to_safe_dict()` serves only as an internal secure serialization helper; the public overview must still be projected via `render_analysis_context_pack_overview()`.
- Neither `analysis_context_pack_summary` nor the overview may output `items.value`, news text, `trend_result`, `chip`, `fundamental_context` raw payloads, API keys, tokens, cookies, complete webhook URLs, email passwords, secrets, authorizations, sendkeys, or license keys.
- Already persisted overviews must pass through `extract_analysis_context_pack_overview()` / persisted sanitizer when read again; the API transparency panel must continue to strip the top-level stable summary via `sanitize_context_snapshot_for_api()`.

Migration boundaries:

- P6 does not perform DB migrations; old history records lacking `analysis_context_pack_overview` or `data_quality` return empty fields, and reports are still read normally.
- `SAVE_CONTEXT_SNAPSHOT=true` is the default behavior, continuing to persist `analysis_history.context_snapshot` as a source of history transparency and diagnostics.
- `SAVE_CONTEXT_SNAPSHOT=false` or the CLI `--no-context-snapshot` stops persisting the entire `analysis_history.context_snapshot`; in other words, new history does not persist the entire `analysis_history.context_snapshot`, including `enhanced_context`, `market_phase_summary`, `analysis_context_pack_overview`, `diagnostics`, `realtime_quote_raw`, and other raw snapshot fields.
- Disabling persistence does not affect the construction of the current `AnalysisContextPack`, the injection of `analysis_context_pack_summary` into the Prompt, or the in-memory `result.diagnostic_context_snapshot`.

Rollback:

| Method | Effect | What it cannot do |
| --- | --- | --- |
| Release or code rollback of P3-P5 related changes | Removes pack prompt summary, overview, and data quality integrations | - |
| `SAVE_CONTEXT_SNAPSHOT=false` or `--no-context-snapshot` | Stops saving new historical `context_snapshot`, thereby no longer exposing the overview / phase summary / raw snapshot from new history | Cannot turn off the current pack construction or low-sensitivity summary in the LLM Prompt |
| Runtime pack master switch | Currently does not exist | Cannot disable P3-P5 pack integrations via env with a single click; requires a code rollback or subsequent dedicated design |

## Field Quality Statuses

Future pack field quality statuses were first fixed as seven terms in P0; P5 appended `fetch_failed` in the same 1.0 umbrella. They describe the quality of the field or data block, not whether the business process succeeded.

| Status | Meaning | Example Boundary |
| --- | --- | --- |
| `available` | Field exists, source and timestamp are explainable, and the current path can use it normally. | Real-time quote returns price and source; historical daily bar window meets calculation needs. |
| `missing` | The current path needs the field, but it is actually not retrieved or is empty. | DB lacks recent daily bars, and normal analysis enters the `data_missing` result. |
| `not_supported` | The current market, data source, or path does not support the field, which should not be misreported as an error. | Certain markets lack chip distributions or capital flows. |
| `fallback` | The preferred source is unavailable, and a backup source or old path was used. | Portfolio price falls back from real-time quote to historical closing price. |
| `stale` | Field exists, but time freshness is insufficient. | `price_stale` / `fx_stale` in portfolio valuations. |
| `estimated` | Field is an estimated value and should not be treated as a complete fact. | Generating technical estimates after filling in today's bar with real-time prices intraday. |
| `partial` | The data block is partially available and partially missing. | Market traffic lights `data_quality=partial` or tools returning `partial_cache`. |
| `fetch_failed` | The current path confirms it attempted to fetch, but this specific fetch failed. | `fundamental_context.status == "failed"` maps to a fundamental block fetch failure. |

## Existing Status Mappings

The repository already has quite a few status terms. P0 only establishes mapping or non-mapping relations, avoiding mixing business outcome statuses into field quality enums in the future.

| Existing Term or Field | Current Location | Suggested Relation | Explanation |
| --- | --- | --- | --- |
| `data_missing` | Normal analysis missing history data results | Maps to `missing` | This is a core input missing, not a business success state. |
| `cache_hit` / `partial_cache` | Agent historical data tool | `partial_cache` can map to `partial` | `cache_hit` is source/cache metadata, not a quality status. |
| `source` / `data_source` / `realtime_source` | Data sources, alerts, context snapshots | Does not map | These are source metadata, which should be saved alongside field quality status. |
| `price_source=missing` | Portfolio snapshot | Maps to `missing` | Indicates that the valuation price is unavailable. |
| `price_stale` / `fx_stale` | Portfolio snapshot | Maps to `stale` | Keep the original fields as business metadata. |
| `triggered` / `skipped` / `degraded` / `failed` | Alert evaluation and recording | Does not map | These are rule evaluation or recording outcomes, not field-level quality statuses. |
| `insufficient_data` / `completed` / `error` | Backtest service | Does not map | This is backtest execution status; trigger reasons can be explained in the pack summary. |
| `sent` / `no_channel` / `partial_failed` / `all_failed` | Notification sending | Does not map | This is the notification delivery result, which cannot infer analysis input quality. |
| `data_quality=ok/partial/unavailable` | Market traffic lights | `partial` can be mapped; `unavailable` maps to `missing` or `not_supported` depending on field context | P0 does not include market traffic lights in the first-version single-stock pack. |
| `fetch_failed` | Data quality subdivision | P5 maps to `fetch_failed` | Used only when an existing artifact explicitly failed, not representing the failure of the entire analysis. |

## Seven Pipelines Assessment

### Normal Analysis

The normal analysis main pipeline assembles inputs in `src/core/pipeline.py`: first reading `storage.get_analysis_context()`, then supplementing with real-time quotes, chip distribution, trend analysis, news, fundamentals, and report language according to availability, and finally handing it over to `src/analyzer.py` to render the prompt. The current overlap is mainly that real-time fields exist simultaneously in `enhanced_context.realtime`, `realtime_quote_raw`, and report metadata; in naming, there are various source fields like `source`, `data_source`, and `realtime_source`.

The first-version pack can extract single-stock core identity, quotes, daily bars, technical indicators, news, fundamentals, and data quality summaries from the normal analysis path; P0 does not change `_enhance_context()`, `_build_context_snapshot()`, or the analyzer prompt.

### Agent

The Agent has three layers of data planes that need to be recorded separately. The Agent path in `src/core/pipeline.py` constructs `initial_context`, which consistently contains `fundamental_context`, and adds `trend_result` when available, eventually persisting it as the `context_snapshot` of the Agent path. `AgentExecutor._build_user_message()` only applies to `AGENT_ARCH=single`, and the first-round message only explicitly injects retrieved contexts like `realtime_quote`, `chip_distribution`, and `news_context`, without explicitly injecting `fundamental_context` or `trend_result`. `AgentOrchestrator._build_context()` applies to `AGENT_ARCH=multi`, and can pre-inject `realtime_quote`, `daily_history`, `chip_distribution`, `trend_result`, and `news_context`, which enter the `AgentContext` fields and are injected as pre-fetched data into stage agent messages; however, the orchestrator does not pre-inject `fundamental_context`. `trend_result` does not naturally exist, depending on whether the caller passes it in.

Agent tools will also independently call tools like `get_realtime_quote`, `get_daily_history`, `get_chip_distribution`, `get_analysis_context`, and `get_stock_info`, which easily causes duplicate requests with the pre-fetched normal analysis data. The current pack generation only reuses the daily bar availability status of `storage.get_analysis_context()` after the Agent history pre-fetch, without reusing or exposing the complete tool-level pack cache; P5 will decide whether to perform deeper data quality scoring and tool cache reuse.

### Alerts

The alert pipeline evaluates rules, records trigger history, and distributes notifications in `src/services/alert_worker.py`. Specific field semantics are detailed in [Real-time Alert Center](alerts.md). Alert statuses like `triggered`, `skipped`, `degraded`, and `failed` are rule evaluation or recording statuses, and cannot be directly written into field quality enums.

The first-version pack does not include alert rule evaluation as input data blocks; alerts will subsequently only consume the field quality summary of the pack, such as whether core quotes fall back, are stale, or are partial.

### Portfolio

The portfolio snapshot aggregates accounts, positions, costs, prices, exchange rates, and risk inputs in `src/services/portfolio_service.py`, and the API output structure is in `api/v1/schemas/portfolio.py`. Fields like `price_source`, `price_provider`, `price_date`, `price_stale`, `price_available`, and `fx_stale` already exist.

The first-version pack can record "holding status, account summary, cost, quantity, position size, unrealized PnL, and price/exchange rate stale summaries", but does not include transaction logs, cash flows, corporate actions, or complete account privacy data.

### Backtesting

The backtest service consumes historical analysis records and daily K-line data in `src/services/backtest_service.py` and `src/repositories/backtest_repo.py`. The existing `parse_analysis_date_from_snapshot()` relies on `analysis_history.context_snapshot.enhanced_context.date` to parse the analysis date.

P0 must mark `enhanced_context.date` as a compatibility boundary. Subsequent packs can add clearer date fields, but cannot delete or rename the date location in current historical snapshots without migration.

### History

History details return fields like `raw_result`, `news_content`, and `context_snapshot` in `src/services/history_service.py`, `api/v1/endpoints/history.py`, and `api/v1/schemas/history.py`. Synchronous analysis/status responses also read `context_snapshot.enhanced_context`, `realtime_quote_raw`, and fundamental fallbacks in `api/v1/endpoints/analysis.py`.

P0 only records the history consumption plane. The complete pack should not be made public to history details or public APIs by default; if P4 needs to display it subsequently, it should prioritize exposing summaries, sources, and degradation descriptions.

### Notifications

The notification pipeline consumes outputs like `AnalysisResult`, dashboard, market snapshot, and data_sources in `src/notification.py`, and records delivery statuses like `sent`, `no_channel`, `partial_failed`, and `all_failed`; channel configurations and boundaries are detailed in [Notification Baseline](notifications.md).

Notifications are not the factual data layer, and delivery failures should not be mistakenly written as input quality failures. Subsequently, it should only consume pack summaries when necessary, such as "real-time quote degraded", "fundamentals missing", or "insufficient news sources".

## Source Anchors

| Domain | Anchor |
| --- | --- |
| Normal Analysis | `src/core/pipeline.py`, `src/storage.py`, `src/analyzer.py` |
| Agent | `src/agent/orchestrator.py`, `src/agent/executor.py`, `src/agent/tools/data_tools.py` |
| Alerts | `src/services/alert_worker.py`, `docs/alerts.md` |
| Portfolio | `src/services/portfolio_service.py`, `api/v1/schemas/portfolio.py` |
| Backtesting | `src/services/backtest_service.py`, `src/repositories/backtest_repo.py` |
| History | `src/services/history_service.py`, `api/v1/endpoints/history.py`, `api/v1/endpoints/analysis.py`, `api/v1/schemas/history.py` |
| Notifications | `src/notification.py`, `docs/notifications.md` |

## Compatibility and Security Boundaries

- `analysis_history.context_snapshot.enhanced_context.date` is the current compatibility point for backtest date parsing, which P1/P2 cannot break without migration.
- The complete pack is not exposed to history, API, Web, or notifications by default; P4/P5 only exposes the low-sensitivity summary of `analysis_context_pack_overview`, source, fallback, stale, missing reason, block status count, and `data_quality` low-sensitivity scores.
- Pack, logs, historical snapshots, and API responses must not record API keys, tokens, cookies, full webhook URLs, email passwords, private environment variables, or other credentials.
- Quality metadata like `source`, `timestamp`, `fallback`, `stale`, and `partial` are only used to explain input limits, not to block analysis, unless the existing core path is already fail-fast.
- Intraday / pre-market phase awareness in #1386 is an important background for subsequent `phase` / `data_quality` fields; P0 only records the relationship and does not integrate it with the runtime.
