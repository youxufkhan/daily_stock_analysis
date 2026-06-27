# Real-Time Alert Center

This document records the operational baseline, data contracts, phased implementation scopes, and compatibility boundaries of the Alert Center for Issue #1202.

## Current Baseline

Current runtime alerts are uniformly scheduled by the background worker in `src/services/alert_worker.py`. The underlying rule evaluation reuses the EventMonitor rule models in `src/services/alert_service.py` and `src/agent/events.py`.

- Configuration entry points: `AGENT_EVENT_MONITOR_ENABLED`, `AGENT_EVENT_MONITOR_INTERVAL_MINUTES`, `AGENT_EVENT_ALERT_RULES_JSON`.
- Execution entry point: `main.py` registers the `agent_event_monitor` background task in schedule mode; the background worker reads persisted active rules in each round and continues to remain compatible with the legacy `AGENT_EVENT_ALERT_RULES_JSON`.
- Notification delivery: After triggering, it reuses `NotificationService.send(..., route_type="alert")` and continues to respect the alert routing configuration of the notification gateway.
- Web/System configuration validation: `src/services/system_config_service.py` performs JSON and rule semantic validation on `AGENT_EVENT_ALERT_RULES_JSON`.

The current runtime supports three types of rules:

| `alert_type` | Direction Field | Threshold Field | Current Semantics |
| --- | --- | --- | --- |
| `price_cross` | `direction`: `above` / `below` | `price` | Real-time price crosses above or below a fixed price |
| `price_change_percent` | `direction`: `up` / `down` | `change_pct` | Real-time change percentage reaches a specified percentage |
| `volume_spike` | - | `multiplier` | Latest trading volume exceeds a specified multiple of the average volume of the past 20 days |

Types such as `sentiment_shift`, `risk_flag`, and `custom` only serve as placeholders for future extension; the current runtime does not accept these types as executable rules.

## Legacy Configuration Compatibility

`AGENT_EVENT_ALERT_RULES_JSON` continues to be retained as a legacy runtime rule source, and will not be automatically migrated, deleted, overwritten, or modified for existing user `.env` / Web configurations.

- An empty string or an empty array indicates that legacy rules are not configured; the schedule mode will still register the background worker so that persisted active rules created by the API subsequently can be evaluated without requiring a restart.
- Strict validation is executed when saving Web/System configurations. Invalid JSON, missing fields, illegal directions, illegal thresholds, or unsupported rule types should all return configuration errors.
- When loading at runtime, individual invalid rules are allowed to be skipped, and the remaining valid rules will continue to work, preventing a single configuration from breaking the entire schedule process.
- The current worker uses an in-process fingerprint to avoid repeated pushes under continuous trigger conditions; this is not the Alert Center cooldown model, nor does it provide cross-process or post-restart cooldown status.

## Data Contracts

The following contracts are used to align subsequent P1+ API, worker, Web, and storage implementations. P0 only defines fields and semantic boundaries and does not represent that these persisted entities currently exist.

### `alert_rule`

Manageable alert rules.

| Field | Description |
| --- | --- |
| `id` | Rule ID; legacy JSON rules do not have a persisted ID in P0 |
| `name` | User-readable name; generated from the rule type and target when not provided |
| `target_scope` | Target scope, e.g., single symbol, watchlist, portfolio, market |
| `target` | Target subject or target reference, e.g., stock code, watchlist ID, portfolio ID |
| `alert_type` | Rule type; P1 initially only allows `price_cross`, `price_change_percent`, `volume_spike` |
| `parameters` | Rule parameters, e.g., `direction`, `price`, `change_pct`, `multiplier` |
| `severity` | Alert severity, e.g., info, warning, critical |
| `enabled` | Whether enabled |
| `cooldown_policy` | Cooldown policy; P0 only defines fields, and P4 implements execution semantics |
| `notification_policy` | Notification policy; default to reusing the alert routing of `NotificationService` |
| `source` | Creation source, e.g., legacy_env, web, api, import |
| `created_at` / `updated_at` | Creation and update times |

### `alert_trigger`

An actual or recordable rule trigger.

| Field | Description |
| --- | --- |
| `id` | Trigger record ID |
| `rule_id` | Corresponding rule ID; legacy env rules can record temporary references |
| `target` | Actual triggered target |
| `observed_value` | Observed value, e.g., current price, change percentage, volume multiple |
| `threshold` | Trigger threshold |
| `reason` | Readable trigger reason |
| `data_source` | Data source or provider |
| `data_timestamp` | Data time; must not be forged as the current time if missing |
| `triggered_at` | Trigger time |
| `status` | Trigger status, e.g., triggered, skipped, degraded, failed |
| `diagnostics` | Desensitized diagnostic information |

### `alert_notification`

A notification attempt corresponding to a trigger.

| Field | Description |
| --- | --- |
| `id` | Notification attempt ID |
| `trigger_id` | Corresponding trigger record ID |
| `channel` | Notification channel |
| `attempt` | Number of attempt |
| `success` | Whether successful |
| `error_code` | Structured error code |
| `retryable` | Whether retry is recommended |
| `latency_ms` | Latency |
| `diagnostics` | Desensitized send diagnostics, must not contain tokens, full webhook URLs, email passwords, or bot secrets |
| `created_at` | Attempt time |

### `alert_cooldown`

Cooldown status in the dimension of rules or targets.

| Field | Description |
| --- | --- |
| `rule_id` | Corresponding rule ID |
| `target` | Cooldown target |
| `severity` | Optional severity dimension |
| `last_triggered_at` | Most recent trigger time |
| `cooldown_until` | Cooldown deadline |
| `reason` | Cooldown reason |
| `state` | Current state, e.g., active, expired |
| `updated_at` | Update time |

## Storage Scheme Evaluation

The repository currently has an SQLite storage layer and repository/service layering:

- `src/storage.py` manages SQLite connections, SQLAlchemy ORM models, and `DatabaseManager`.
- `src/repositories/` houses the data access layer, e.g., `PortfolioRepository`.
- `src/services/` houses the business service layer, e.g., `PortfolioService`, `PortfolioRiskService`.
- The default database path follows the existing configuration, typically falling under `data/stock_analysis.db`.

When implementing alert persistence in P1/P2, it is recommended to prioritize reusing the above patterns: define the alert ORM model in the storage layer, encapsulate CRUD and queries in the repository layer, and handle rule validation, evaluation state, notification results, and cooldown semantics in the service layer. P0 does not create new tables or change the existing database.

If a subsequent PR requires schema changes, the following must be provided simultaneously:

- Idempotent initialization: Repeated startups or repeated executions of initialization must not destroy existing data.
- Backward compatibility: The absence of alert center configuration does not affect daily analysis, stock inquiries, notifications, market reviews, and portfolio holdings features.
- Rollback instructions: The minimal rollback method at least includes reverting the PR; if new tables or indexes are created, specify whether to keep the data and how to manually clean them up.
- Data migration boundaries: Do not automatically migrate, delete, or overwrite `AGENT_EVENT_ALERT_RULES_JSON` unless the user explicitly executes an import action.

## P1 Alert API MVP

P1 adds new backend Alert API and schemas, locking in the minimal API contract of the alert center, without integrating Web pages or the background worker.

- New API file: `api/v1/endpoints/alerts.py`.
- New schema file: `api/v1/schemas/alerts.py`.
- API Scope:
  - `GET /api/v1/alerts/rules`
  - `POST /api/v1/alerts/rules`
  - `GET /api/v1/alerts/rules/{rule_id}`
  - `PATCH /api/v1/alerts/rules/{rule_id}`
  - `DELETE /api/v1/alerts/rules/{rule_id}`
  - `POST /api/v1/alerts/rules/{rule_id}/enable`
  - `POST /api/v1/alerts/rules/{rule_id}/disable`
  - `POST /api/v1/alerts/rules/{rule_id}/test`
  - `GET /api/v1/alerts/triggers`
  - `GET /api/v1/alerts/notifications`
- The first version of rules still only supports `price_cross`, `price_change_percent`, `volume_spike`; future types like `sentiment_shift`, `risk_flag`, `custom` return a structured unsupported error.
- The `test` endpoint only performs a one-time dry-run evaluation, does not send notifications, and does not write to actual trigger records or notification attempts.
- `cooldown_policy` / `notification_policy` are only reserved fields in P1: the API can store and return these opaque configurations but does not execute cooldown or custom notification semantics.
- API responses must be desensitized, and must not echo tokens, full webhook URLs, email passwords, cookies, or bot secrets.
- `AGENT_EVENT_ALERT_RULES_JSON` continues to be retained as the legacy configuration entry point; P1 does not automatically migrate, delete, overwrite, or rewrite legacy configurations.

P1 does not do:

- Add no new Web alert center pages, routes, or sidebar entries.
- Do not let the schedule worker load persisted active rules, and do not implement merging/de-duplication of persisted rules with legacy JSON.
- Do not implement actual `alert_trigger` / `alert_notification` writing; P1 only provides query interfaces and table structures.
- Do not implement `alert_cooldown` execution semantics.
- Do not implement MACD, KDJ, CCI, RSI, portfolio risk, or Market Light alert rules.

## P2 Alert Evaluation Worker

P2 switches the schedule runtime from one-time construction of legacy `EventMonitor` at startup to evaluating persisted active rules and legacy JSON rules by the background worker in each round.

- `AGENT_EVENT_MONITOR_ENABLED` continues to act as the master switch, and the background task name remains `agent_event_monitor`.
- The worker reads `alert_rules` with `enabled=true` from the DB in each round, and re-parses `AGENT_EVENT_ALERT_RULES_JSON`; new API rules do not require restarting the schedule process.
- DB rules and legacy rules are de-duplicated by `target_scope + target + alert_type + canonical(parameters)`. In case of conflict, DB rules take precedence; legacy configurations are not automatically migrated, deleted, or rewritten.
- Each rule is evaluated independently; an individual failure only writes a `failed` evaluation state, without affecting other rules in the same round or the main analysis process.
- `alert_triggers` are used in P2 to record the minimal evaluation history: `triggered`, `skipped`, `degraded`, `failed`; normal `not_triggered` does not write history, avoiding polling database table bloat.
- Real-time quote missing, field missing, or non-evaluable scenarios record `skipped`; daily data unavailable or structurally incomplete records `degraded`; diagnostic information will be desensitized.
- After triggering, `NotificationService.send(..., route_type="alert")` is still called; the in-process fingerprint only prevents continuous trigger conditions from repeatedly pushing, and does not execute `cooldown_policy`.

P2 does not do:

- Add no new Web alert center pages, routes, or sidebar entries.
- Do not write `alert_notifications`, and do not record per-channel notification attempts.
- Do not implement `alert_cooldown`, `cooldown_policy`, or `notification_policy` execution semantics.
- Do not implement MACD, KDJ, CCI, RSI, portfolio risk, or Market Light alert rules.

## P3 Web Alert Center MVP

P3 adds the `/alerts` Alert Center entry point in the WebUI, letting users manage the current three types of runtime rules without directly editing legacy JSON.

- Sidebar adds a "Alerts" entry point, and the page supports rule listing, pagination, enable/disable filtering, and rule type filtering.
- The rule creation form only supports the `single_symbol` target scope and the three currently executable rule types:
  - `price_cross`: `direction` is `above` / `below`, and fill in `price`.
  - `price_change_percent`: `direction` is `up` / `down`, and fill in `change_pct`.
  - `volume_spike`: fill in `multiplier`.
- Rule operations support enable, disable, delete, and one-time dry-run testing.
- The dry-run test only displays declared fields in `AlertRuleTestResponse`: rule ID, status, whether triggered, observed value, and message; extended diagnostic fields like `threshold`, `data_source`, `data_timestamp` will only be displayed after they are explicitly exposed by the backend schema.
- Trigger history displays `triggered`, `skipped`, `degraded`, `failed` records already written by the P2 worker; normal `not_triggered` still does not write history.
- The notification attempts section only queries the existing `GET /api/v1/alerts/notifications`; since the P2 runtime does not write per-channel notification attempts, it currently usually displays an empty state of "No notification attempt records yet", and does not infer trigger status as notification delivery results.
- The Web page does not expose a legacy `AGENT_EVENT_ALERT_RULES_JSON` editing entry point, and does not automatically migrate, delete, or rewrite legacy configurations.

P3 does not do:

- Add no new or modified backend API, schema, storage, or worker behaviors.
- Do not implement rule editing, target/source advanced filtering, watchlist/portfolio targets, technical indicator rules, or Market Light integration.
- Do not execute `cooldown_policy` / `notification_policy`, and do not write `alert_notifications`.

## P4 Notification Results and Persisted Cooldown

P4 equips actual alert triggers with troubleshooting notification results, and equips persisted rules created via the Alert API with business cooldown states that persist across restarts.

- DB persisted rules' `triggered` history is de-duplicated by `rule_id + target + data_source + data_timestamp` for the same data point: only the earliest `alert_triggers` record is retained for the same trigger event, and repeated polling hits will reuse the existing trigger record; de-duplication is not performed when `data_timestamp` is missing, to avoid mistakenly merging data points that cannot be proven to share the same source. Even if subsequently suppressed by cooldown or notification noise reduction, the corresponding notification attempts or synthetic suppression states are still recorded via `alert_notifications`.
- `alert_notifications` records actual per-channel notification attempts, including `channel`, `success`, `error_code`, `retryable`, `latency_ms`, and desensitized `diagnostics`.
- Non-channel sending states are recorded using synthetic channels:
  - `__cooldown__`: Alert business cooldown suppression, `error_code="cooldown_active"`.
  - `__cooldown_read_failed__`: After reading the persisted cooldown state fails, temporary fallback suppression by the worker process, `error_code="cooldown_read_failed"`.
  - `__noise_suppressed__`: Notification infrastructure noise reduction suppression, `error_code="noise_suppressed"`.
  - `__no_channel__`: The alert route did not hit any available notification channel.
  - `__dispatch__`: Notification scheduling level fallback or exception.
- Cooldown layering:
  - The normal path of DB persisted rules uses `alert_cooldowns` as the alert business cooldown, no longer determined by the worker's in-process fingerprint; only when reading the persisted cooldown state fails, the in-process fingerprint is temporarily used to prevent the same rule from repeatedly pushing in each round during DB anomalies.
  - Legacy `AGENT_EVENT_ALERT_RULES_JSON` rules continue to use the worker's in-process fingerprint and do not write to `alert_cooldowns`.
  - `notification_noise.py` still acts as a global safety net at the notification infrastructure layer; it is not the alert business cooldown, and when suppressed by it, it will not write to or extend `alert_cooldowns`.
- The `cooldown_policy.cooldown_seconds` of DB rules is normalized to a non-negative integer; when missing, the default 24-hour business cooldown is used, and `0` indicates that DB business cooldown is disabled.
- `GET /api/v1/alerts/rules` returns read-only `last_triggered_at` / `cooldown_until` / `cooldown_active` summaries; `cooldown_active` is calculated by the backend using the same cooldown time semantics, and the Web does not parse naive ISO strings locally in the browser to infer state.
- The Web alert center displays the cooldown state and notification results as read-only, and does not provide a cooldown policy editing form.

P4 does not do:

- Add no new technical indicators, holdings, watchlists, portfolio, watchlist, or Market Light alert rules.
- Do not implement target-level cross-rule merged cooldown; target-level merging is deferred to the portfolio holdings/market integration phase.
- Do not rewrite the notification channel gateway; `NotificationService.send()` continues to maintain boolean return compatibility, and structured results are provided via newly added compatible interfaces.
- Do not automatically migrate, delete, or rewrite legacy `AGENT_EVENT_ALERT_RULES_JSON`.

## P5 Technical Indicator Rules

P5 adds daily technical indicator rules in the existing Alert API, Web alert center, and `src/services/alert_worker.py` evaluation pipeline. Rules are still written to `alert_rules`, and triggering, degradation, failure, notification results, and persisted cooldown continue to reuse the `alert_triggers`, `alert_notifications`, and `alert_cooldowns` semantics of P2-P4.

Supported `alert_type` and `parameters` in P5:

| alert_type | parameters | Trigger Semantics |
| --- | --- | --- |
| `ma_price_cross` | `direction=above|below`, `window` default `20`, integer `[2,250]` | close crosses above/below the MA(window) boundary |
| `rsi_threshold` | `direction=above|below`, `period` default `12`, integer `[2,250]`, `threshold` required and `0..100` | RSI crosses above/below the threshold boundary |
| `macd_cross` | `direction=bullish_cross|bearish_cross`, `fast_period=12`, `slow_period=26`, `signal_period=9`, all `[2,250]` and `fast_period < slow_period` | DIF/DEA golden cross/dead cross boundary |
| `kdj_cross` | `direction=bullish_cross|bearish_cross`, `period=9`, `k_period=3`, `d_period=3`, all `[2,250]` | K/D golden cross/dead cross boundary |
| `cci_threshold` | `direction=above|below`, `period` default `14`, integer `[2,250]`, `threshold` required and finite numeric | CCI crosses above/below the threshold boundary |

Evaluation Rules:

- The first version uniformly uses daily close and does not do minute bars.
- Boundary triggering only compares the most recent two closed daily bars; if the boundary is not crossed but the current level already satisfies the threshold, it still returns `not_triggered`, preventing rules from misreporting historical states as new triggers on the first day of creation.
- Boundary triggering includes cases where the previous bar was exactly equal to the threshold or zero line: `above` / `bullish_cross` uses `prev <= threshold < current`, and `below` / `bearish_cross` uses `prev >= threshold > current`.
- Partial bar only uses server local timezone heuristics: when the current local time is earlier than 16:00, the last row of data is conservatively discarded if its date equals local today or its date cannot be determined; it does not distinguish between A-share, HK-share, and US-share market timezones or trading calendars. The market phase baseline in Issue #1386 P0 is temporarily not integrated with technical indicator rules, and precise determination of alert partial bars is deferred to a subsequent stage.
- `src/services/alert_indicators.py` self-normalizes OHLCV and calculates MA, RSI, MACD, KDJ, and CCI, and does not rely on MA5/MA10/MA20 pre-computed by fetchers.
- RSI uses Wilder's EMA / SMMA: `avg_gain = gain.ewm(alpha=1/period, adjust=False).mean()`, and `avg_loss` is calculated similarly, without using rolling SMA.
- MACD uses `EMA(fast_period) - EMA(slow_period)` to get DIF, and DEA is the `EMA(signal_period)` of DIF; golden cross/dead cross compares DIF-DEA crossing boundary relative to 0.
- KDJ uses the highest/lowest price of the past `period` days to calculate RSV, and gets K/D through EMA with `alpha=1/k_period` and `alpha=1/d_period`; golden cross/dead cross compares K-D crossing boundary relative to 0.
- CCI uses the typical price `(high + low + close) / 3`, and calculates `(TP - MA(TP)) / (0.015 * mean_deviation)` based on `period` day mean and mean absolute deviation.
- `compute_required_bars(alert_type, params)` defines the minimum valid closed bars: MA=`window+1`, RSI=`period+1`, MACD=`slow_period+signal_period+1`, KDJ=`period+k_period+d_period+1`, CCI=`period+1`.
- The number of days pulled uses `requested_days = min(max(required_bars * 3, required_bars + 30), 365)`; the API will reject combination cycles with `required_bars > 365`, avoiding creating rules that permanently lack sufficient samples; the same worker round caches daily data by `(stock_code, requested_days)` and releases it at the end of the round.
- Missing data, missing columns, or valid samples less than `required_bars` writes `degraded`; data source anomalies follow `volume_spike` semantics to return `evaluation_error` / `failed` and do not send notifications.

Compatibility boundary:

- `AGENT_EVENT_ALERT_RULES_JSON` remains the legacy JSON path, supporting only the three types of rules: `price_cross`, `price_change_percent`, `volume_spike`; P5 technical indicators are only created via the Alert API / Web.
- Do not extend legacy `AlertType` or `_RUNTIME_SUPPORTED_ALERT_TYPES` in `src/agent/events.py`.
- P5 creation/update parameter errors follow the existing Alert API error contract: HTTP 400 + `validation_error`; unsupported types return HTTP 400 + `unsupported_alert_type`.
- The Web alert center only extends the existing creation form, list display, type filtering, and dry-run testing, and does not add a rule editor; dry-run testing does not write to trigger history, and the API response still follows the three states of `triggered` / `not_triggered` / `evaluation_error`, while the `degraded` state written by the worker is viewed through trigger history.
- After rolling back the P5 PR, the technical indicator rule records created in the database will be preserved; the old code will skip when encountering an unsupported `alert_type` during the worker loading stage, without affecting the continued execution of the legacy three types of rules. If cleanup is needed, the maintainer should manually delete the relevant `alert_rules` records after confirmation.

P5 does not do:

- Do not support MACD histogram expansion/contraction.
- Do not support KDJ overbought/oversold area rules.
- Do not support MA and MA double moving average crossover.
- Do not support minute lines, precise market calendar determination, or precise multi-market timezone partial bars.
- Do not support legacy `AGENT_EVENT_ALERT_RULES_JSON` technical indicator rules.
- Do not introduce DSL, rule engines, new database tables, or technical indicator rule engines within the analysis report pipeline.

## P6 Portfolio and Watchlist Integration

P6 adds three new target scopes in the existing Alert API, Web alert center, and `src/services/alert_worker.py` evaluation pipeline: `watchlist`, `portfolio_holdings`, and `portfolio_account`. Rules are still written to `alert_rules`, and triggering, degradation, failure, notification results, and persisted cooldown continue to reuse the `alert_triggers`, `alert_notifications`, and `alert_cooldowns` semantics of P2-P4 without adding tables or migrations.

### P6 scope/type Matrix

| `target_scope` | `target` | Allowed `alert_type` | Evaluation Method |
| --- | --- | --- | --- |
| `single_symbol` | Stock code | P1 three price/volume rules + P5 technical indicators | Single rule, single target |
| `watchlist` | `default` | P1 three price/volume rules + P5 technical indicators | Refresh and read the current `STOCK_LIST` each round, expanding by stock code |
| `portfolio_holdings` | `all` or active account ID | P1 three price/volume rules + P5 technical indicators | Expand symbols from non-zero holdings in portfolio snapshot, de-duplicating by symbol |
| `portfolio_account` | `all` or active account ID | `portfolio_stop_loss`, `portfolio_concentration`, `portfolio_drawdown`, `portfolio_price_stale` | Account-level risk evaluation, not expanded to single targets |

When creating/updating rules, `watchlist` / `portfolio_holdings` do not validate the parent `target` as a stock code; `portfolio_account` bans price/volume/technical indicator types; `portfolio_holdings` and `portfolio_account` validate that the account exists and is active when `target=<id>`, returning HTTP 400 + `validation_error` if it does not exist. legacy `AGENT_EVENT_ALERT_RULES_JSON` does not support watchlist, portfolio, or technical indicator extensions, continuing to only support `price_cross`, `price_change_percent`, `volume_spike` for `single_symbol`.

### Target Identity Contract

P6 separates displayable targets from persistable targets:

| Scenario | `effective_target` | `display_target` |
| --- | --- | --- |
| `single_symbol` | `<symbol>` | `<symbol>` |
| `watchlist` expands sub-targets | `<symbol>` | `Watchlist - <symbol>` |
| `portfolio_holdings` expands sub-targets | `<symbol>` | `Holding - <symbol>` |
| `portfolio_account target=all` | `account:all` | `All Accounts` |
| `portfolio_account target=<id>` | `account:<id>` | `Account <id>` |

- `alert_triggers.target`, `alert_cooldowns.target`, and P4 `rule_id + target + data_source + data_timestamp` de-duplication all use `effective_target`.
- `RuntimeAlertRule.key` uses `{parent_key}|{effective_target}` for expanded sub-targets, preventing the in-process fallback during DB cooldown read failure from suppressing different sub-targets under the same parent rule.
- `display_target` is not written to `alert_triggers.target` and is only used for notification titles, dry-run `target_results`, and Web display.
- P6 does not do cross-rule identical-symbol notification merging; if a stock hits a watchlist sub-rule and an independent `single_symbol` rule simultaneously, it will be recorded and notified independently according to each rule.

### Dry-run Aggregation

- `POST /api/v1/alerts/rules/{rule_id}/test` returns aggregated fields for batch rules: `evaluated_count`, `triggered_count`, `degraded_count`, `skipped_count`, `target_results`.
- The soft cap for expanded targets is 100; targets exceeding the soft cap in dry-run are recorded as `degraded` aggregated results and logged. The worker at runtime only evaluates the first 100 expanded targets and writes a warning, without writing `alert_triggers` history for the overflow itself.
- Dry-run uses restricted concurrent evaluation, with a single target timeout of 10 seconds and a total evaluation timeout of 30 seconds; uncompleted targets are recorded as `skipped`.
- The top-level status is `status=triggered` if any target is triggered; it is `status=not_triggered` if there is no trigger but successful evaluations, skipped, or degraded exist; it returns `evaluation_error` only when expansion fails or all fail.
- Empty watchlist / empty holdings: dry-run returns `not_triggered` and gives `record_status=skipped` in `target_results`; the worker writes `skipped` history.
- `degraded_count` counts entries with `record_status=degraded` in all expanded evaluation results; `target_results` only displays the first 20 entries, sorted with triggered first, followed by degraded/failed, and then sorted by target.

### Portfolio Risk Rules

| `alert_type` | Parameters | Observed Value | Trigger Semantics |
| --- | --- | --- | --- |
| `portfolio_stop_loss` | `mode=near|breach`, default `near` | Maximum `loss_pct` of affected targets | `near` uses `stop_loss.near_alert`, `breach` only counts items with `is_triggered=true`; maximum one trigger per account per round |
| `portfolio_concentration` | - | `concentration.top_weight_pct` | `top_weight_pct >= portfolio_risk_concentration_alert_pct` |
| `portfolio_drawdown` | - | `drawdown.max_drawdown_pct` | Reuses `PortfolioRiskService`'s `drawdown.alert`; `current_drawdown_pct` is written to diagnostics |
| `portfolio_price_stale` | - | Number of holdings with stale/missing prices | Any position with `price_stale=true` or `price_available=false` |

portfolio diagnostics must contain `account_id` (or `all`), `currency`, `as_of`, `price_stale`, `fx_stale`, `data_available`, `top_affected_symbols`. `portfolio_stop_loss`, `portfolio_concentration`, and `portfolio_drawdown` reuse `PortfolioRiskService.get_risk_report()`; `portfolio_price_stale` reuses position price metadata from `PortfolioService.get_portfolio_snapshot()`.

### Web and Cooldown Summary

- The Web creation form adds a target scope selector; `watchlist` / `portfolio_holdings` only show price/volume/P5 technical indicator types, and `portfolio_account` only shows the four types of portfolio risk.
- When loading the account list fails, the form retains the `all` option and displays the error.
- The `cooldown_active` on the rule list is accurate for `single_symbol` and `portfolio_account`; for `watchlist` / `portfolio_holdings`, it is a parent rule summary, not representing the cooldown status of each sub-target, which is subject to the trigger history and `effective_target`.
- The dry-run UI displays aggregation counts and up to 20 `target_results` details.

P6 does not do:

- Do not do P7 Market Light.
- Do not do reminders before earnings days or dividend ex-dividend days; these rules require a stable date contract before starting a follow-up.
- Do not do sector-level concentration alerts; P6 concentration uses symbol-dimension `top_weight_pct`.
- Do not do cross-rule identical-symbol notification merging, minute lines, multi-market timezone precise determination, or legacy JSON extensions.

## Phase Awareness and Public Summary Integration (Refs #1386 P6)

This section describes the alert visibility linkage of #1386 P6, distinct from the "P6 Portfolio and Watchlist Integration" above. This integration does not add alert tables, does not do migration, and does not automatically trigger lightweight LLM analysis; it only writes the shareable phase/pack summaries at the time of triggering into the existing trigger history.

- `AlertTriggerItem` retains the `diagnostics` string and adds derived fields `market_phase_summary`, `analysis_context_pack_overview`, and `analysis_visibility_source`.
- Worker records with actual `status=triggered` will merge sibling key `analysis_visibility` in the JSON diagnostics, containing `market_phase_summary`, `analysis_context_pack_overview`, and `source`. Legacy plain text diagnostics retain their original text, API derived fields return `null`, and source returns `legacy_text`.
- `analysis_visibility_source` takes values of `alert_trigger_market_context`, `analysis_history_snapshot`, `evaluator_snapshot`, `legacy_text`, or `null`.
- Symbol targets construct the phase at triggering using `get_market_for_stock(normalize_stock_code(effective_target))`; `target_scope=market` directly uses `normalize_market_region(target)` and will not infer by treating `cn|hk|us` as stock codes; account levels that cannot uniquely locate the market are allowed to have summaries fall to `unknown`.
- `analysis_context_pack_overview` only comes from evaluators that already have an overview or history snapshots within the last 30 days. Recent history queries reuse candidate variants from the history service code, executing in a best-effort + short in-batch cache manner; missing or parsing failures return `null`, and do not forge packs.
- Alert notifications only output public summaries: phase labels, trigger source, partial-bar warning, data quality level, and the first two limitations. Notifications must not output raw context packs, Prompts, news bodies, full diagnostics JSON, webhook URLs, tokens, or sensitive holdings details.
- Web alert history displays phase badges, data quality levels, and limitations empty states; existing trigger records lacking public summaries will not affect list reading.
- #1390 P6 further reuses `DecisionSignal`: stock-level actual triggers will prioritize associating with the latest active signal of the same target, writing the low-sensitivity `decision_signal_summary` to diagnostics; when there is no active signal, it only creates a minimal `source_type=alert/action=alert` signal. `trace_id=alert-rule-<hash>` is only used for best-effort idempotent de-duplication of homologous retries and does not overwrite active signals; newly created alert signals do not write `market_phase`, preventing the same rule from being repeatedly created across phases. Triggers for `market`, `portfolio_account`, overflows, or those that cannot resolve to specific stocks will not create stock-specific signals.

See the [DecisionSignal Decision Signals Topic](decision-signals.md) for DecisionSignal fields, desensitization, migration, and rollback boundaries.

The user boundary of #1386 P7: Alert linkage only explains the phase and data quality summaries that are already shareable at triggering; it will not automatically launch lightweight intraday LLM analysis, nor will it add alert tables, rule types, environment variables, or migrations. When phased analysis is needed, it should still be triggered via the analysis API / Web manual analysis entry point; alert notifications only retain phase labels, trigger sources, partial-bar warnings, data quality levels, and the first two limitations.

Rolling back this linkage only requires reverting the changes to worker/API/Web; existing `diagnostics.analysis_visibility` will be retained as normal JSON diagnostics, and legacy code will not read this sibling key.

## P7 Market Traffic Light Structured Alerts

P7 adds `target_scope=market` in the existing Alert API, Web alert center, and `src/services/alert_worker.py`, consuming structured `MarketLightSnapshot`, without parsing Markdown, without extending legacy `AGENT_EVENT_ALERT_RULES_JSON`, and without adding tables. Market review history still writes a record to `analysis_history(code=MARKET, report_type=market_review)`; multi-market reviews save the snapshot map of this actual review by region through `context_snapshot.market_light_snapshots`.

### P7 scope/type Matrix

| `target_scope` | `target` | Allowed `alert_type` | Parameters | Trigger Semantics |
| --- | --- | --- | --- | --- |
| `market` | `cn` / `hk` / `us` | `market_light_status` | `statuses=["red","yellow"]`, only allows `red/yellow`, default `["red","yellow"]` | Triggers when the current `MarketLightSnapshot.status` hits the list |
| `market` | `cn` / `hk` / `us` | `market_light_score_drop` | `min_drop > 0` | `prev.score - current.score >= min_drop`, and `prev.trade_date < current.trade_date` |

Scope/type validation is a bidirectional constraint: `target_scope=market` can only use two types of Market Light rules; `market_light_*` rules can also only use `target_scope=market`. `target` will be strictly limited to `cn|hk|us` after `strip().lower()`, and invalid targets return HTTP 400 + `validation_error`.

### `MarketLightSnapshot` Contract

Structured snapshot fields are: `region`, `trade_date`, `status`, `score`, `label`, `temperature_label`, `reasons`, `guidance`, `dimensions`, `data_quality`. `trade_date` is fixed to `MarketOverview.date` in the first version; P7 does not parse provider quote as-of.

`dimensions` use a single source of canonical scorer, and `build_market_light_snapshot()`, market review injection blocks, and alert services do not repeat scoring implementations. `_build_market_temperature()` is just a thin wrapper; traffic light `status` thresholds remain `60/40`, and temperature label thresholds remain `70/55/40`.

| dimension | `available=true` Condition | fallback score |
| --- | --- | --- |
| `breadth` | `has_market_stats && (up_count + down_count) > 0` | `50` |
| `index` | `indices` not empty and at least one `change_pct != None` | `50` |
| `limit` | `has_market_stats && (limit_up_count + limit_down_count) > 0` | `50` |

`data_quality=unavailable` indicates `index.available=false`, and both types of market rules return `skipped` and do not trigger notifications; `partial` indicates that at least one dimension fell back, and `ok` indicates that all three items are available. `market_light_status` can trigger under `ok/partial`; when `partial` triggers, diagnostics must contain `missing_dimensions`. `market_light_score_drop` directly compares canonical aggregate scores; comparisons are still allowed if either side is `partial`, but diagnostics must contain `partial_comparison=true` and `missing_dimensions`.

### Baseline, Trading Day, and De-duplication

- Market review persistence must use the same `MarketOverview` shared with report generation to generate `MarketLightSnapshot`, and secondary quote pulling is prohibited in the persist stage.
- `load_previous_snapshot(region, before_trade_date)` scans `analysis_history(code=MARKET, report_type=market_review)`, skipping legacy records lacking `context_snapshot.market_light_snapshots[region]`, selecting the maximum `snapshot.trade_date` less than `before_trade_date` first, and then taking the latest valid snapshot by `created_at DESC, id DESC` within the same `trade_date`; older trading days backfilled subsequently will not overwrite the correct baseline.
- If the target `trade_date` only has corrupted snapshots, `market_light_score_drop` returns `degraded`, and will not automatically fall back to older trading days for best-effort comparisons.
- The first version of `market_light_score_drop` only does cross-trading-day comparisons; returning `skipped` if there is no previous trading day baseline or if it is the same trading day, and returning `degraded` upon query/parsing exceptions.
- The worker gates the region trading day for `target_scope=market` and respects `TRADING_DAY_CHECK_ENABLED` / `config.trading_day_check_enabled`; evaluations are allowed when check is disabled, and returns `skipped` without pulling current snapshots when check is enabled and the region is not a trading day.
- Trigger history writes `target=<region>`, `observed_value=<score>`, `data_source=market_light`, `data_timestamp=<trade_date 00:00:00>`, and continues to reuse P4 `rule_id + target + data_source + data_timestamp` de-duplication.

### Web and Rollback Boundary

- The Web alert center adds `market` scope, region selection, two types of market rule parameter controls, type filtering, region display, and parameter display; API snake_case mappings use `statuses` and `min_drop`.
- legacy `AGENT_EVENT_ALERT_RULES_JSON` does not support market rules; P7 does not update `.env.example` because no new configuration items are added.
- P7 does not do index declines, sector anomalies, limit up/down structure deterioration, minute lines, precise multi-market timezone quote as-of parsing, nor does it add DSL/rule engines.

## P8 User Configuration and Deployment Boundaries

P8 does not add rule types, APIs, table structures, or worker behaviors; it organizes the capabilities merged in P0-P7 into configuration instructions facing users and deployers. The alert worker is only registered in schedule mode, the core switch remains `AGENT_EVENT_MONITOR_ENABLED`, and the polling interval remains `AGENT_EVENT_MONITOR_INTERVAL_MINUTES`. Notification channels continue to go through alert routing, see `NOTIFICATION_ALERT_CHANNELS` and `route_type=alert` in [Notification Configuration](notifications.md) for details.

### Local Configuration

When running locally with `python main.py --schedule`, `python main.py --serve --schedule`, or equivalent built-in scheduling modes, setting `AGENT_EVENT_MONITOR_ENABLED=true` will start the background alert worker; `AGENT_EVENT_MONITOR_INTERVAL_MINUTES` controls the polling interval.

There are two categories of rule sources:

- Alert API / Web Alert Center persisted rules: Recommended entry point, supports `single_symbol`, `watchlist`, `portfolio_holdings`, `portfolio_account`, `market`, covering real-time prices, change percentages, volume, daily technical indicators, portfolio risks, and market traffic light rules.
- legacy `AGENT_EVENT_ALERT_RULES_JSON`: Only compatible with the three basic rules of `price_cross`, `price_change_percent`, `volume_spike` for `single_symbol`; does not support P5 technical indicators, P6 watchlist/portfolio, or P7 market light. The system does not automatically migrate, delete, or rewrite legacy JSON.

### Docker

The default command of the repository `docker/Dockerfile` is `python main.py --schedule`, so as long as `AGENT_EVENT_MONITOR_ENABLED=true` is configured inside the container, the alert worker will be enabled in schedule mode. Web/API persisted rules depend on the application database; Docker deployments need to retain the `data/` database volume to avoid losing rules, trigger history, notification attempts, and cooldown states after container reconstruction. Legacy JSON is still injected via environment variables and is not a Docker-specific configuration system.

### GitHub Actions

The `.github/workflows/00-daily-analysis.yml` workflow included with the repository is a one-time analysis workflow, actually calling `python main.py`, `python main.py --market-review`, or `python main.py --no-market-review`, and does not run the `--schedule` background alert worker, nor does it map `AGENT_EVENT_*` variables. Simply adding `AGENT_EVENT_MONITOR_ENABLED` or `AGENT_EVENT_ALERT_RULES_JSON` to repository Secrets / Variables will not make the default Actions start continuous alert polling.

If alert polling in GitHub Actions is needed, subsequent individual PRs are required to specify schedule startup methods, env mappings, rule sources, and persistence database strategies; P8 does not change the existing workflow.

### Web and Desktop

The Web alert center `/alerts` is the primary entry point for persisted rules: you can create, toggle, delete rules, perform one-time dry-run tests, and view trigger history, notification attempts, and read-only cooldown states. The list cooldown status of batch rules is a parent rule summary, and whether sub-targets are cooled down is subject to the `target` / `effective_target` in the trigger history.

Desktop does not add native alert management interfaces; desktop users reuse the `/alerts` page of the built-in or external WebUI. Desktop rollbacks do not require clearing extra states.

### Status, Notification, and Rollback

The worker writes `triggered`, `skipped`, `degraded`, `failed` to `alert_triggers` as evaluation history; normal untriggered states do not write history. `skipped` indicates that the rule had no evaluable conditions this round, such as a non-trading day for a market or missing the previous trading day's baseline; `degraded` indicates that exceptions occurred in data sources, portfolio snapshots, historical snapshots, or the parsing process, rendering results unusable for triggering notifications.

Actual triggers will write to `alert_notifications` and `alert_cooldowns`; DB persisted rules perform best-effort de-duplication by `rule_id + target + data_source + data_timestamp` for the same data point. Legacy JSON rules continue to use in-process fingerprints only and do not write persisted cooldowns.

Rolling back P8 only requires reverting documentation, configuration instructions, and Web text changes; there are no database migrations or user data cleanups. When rolling back earlier Phases, created persisted rules will not be automatically deleted, handle according to the Phase rollback instructions below.

## Phase Boundaries

- P0: This document, contracts, storage evaluation, and compatibility testing.
- P1: Alert API MVP, the first version only covers the existing three types of runtime rules.
- P2: Alert evaluation worker unified with runtime, allowing persisted active rules and legacy JSON to coexist.
- P3: Web Alert Center MVP.
- P4: Trigger history, notification results, and cooldown states.
- P5: Technical indicator rules.
- P6: Portfolio and watchlist integration.
- P7: Market traffic lights and market integration.
- P8: Documentation, migration, and closing.

## P0 Out of Scope

- The P0 phase does not add `api/v1/schemas/alerts.py` or the Alert API.
- The P0 phase does not add Web alert center pages, routes, or sidebar entries.
- The P0 phase does not add database tables, repositories, or migrations.
- The P0 phase does not implement writing to trigger history, notification results, or cooldown states.
- The P0 phase does not automatically migrate, delete, or overwrite `AGENT_EVENT_ALERT_RULES_JSON`.
- The P0 phase does not implement MACD, KDJ, CCI, RSI, portfolio risk, or Market Light alert rules.
- The P0 phase does not rewrite `NotificationService` or the notification routing framework.

## Rollback

- P0 is documentation and test closing. If only rolling back P0, revert the corresponding PR; there are no databases, configurations, or user data migrations that need extra handling.
- P1 adds Alert API code and SQLite tables for `alert_rules` / `alert_triggers` / `alert_notifications`. The minimal rollback method is reverting the P1 PR; reverting will remove definitions for API, service, repository, schema, and ORM, but SQLite tables and data already created by `Base.metadata.create_all()` will not be automatically deleted. If cleanup is needed, the maintainer should manually delete the relevant tables after confirming that historical data is no longer needed.
- P3 is Web and documentation changes. The minimal rollback method is reverting the P3 PR; it will not delete existing rules, trigger history, or legacy JSON configurations.
- P4 adds `alert_cooldowns` SQLite table and starts writing to `alert_notifications`. The minimal rollback method is reverting the P4 PR; already created `alert_cooldowns`, `alert_triggers`, and `alert_notifications` data will not be automatically deleted. If cleanup is needed, the maintainer should manually delete the corresponding tables or records after confirmation.
- P5 adds support for technical indicator rules in the Alert API/Web. The minimal rollback method is reverting the P5 PR; already created P5 `alert_rules` records will not be automatically deleted, and old code will skip unsupported `alert_type` during the worker loading stage, without affecting the continued execution of the legacy three types of rules. If cleanup is needed, the maintainer should manually delete the relevant rule records after confirmation.
- P6 adds support for watchlist, portfolio holdings, and portfolio account rules in the Alert API/Web. The minimal rollback method is reverting the P6 PR; there are no new tables or migrations, and already created P6 `alert_rules` will be retained. It is recommended to disable/delete non-`single_symbol` P6 rules before rolling back; otherwise, old workers might evaluate the parent `target` of `watchlist` / `portfolio_holdings` as stock codes and produce failed/skipped noise, and portfolio-specific `alert_type` will be skipped during the worker loading stage.
- P7 adds support for `market` rules and market review `market_light_snapshots` history snapshots in the Alert API/Web. The minimal rollback method is reverting the P7 PR; there are no new tables or migrations, and already created P7 `alert_rules` will be retained. It is recommended to disable/delete `target_scope=market` rules before rolling back; old workers will skip unsupported `market_light_*` types or produce configuration noise due to unrecognized scope/type.
