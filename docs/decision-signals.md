# DecisionSignal Topic

This page focuses on #1390 P7, explaining how DSA consolidates AI suggestions from individual stock analysis, Agents, alerts, and portfolio risks into queryable, feedback-supported, and back-testable `DecisionSignal` assets. It is a structured index on top of reports and does not replace Markdown reports, `operation_advice`, three-state `decision_type`, alert rules, or real trading systems.

## Boundaries of Capabilities

- `DecisionSignal` only records suggestions, evidence summaries, risks, observation conditions, lifecycles, and sources; it does not execute orders or adjust positions.
- Failures in writing, extraction, alert signal association, or notification delivery will not block the main analysis, alert triggers, or report saving.
- P7 does not add new APIs, database fields, environment variables, config registry entries, or `.env.example` content.
- There is currently no `DECISION_SIGNAL_*` switch; disabling or rolling back the signal feature is done by reverting the corresponding code.

## Fields and Enums

The core fields are defined by [api/v1/schemas/decision_signals.py](file:///home/khan/apps/daily_stock_analysis/api/v1/schemas/decision_signals.py), mainly including:

- Identity and Source: `stock_code`, `stock_name`, `market`, `source_type`, `source_agent`, `source_report_id`, `trace_id`, `trigger_source`.
- Suggestion Semantics: `action`, `action_label`, `confidence`, `score`, `horizon`, `market_phase`, `plan_quality`, `status`.
- Plan and Explanation: `entry_low`, `entry_high`, `stop_loss`, `target_price`, `invalidation`, `watch_conditions`, `reason`, `risk_summary`, `catalyst_summary`.
- Evidence and Quality: `evidence`, `data_quality_summary`, `metadata`.
- Lifecycle: `expires_at`, `created_at`, `updated_at`.

Enum Values:

| Field | Values |
| --- | --- |
| `market` | `cn`, `hk`, `us`, `jp`, `kr`, `tw` |
| `source_type` | `analysis`, `agent`, `alert`, `market_review`, `manual` |
| `market_phase` | `premarket`, `intraday`, `lunch_break`, `closing_auction`, `postmarket`, `non_trading`, `unknown` |
| `action` | `buy`, `add`, `hold`, `reduce`, `sell`, `watch`, `avoid`, `alert` |
| `horizon` | `intraday`, `1d`, `3d`, `5d`, `10d`, `swing`, `long` |
| `plan_quality` | `complete`, `partial`, `minimal`, `unknown` |
| `status` | `active`, `expired`, `invalidated`, `closed`, `archived` |

The Web interface must map these wire values to user-readable labels of the current UI language; API responses continue to retain the original enum values.

## Lifecycle, Deduplication, and Status

[src/services/decision_signal_service.py](file:///home/khan/apps/daily_stock_analysis/src/services/decision_signal_service.py) is the main entry point for the signal lifecycle:

- `horizon` and `expires_at` take precedence when explicitly passed.
- If `horizon` is not passed, it defaults to `intraday` for `alert` or during pre-market, intraday, lunch break, or closing auction phases; and defaults to `3d` for post-market, non-trading hours, unknown phases, or when the phase is missing.
- For `intraday`, the expiration time prioritizes reading the low-sensitivity `metadata.market_phase_summary.minutes_to_close/minutes_to_open`; if missing, it falls back to the market TTL.
- `expired`, `invalidated`, `closed`, and `archived` statuses cannot be directly restored to `active` via `PATCH /status`.
- Same-source deduplication prioritizes using `(source_report_id, source_type, market, stock_code, action, horizon, market_phase)`; when there is no report but a `trace_id` is present, deduplication is performed at the trace dimension.
- A new conflicting active signal will mark the old active signal as `invalidated` and write the invalidation source to the metadata.

## API

The current public interfaces are described by [api/v1/endpoints/decision_signals.py](file:///home/khan/apps/daily_stock_analysis/api/v1/endpoints/decision_signals.py) and `docs/architecture/api_spec.json`:

- `POST /api/v1/decision-signals`: Create or deduplicate by same-source key, returning `{ item, created }`.
- `GET /api/v1/decision-signals`: Paginated query, supporting filters for market, stock, action, phase, source, status, time range, and holdings.
- `GET /api/v1/decision-signals/{signal_id}`: Query a single signal.
- `PATCH /api/v1/decision-signals/{signal_id}/status`: Update status and optional metadata.
- `GET /api/v1/decision-signals/latest/{stock_code}`: Query the latest active signal of a stock.
- `POST /api/v1/decision-signals/outcomes/run`: Explicitly trigger back-test evaluation.
- `GET /api/v1/decision-signals/outcomes`, `GET /api/v1/decision-signals/outcomes/stats`, `GET /api/v1/decision-signals/{signal_id}/outcomes`: Query back-test results and statistics.
- `GET/PUT /api/v1/decision-signals/{signal_id}/feedback`: Query or submit useful / not useful feedback.

These interfaces inherit the existing `/api/v1/*` admin authentication; when `ADMIN_AUTH_ENABLED=true`, a valid admin session cookie is required.

## Web Interface

The Web entry point is located at `/decision-signals`:

- Defaults to querying `status=active`.
- Supports filtering by market, stock code, action, market phase, source, source report ID, and status.
- The market filter is already supported in both the API/service layer and Web front-end for `cn/hk/us/jp/kr/tw`; front-end localization labels for `jp/kr/tw` are complete; `tw` signals can be written via the API, queried by `market=tw`, and selected as Taiwan stocks (tw) via the market filter on the Web DecisionSignal page; the alert (market red/green traffic lights) market remains cn/hk/us.
- The details drawer displays action, status, score, confidence, horizon, plan quality, market phase, price plan, risks, observation conditions, evidence, data quality, and metadata.
- The Web interface can only mark signals as `closed`, `invalidated`, or `archived`, and does not provide restoration from terminal states back to active.
- Historical report details no longer embed the `source_type=analysis` signal associated with the report, nor does opening the report details trigger a query for `source_report_id` signals; to view report source signals, go to the `/decision-signals` page to filter precisely by source report ID, or open the `/decision-signals?sourceReportId=<recordId>` deep link. This filter and deep link both use precise querying with `source_type=analysis + source_report_id` to preserve the best-effort lazy backfill entry point of old reports.
- The holdings page asynchronously queries the latest active signal for each unique holding; a query failure for a single stock only displays a degraded tip and does not block the portfolio snapshot or other holding signals.

All user-visible enums must use i18n tags; technical IDs, stock codes, API field names, env keys, and URL examples can remain in English.

## Alerts, Notifications, and Portfolio Risk

- Stock-level real alert triggers will prioritize associating with the latest active signal of the same symbol, and write the low-sensitivity `decision_signal_summary` into `alert_triggers.diagnostics`.
- When there is no active signal, the alert worker only creates a minimal `source_type=alert/action=alert` signal.
- The `trace_id=alert-rule-<hash>` of alert signals is only used for best-effort deduplication of same-source retries and does not overwrite the active signal itself.
- Notifications only reference public summary fields: `action`, `horizon`, `reason`, `watch_conditions`, `risk_summary`, `source_report_id`.
- Notifications must not output signal `metadata`, `evidence`, raw diagnostics, webhook URLs, tokens, or cookies.
- The `decision_signal_risk` of `GET /api/v1/portfolio/risk` only counts active `sell/reduce/alert` signals in the current holdings; it fails open if the query fails.

For more alert and notification details, see [docs/alerts.md](file:///home/khan/apps/daily_stock_analysis/docs/alerts.md) and [docs/notifications.md](file:///home/khan/apps/daily_stock_analysis/docs/notifications.md).

## Back-Test Evaluation and Feedback

P5 saves user feedback and back-test results through sidecar tables without expanding the main `decision_signals` table:

- `decision_signal_feedback` stores the latest `useful|not_useful` feedback, optional reasons/notes, and source for each signal.
- `decision_signal_outcomes` stores back-test evaluation results idempotently by `(signal_id, horizon, engine_version)`.
- The current `engine_version=decision-signal-v1`.
- Back-test evaluation only supports daily-verifiable `1d/3d/5d/10d`; `intraday/swing/long`, non-directional actions, missing prices, or insufficient forward bars will write `eval_status=unable` with a clear `unable_reason`.
- The evaluation freezes statistical dimensions such as action, market, market_phase, source_type, source_agent, plan_quality, data_quality_level, holding_state, etc.; historical statistics do not rely on subsequent live joins.

## Data Masking and Low-Sensitivity Boundaries

Signal writing and status updates use `sanitize_decision_signal_text()` and `sanitize_decision_signal_payload()` in [src/utils/sanitize.py](file:///home/khan/apps/daily_stock_analysis/src/utils/sanitize.py):

- Text fields, JSON fields, and short display texts will be masked before writing.
- It covers sensitive keys, Bearer, Authorization/Cookie headers or assignments, token-like strings, webhook URLs, userinfo in URLs, and URLs with sensitive query/fragment parameters.
- Standard evidence URLs are preserved to ensure traceability of sources.
- `trace_id` is an identity field for same-source deduplication; if it contains credentials that would be masked, the API rejects the request instead of saving an identity value broken by redaction.
- The Web JSON display only shows data already masked by the backend and should not reassemble raw diagnostics or configuration values.

The global acceptance for P7 is to verify that the signal pool, notification summaries, and Web displays do not leak sensitive information such as tokens, cookies, webhook URLs, API keys, or email passwords.

## Migration and Rollback

This feature completed the required tables and sidecar structures in P1-P6; P7 does not add new migrations.

Migration Notes:

- No new `.env`, `.env.example`, or Web settings are required after upgrading.
- Old historical reports will not be backfilled in batches. Lazy backfilling is triggered on a best-effort basis only when the signal list API is explicitly called, or when a precise query of `source_type=analysis + source_report_id` is triggered by source report ID on the Web AI Suggestion page and yields no hits.
- Existing `decision_signals`, feedback, and outcome data remain compatible.

Rollback Notes:

- There is currently no `DECISION_SIGNAL_*` switch; the rollback method to disable signal extraction/writing is to revert the related code.
- After rollback, the main processes of normal report saving, alert triggering, notification delivery, and portfolio risk will continue to run along existing paths.
- Rollback will not automatically delete historical `decision_signals`, `decision_signal_feedback`, or `decision_signal_outcomes` data; if cleanup is required, the maintainer should formulate a separate data cleanup strategy.
