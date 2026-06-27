# Notification Capability Baseline

This document records the notification capability P0-P7 end states: channels, configuration keys, GitHub Actions mapping, Web settings metadata, CLI diagnostics criteria, Web one-click testing, custom Webhook Body template semantics, notification routing strategies, noise reduction mechanisms, aggregation report failure isolation, ntfy / Gotify first-class channels, WebPush / Apprise evaluation, as well as local / Docker / GitHub Actions / Desktop scenario-specific configuration instructions. P0 only establishes baselines and read-only diagnostics; P1 adds single-channel live testing on the Web; P2 productizes the existing Body templates; P3 adds report / alert / system_error routing; P4 adds in-process noise reduction; P5 strengthens test diagnostics and aggregation report channel-by-channel failure isolation; P6-A adds ntfy; P6-C adds Gotify; P6-D evaluates WebPush / Apprise only; P7 wraps up documentation and automates the Actions env comparison table, without adding runtime dependencies, configuration entrypoints, per-URL templates, cross-process persistence, real daily digests, or retry loops.

## Channel Baseline

| Channel | Type | Minimal key | Advanced key | Description |
| --- | --- | --- | --- | --- |
| Enterprise WeChat | Static Configuration | `WECHAT_WEBHOOK_URL` | `WECHAT_MSG_TYPE` | Joins batch notification sending after configuration |
| Feishu Webhook / App Bot | Static Configuration | `FEISHU_WEBHOOK_URL` or `FEISHU_APP_ID` + `FEISHU_APP_SECRET` + `FEISHU_CHAT_ID` | `FEISHU_WEBHOOK_SECRET`, `FEISHU_WEBHOOK_KEYWORD`, `FEISHU_RECEIVE_ID_TYPE`, `FEISHU_DOMAIN` | Webhook URL takes priority; when Webhook is not configured, the App Bot triplet can proactively push to a designated group/user. `FEISHU_STREAM_ENABLED` only represents event subscription / Stream Bot, and does not participate in determining if the active notification configuration is complete |
| Telegram | Static Configuration | `TELEGRAM_BOT_TOKEN`, `TELEGRAM_CHAT_ID` | `TELEGRAM_MESSAGE_THREAD_ID` | token and chat id must both exist |
| Email | Static Configuration | `EMAIL_SENDER`, `EMAIL_PASSWORD` | `EMAIL_RECEIVERS`, `EMAIL_SENDER_NAME` | Sends to oneself when `EMAIL_RECEIVERS` is left blank |
| Pushover | Static Configuration | `PUSHOVER_USER_KEY`, `PUSHOVER_API_TOKEN` | - | Both keys must exist simultaneously |
| ntfy | Static Configuration | `NTFY_URL` | `NTFY_TOKEN`, `WEBHOOK_VERIFY_SSL` | `NTFY_URL` must contain the topic path, e.g., `https://ntfy.sh/my-topic` |
| Gotify | Static Configuration | `GOTIFY_URL`, `GOTIFY_TOKEN` | `WEBHOOK_VERIFY_SSL` | `GOTIFY_URL` is the server base URL, not containing `/message`; token is sent via the `X-Gotify-Key` Header |
| PushPlus | Static Configuration | `PUSHPLUS_TOKEN` | `PUSHPLUS_TOPIC` | `PUSHPLUS_TOPIC` only takes effect when the token exists |
| ServerChan3 | Static Configuration | `SERVERCHAN3_SENDKEY` | - | Mobile App push |
| Custom Webhook | Static Configuration | `CUSTOM_WEBHOOK_URLS` | `CUSTOM_WEBHOOK_BEARER_TOKEN`, `CUSTOM_WEBHOOK_BODY_TEMPLATE`, `WEBHOOK_VERIFY_SSL` | Supports multiple URLs, comma-separated |
| Discord | Static Configuration | `DISCORD_WEBHOOK_URL` or `DISCORD_BOT_TOKEN` + `DISCORD_MAIN_CHANNEL_ID` | `DISCORD_INTERACTIONS_PUBLIC_KEY` | Both Webhook and Bot can be enabled to send |
| Slack | Static Configuration | `SLACK_WEBHOOK_URL` or `SLACK_BOT_TOKEN` + `SLACK_CHANNEL_ID` | - | Bot is prioritized for sending text and images to the same channel |
| AstrBot | Static Configuration | `ASTRBOT_URL` | `ASTRBOT_TOKEN`, `WEBHOOK_VERIFY_SSL` | `ASTRBOT_TOKEN` is optional |
| `UNKNOWN` | Fallback Enum | - | - | Only serves as a fallback for unknown channels, not enabled by static environment variables |
| DingTalk Session | Runtime Context | - | - | Extracted from the source message context, cannot be statically determined solely by `.env` |
| Feishu Session | Runtime Context | - | - | Extracted from the source message context, interactive command results only return to the source session |
| Telegram Session | Runtime Context | - | - | Extracted from the source message context, interactive command results only return to the source session |

## Minimal / Advanced Layering

- Minimal key: The minimum configuration sufficient to enable a notification channel.
- Advanced key: Only affects authentication, security, format, thread, group, certificate verification, or display behavior, and cannot enable a channel on its own.
- The `NOTIFICATION_*_CHANNELS` in P3 belong to Advanced keys: they only narrow down the enabled channels and will not enable any channel on their own.
- The `NOTIFICATION_DEDUP_TTL_SECONDS`, `NOTIFICATION_COOLDOWN_SECONDS`, `NOTIFICATION_QUIET_HOURS`, `NOTIFICATION_TIMEZONE`, `NOTIFICATION_MIN_SEVERITY`, and `NOTIFICATION_DAILY_DIGEST_ENABLED` in P4 belong to Advanced keys: they only affect the sending strategy of enabled static channels and will not enable any channel on their own.
- `REPORT_SHOW_LLM_MODEL` is a report display switch: when `true` (default), it displays the LLM model used for this analysis at the bottom of the notification report, and hides it when set to `false`. This parameter only affects report rendering and does not change runtime provider/model/Base URL, LiteLLM routing, model saving, migration, or cleanup logic; the rollback method is to change it back to `true` or delete this variable.
- `WEBHOOK_VERIFY_SSL` is a certificate verification switch shared by webhook-style HTTPS notification requests that read this configuration.
- WebPush, Apprise, finer-grained routing, cross-process noise reduction, and actual daily digests will not enter the runtime implementation for now; if related configurations are introduced in the future, this document, `.env.example`, Web metadata, and regression tests should be updated first.
- Bark keeps the custom webhook baseline; no new `BARK_*` first-class configurations will be added.
- The Feishu App Bot sending path reuses `lark-oapi>=1.0.0` already in `requirements.txt` and is not a new dependency; standard source installations, Docker, GitHub Actions daily workflow, and desktop build pipelines all install it via `pip install -r requirements.txt`. Official references: [Feishu message create OpenAPI](https://open.feishu.cn/document/server-docs/im-v1/message/create), [lark-oapi PyPI](https://pypi.org/project/lark-oapi/), and [SDK repo](https://github.com/larksuite/oapi-sdk-python).

## Report Rendering and Chunking

The entry points, content sources, and overall layout of the default pushed reports remain unchanged. This stage only converges the technical path of notification rendering: establishing channel capability profiles, pre-send message structures, and structure-aware chunking capabilities to avoid continuing to stack parallel logic in various senders during subsequent channel expansions.

The default sending paths follow the existing sender behavior and do not integrate newly added renderers: Feishu and Telegram continue to use the original compatibility transitions, and Enterprise WeChat and Slack continue to use the original chunking logic, avoiding changes to the layout of online visible reports. The newly added channel capability profiles, `PreparedMessage`, renderer presets, and structure-aware chunking only serve as the foundation for subsequent extensions; if channel-specific renderers for Enterprise WeChat, Feishu, Telegram, Slack, etc., need to be enabled, they should be gradually integrated through explicit configuration, live sending verification, and regression tests.

Compatibility Exclusion Notes:
- The sending paths in [wechat_sender.py](file:///home/khan/apps/daily_stock_analysis/src/notification_sender/wechat_sender.py), [slack_sender.py](file:///home/khan/apps/daily_stock_analysis/src/notification_sender/slack_sender.py), [feishu_sender.py](file:///home/khan/apps/daily_stock_analysis/src/notification_sender/feishu_sender.py), and [telegram_sender.py](file:///home/khan/apps/daily_stock_analysis/src/notification_sender/telegram_sender.py) have not been modified in this round; the existing `send_to_*` call chains ([notification.py](file:///home/khan/apps/daily_stock_analysis/src/notification.py) -> sender method) follow the existing behavior.
- `model_used` is only displayed at the end of report rendering, and does not participate in the runtime selection, saving, cleanup, or migration of provider/model/base_url. If a CI scan detects keywords like "provider/API compatibility migration", the affected scope should be prioritized to regress back to the `model_used` examples in the test fixtures and report snapshot fixtures (`tests/fixtures/notification_reports/*.md`), as well as the display-only switch logic of `report_show_llm_model` in [notification.py](file:///home/khan/apps/daily_stock_analysis/src/notification.py).
- `REPORT_SHOW_LLM_MODEL` and `report_renderer_enabled` are both display/downgrade policy switches: turning them off only affects the visible structure of reports, and will not trigger configuration migration or runtime parameter rollbacks; the rollback method is to restore them to `true` (or remove the entry) or restore the default configuration.
- Associated section rendering is handled during the report body generation phase: when section performance data is unavailable and all section types are missing, only one line of the section name is output; if section types or section gainer/loser signals are present, tables will continue to be used.

## GitHub Actions Mapping

The repository's built-in `.github/workflows/00-daily-analysis.yml` only explicitly imports fixed variable names. P0/P3/P4/P6 have already incorporated notification keys such as Body templates, security items, PushPlus topics, routing, noise reduction, ntfy, and Gotify into the default workflow. The table below is generated by `scripts/generate_notification_actions_env_table.py` from workflow `env:` and notification diagnostic metadata to prevent the hand-written comparison table and actual Actions mappings from drifting.

<!-- notification-actions-env-table:start -->

| Key | Tier | Channel / feature | Actions source | Default |
| --- | --- | --- | --- | --- |
| `WECHAT_WEBHOOK_URL` | minimal | wechat | Secret | - |
| `WECHAT_MSG_TYPE` | advanced | wechat | Variable or Secret | `markdown` |
| `FEISHU_WEBHOOK_URL` | minimal | feishu | Secret | - |
| `FEISHU_WEBHOOK_SECRET` | advanced | feishu | Secret | - |
| `FEISHU_WEBHOOK_KEYWORD` | advanced | feishu | Variable or Secret | - |
| `TELEGRAM_BOT_TOKEN` | minimal | telegram | Secret | - |
| `TELEGRAM_CHAT_ID` | minimal | telegram | Secret | - |
| `TELEGRAM_MESSAGE_THREAD_ID` | advanced | telegram | Secret | - |
| `EMAIL_SENDER` | minimal | email | Variable or Secret | - |
| `EMAIL_PASSWORD` | minimal | email | Secret | - |
| `EMAIL_RECEIVERS` | advanced | email | Variable or Secret | - |
| `EMAIL_SENDER_NAME` | advanced | email | Variable or Secret | `daily_stock_analysis股票分析助手` |
| `PUSHOVER_USER_KEY` | minimal | pushover | Secret | - |
| `PUSHOVER_API_TOKEN` | minimal | pushover | Secret | - |
| `NTFY_URL` | minimal | ntfy | Secret | - |
| `NTFY_TOKEN` | advanced | ntfy | Secret | - |
| `GOTIFY_URL` | minimal | gotify | Secret | - |
| `GOTIFY_TOKEN` | minimal | gotify | Secret | - |
| `PUSHPLUS_TOKEN` | minimal | pushplus | Secret | - |
| `PUSHPLUS_TOPIC` | advanced | pushplus | Variable or Secret | - |
| `CUSTOM_WEBHOOK_URLS` | minimal | custom | Secret | - |
| `CUSTOM_WEBHOOK_BEARER_TOKEN` | advanced | custom | Secret | - |
| `CUSTOM_WEBHOOK_BODY_TEMPLATE` | advanced | custom | Variable or Secret | - |
| `WEBHOOK_VERIFY_SSL` | advanced | ntfy, gotify, custom, astrbot | Variable or Secret | `true` |
| `DISCORD_WEBHOOK_URL` | minimal | discord | Secret | - |
| `DISCORD_BOT_TOKEN` | minimal | discord | Secret | - |
| `DISCORD_MAIN_CHANNEL_ID` | minimal | discord | Secret | - |
| `FEISHU_APP_ID` | minimal | feishu | Secret | - |
| `FEISHU_APP_SECRET` | minimal | feishu | Secret | - |
| `FEISHU_CHAT_ID` | minimal | feishu | Variable or Secret | - |
| `FEISHU_RECEIVE_ID_TYPE` | advanced | feishu | Variable or Secret | - |
| `FEISHU_DOMAIN` | advanced | feishu | Variable or Secret | - |
| `ASTRBOT_URL` | minimal | astrbot | Secret | - |
| `ASTRBOT_TOKEN` | advanced | astrbot | Secret | - |
| `SERVERCHAN3_SENDKEY` | minimal | serverchan3 | Secret | - |
| `SLACK_WEBHOOK_URL` | minimal | slack | Secret | - |
| `SLACK_BOT_TOKEN` | minimal | slack | Secret | - |
| `SLACK_CHANNEL_ID` | minimal | slack | Secret | - |
| `NOTIFICATION_REPORT_CHANNELS` | advanced | routing | Variable or Secret | - |
| `NOTIFICATION_ALERT_CHANNELS` | advanced | routing | Variable or Secret | - |
| `NOTIFICATION_SYSTEM_ERROR_CHANNELS` | advanced | routing | Variable or Secret | - |
| `NOTIFICATION_DEDUP_TTL_SECONDS` | advanced | noise | Variable or Secret | `0` |
| `NOTIFICATION_COOLDOWN_SECONDS` | advanced | noise | Variable or Secret | `0` |
| `NOTIFICATION_QUIET_HOURS` | advanced | noise | Variable or Secret | - |
| `NOTIFICATION_TIMEZONE` | advanced | noise | Variable or Secret | - |
| `NOTIFICATION_MIN_SEVERITY` | advanced | noise | Variable or Secret | - |
| `NOTIFICATION_DAILY_DIGEST_ENABLED` | advanced | noise | Variable or Secret | `false` |

<!-- notification-actions-env-table:end -->

The default workflow still does not map `MARKDOWN_TO_IMAGE_CHANNELS` and `MERGE_EMAIL_NOTIFICATION`. They are sending format or aggregation behavior switches, not channel credentials; automatically reading Secrets/Variables of the same name in Actions would introduce additional behavioral changes.

## CLI Diagnostics

```bash
python main.py --check-notify
```

This command is read-only for configuration, does not send notifications, and does not write to `.env`. It executes immediately after configuration loading and log initialization, and exits directly upon completion without entering Web, scheduling, market review, or the default analysis workflow.

- Return code `0`: No error-level diagnostics.
- Return code `1`: Errors exist, such as 0 static notification channels configured, or paired keys only half-configured.

## Web One-click Testing

The "Notification Channels" category on the Web settings page provides single-channel testing entrypoints. The test synthesizes temporary configurations using current page draft values and sends a live test notification, but does not save to `.env` or modify runtime global configurations.

- Test scope: 13 static notification channels, excluding `UNKNOWN` and runtime context channels.
- General channels: Returns single sending results, duration, and general error codes.
- Custom Webhooks: Returns attempts in URL order, displaying success/failure, HTTP status, duration, and error codes for each URL; when multiple URLs are partially successful, the top-level message will mark the number of successes / total count.
- Returned results will mask tokens, secrets, passwords, Bearer, complete webhook queries, and suspected path tokens.
- Missing configuration or sending failure returns `success=false`, and will not affect saved configurations or the default analysis workflow.

## Custom Webhook Body Template

`CUSTOM_WEBHOOK_BODY_TEMPLATE` is the global JSON body template for custom webhooks. Once configured, it takes effect before URL auto-recognition, thereby overriding automatic payloads for Bark, Slack, Discord, DingTalk, etc. When unconfigured, the original URL auto-recognition is still used; if it is not a valid JSON object after rendering, an error will be logged and it will fall back to the default payload, without interrupting the main notification workflow.

Available Placeholders:

- `$content_json`: JSON-escaped notification body, recommended as default.
- `$title_json`: JSON-escaped notification title, recommended as default.
- `$content` / `$title`: Raw strings, no JSON escaping. Body containing double quotes, backslashes, or newlines may cause invalid JSON and trigger fallbacks.

In Docker Compose deployments, when the Web settings page saves this template to `.env`, it will automatically write application placeholders as `$$content_json`, `$$title_json`, `$$content`, `$$title` to prevent Compose from expanding them as host environment variables into empty values; at application runtime, they will be restored to single `$` placeholders. If manually editing the `.env` used by Docker, please also save them in the `$$content_json` format.

This feature only affects notification body rendering and does not involve saving, migrating, or cleaning up semantics for LLM `provider` / `model` / `base URL` / LiteLLM routing; if a structured scan hits provider/API compatibility semantics, the scope of the match should revert to the separation explanation between report model display and notification configuration in this document, rather than this webhook fix path itself.

General webhook example:

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"title":$title_json,"content":$content_json}
```

When using Bark via custom webhooks, place the Bark endpoint directly in `CUSTOM_WEBHOOK_URLS` without needing additional `BARK_*` configurations. When the global template is not configured, the system automatically generates `title` / `body` / `group` based on `api.day.app`; if a global template is configured, you need to write the Bark body yourself:

```env
CUSTOM_WEBHOOK_URLS=https://api.day.app/YOUR_BARK_KEY
```

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"title":$title_json,"body":$content_json,"group":"stock"}
```

AstrBot is already a first-class notification channel, prioritizing `ASTRBOT_URL` and optional `ASTRBOT_TOKEN`. Only use the custom webhook template when you need to put the AstrBot compatible endpoint into `CUSTOM_WEBHOOK_URLS`, for example:

```env
CUSTOM_WEBHOOK_BODY_TEMPLATE={"content":$content_json}
```

ntfy is already a first-class notification channel, prioritizing `NTFY_URL` and optional `NTFY_TOKEN`. `NTFY_URL` represents the full topic endpoint, e.g., `https://ntfy.sh/my-topic` or `https://self-hosted:port/my-topic`; the system will parse the last path segment as the topic and send a JSON publish to the server root:

```env
NTFY_URL=https://ntfy.sh/my-topic
NTFY_TOKEN=
```

Gotify is already a first-class notification channel, prioritizing `GOTIFY_URL` and `GOTIFY_TOKEN`. `GOTIFY_URL` represents the Gotify server base URL, which can include a reverse proxy path prefix, but does not contain `/message`; the system appends the fixed `/message` API when sending, and transmits the application token via the `X-Gotify-Key` Header. `NTFY_URL` is a complete topic endpoint, while `GOTIFY_URL` is a server base URL—this is a deliberate choice resulting from differences in the API design of the two services:

```env
GOTIFY_URL=https://gotify.example
GOTIFY_TOKEN=app-token
```

```env
# Reverse proxy path prefix example; the actual request will be sent to https://example.com/gotify/message
GOTIFY_URL=https://example.com/gotify
GOTIFY_TOKEN=app-token
```

NapCat / OneBot HTTP API needs to be adjusted according to the actual endpoint and target type. The following are only examples of common body formats; `user_id`, `group_id`, URL paths, and authentication methods should all align with your NapCat configuration:

```env
# Private chat: CUSTOM_WEBHOOK_URLS=http://127.0.0.1:3000/send_private_msg
CUSTOM_WEBHOOK_BODY_TEMPLATE={"user_id":123456,"message":$content_json}
```

```env
# Group chat: CUSTOM_WEBHOOK_URLS=http://127.0.0.1:3000/send_group_msg
CUSTOM_WEBHOOK_BODY_TEMPLATE={"group_id":123456789,"message":$content_json}
```

## Notification Routing Strategy

P3 adds three categories of notification routing configurations:

| Route Type | Configuration Key | Current Producer |
| --- | --- | --- |
| report | `NOTIFICATION_REPORT_CHANNELS` | Single stock push, aggregated daily report, market review, merged push, Feishu document success links |
| alert | `NOTIFICATION_ALERT_CHANNELS` | EventMonitor triggered notifications |
| system_error | `NOTIFICATION_SYSTEM_ERROR_CHANNELS` | Reserved capability; no automated system error producers are currently added |

Configuration values are comma-separated channel enums: `wechat,feishu,telegram,email,pushover,ntfy,gotify,pushplus,serverchan3,custom,discord,slack,astrbot`.

- Left blank or unconfigured: Retains old behavior, sending to all configured static channels.
- Non-empty: Only sends to the intersection of the route list and configured channels; if the intersection is empty, it will not fallback to all channels.
- `send_to_context()` is not restricted by routing; bot session contexts will still receive replies for triggered tasks.
- Interactive commands (DingTalk sessions, Feishu sessions, Telegram) with source contexts will skip static notification channels like `FEISHU_WEBHOOK_URL`; tasks from `SCHEDULE`, CLI, API, or without source contexts are still sent according to report routing.
- Routing filtering occurs before Markdown-to-image conversion; `MARKDOWN_TO_IMAGE_CHANNELS` only takes effect on the subset of routed channels.
- `MERGE_EMAIL_NOTIFICATION` does not require additional configuration; as long as `email` is still in the channels after report routing, the existing merged email behavior remains unchanged.
- `--check-notify` will report unknown channel values as errors and valid but disabled routing targets as warnings.

## Aggregation Report Failure Isolation

P5 strengthens the failure boundaries of the aggregation report notification path: `_send_notifications()` sends to each static notification channel individually after report routing filtering. An exception thrown by a channel will be logged and regarded as a failure for that channel, but will not skip subsequent channels or interrupt the main analysis workflow.

- Emails are isolated individually by receiver groups; if a certain recipient group fails, subsequent groups will still be sent.
- When any static channel is successfully sent, the P4 noise reduction reservation is written into the formal records; when all static channels fail or throw exceptions, the reservation is released.
- `send_to_context()` remains independent of static channel routing and noise reduction records, used to reply to the bot session context that triggered the task.

#1390 P6's decision signal summary follows the same failure isolation boundary: analysis report notifications and alert notifications only append low-sensitivity `decision_signal_summary` summaries (actions, cycles, rationales, observation conditions, risks, and source reports), and will not output signal `metadata`, `evidence`, raw diagnostics, or webhooks/tokens. Failure to send alert notifications only logs notification attempts or dispatch fallbacks, and does not roll back already written triggers or `DecisionSignal`s.

For DecisionSignal notification summary fields, sensitive information boundaries, migration, and rollback instructions, see [DecisionSignal Decision Signals Topic](file:///home/khan/apps/daily_stock_analysis/docs/decision-signals.md).

## Notification Noise Reduction Mechanism

P4 adds in-process noise reduction, only affecting statically configured channels, not affecting bot-triggered session receipts from `send_to_context()`. By default, all configurations are turned off; when unset, the old behavior is retained.

| Configuration Key | Default Value | Description |
| --- | --- | --- |
| `NOTIFICATION_DEDUP_TTL_SECONDS` | `0` | The same stable deduplication key is only sent once within the TTL; `0` disables |
| `NOTIFICATION_COOLDOWN_SECONDS` | `0` | The same cooldown key is rate-limited within the window; `0` disables |
| `NOTIFICATION_QUIET_HOURS` | Empty | Quiet hours, format `HH:MM-HH:MM`, supports spanning midnight |
| `NOTIFICATION_TIMEZONE` | Empty | Quiet hours timezone, e.g., `Asia/Shanghai`; left blank to use the Python runtime local timezone (usually determined by the process `TZ` or system timezone) |
| `NOTIFICATION_MIN_SEVERITY` | Empty | `info`, `warning`, `error`, `critical`; left blank to skip filtering |
| `NOTIFICATION_DAILY_DIGEST_ENABLED` | `false` | Reserved configuration; daily digests or persisted digest content will not be sent for now |

Default Severity Levels:

- `report`: `info`
- `alert`: `warning`
- `system_error`: `error`
- Unknown or unset routing: `info`

Implementation Boundaries:

- Deduplication / cooldown states are dicts within the current Python process, applicable to the `main.py` single-process and `--serve` single-worker setup.
- In scenarios such as `uvicorn --workers N`, multiple containers, or multiple machines, states are not shared; noise reduction takes effect approximately per-worker.
- Single stock pipeline and aggregation report paths use stable keys to prevent generation time changes within reports from breaking deduplication; other report notifications without explicitly passed `dedup_key` are deduplicated by content hash.
- Calls without an explicitly passed `cooldown_key` share default cooldown slots by route and severity level; for example, general notifications of report / info will share the same slot.
- Concurrent sending of the same key within the same process will first occupy a short-lifecycle in-flight slot to avoid burst duplicate sending; the slot is released when all static channels fail, without writing to the formal deduplication / cooldown state.
- Fail-open on noise reduction determination exceptions: Logs the exception and continues sending to static channels.
- When `NOTIFICATION_TIMEZONE` is left blank, the runtime local timezone parsed by `datetime.now().astimezone()` is used; it is recommended to explicitly configure `NOTIFICATION_TIMEZONE` in Actions / Docker scenarios to avoid timezone ambiguity.

## WebPush / Apprise Evaluation

P6-D only does design evaluation, without adding dependencies, `.env` configurations, or runtime notification paths. The conclusion is that neither is suitable to be directly mixed into the channel implementation PR in this round.

If WebPush is to be implemented in the future, subscription lifecycles and security boundaries must be designed separately first:

- Requires the Web frontend to register a Service Worker; Service Worker / `PushManager.subscribe()` depends on a secure context; production environments usually must run over HTTPS, while local development can use localhost.
- Requires VAPID public/private keys; the public key needs to be distributed during subscription, while the server-side must hold the private key and safeguard the key rotation policy.
- Requires browser permission interactions; subscriptions must be triggered by user gestures and cannot be enabled silently in the background.
- `PushSubscription` contains the endpoint and encryption keys; the endpoint belongs to capability URLs and should be treated as a secret and masked during display.
- Requires persisting subscriptions, handling subscription invalidations, and unbinding devices; the current `.env` / single-process configuration model is not suitable for directly stuffing multiple user/device subscriptions.
- The API for submitting, deleting, and updating subscriptions must have authentication and CSRF protection, and cannot rely solely on the frontend hiding the entry point.

If Apprise is to be introduced in the future, it should first be evaluated as an optional dependency rather than a default dependency:

- Apprise is a general-purpose notification library with broad coverage, but will overlap with current first-class channels such as WeChat, Telegram, Discord, Slack, ntfy, Gotify, and Pushover.
- Needs evaluation of dependency footprint, installation failure paths, Docker image bloat, GitHub Actions dependency caching, and optional extras strategies.
- Secret transmission must not directly expose the full Apprise URL; unified masking, Web test target masking, and error log filtering are required.
- Sending failures should be isolated within the Apprise channel, and must not affect the failure isolation semantics of existing channels.
- If Apprise is adopted, it is recommended to first add a separate experimental channel or CLI-only spike before deciding whether to include it in the Web settings page and Actions env.

## Local Configuration

Local running prioritizes using the project root `.env`. Copy `.env.example` and fill in at least one minimal key to enable the corresponding static notification channel; advanced keys only change authentication, security, format, routing, or noise reduction behavior, and will not enable channels on their own.

```bash
python main.py --check-notify
```

`--check-notify` is read-only diagnostics: it does not send notifications, does not write to `.env`, and does not enter the analysis workflow. After configuring the WebUI, you can also use single-channel testing on the system settings page to send live test messages; this test only uses temporary page draft configurations and does not save to `.env`.

## Docker

Docker scenarios can inject notification-related environment variables via `--env-file .env` / Compose `env_file`. Do not bind mount the host's `.env` as a single file to cover `/app/.env` inside the container, otherwise saving configurations on the Web settings page may cause atomic replacement or permission issues due to Docker mount point restrictions. The new version of the Web settings page will display startup-injected environment variables of the same name as a fallback when the active `.env` lacks certain keys; if you need the notification configuration saved by the WebUI to persist after container reconstruction, please point `ENV_FILE` to a writable volume file such as `/app/data/runtime.env`, and synchronously update or remove the old values of the same name in the startup environment to avoid being overwritten after restarts.

It is recommended to explicitly configure `NOTIFICATION_TIMEZONE` for noise reduction quiet hours to avoid container default timezone mismatch with expectations. Self-signed internal network webhooks can temporarily use `WEBHOOK_VERIFY_SSL=false`, but do not disable certificate verification on public network routes.

## GitHub Actions

The default `00-daily-analysis.yml` only reads Secrets / Variables explicitly mapped in the table. After adding a repository Secret or Variable, it will only enter the running process if the variable name already appears in the workflow `env:`; arbitrarily numbered variables such as `STOCK_GROUP_N` / `EMAIL_GROUP_N` will not be imported automatically.

Secrets are suitable for sensitive items such as tokens, passwords, and webhook URLs; Variables are suitable for non-sensitive behavioral configurations such as `WECHAT_MSG_TYPE`, `EMAIL_SENDER_NAME`, routing, noise reduction windows, and timezones. `MARKDOWN_TO_IMAGE_CHANNELS` and `MERGE_EMAIL_NOTIFICATION` are not mapped by default; if you need to use them in your own fork, you should explicitly modify the workflow and add corresponding tests.

## Desktop

The desktop client reuses the Web settings page's notification configurations and single-channel testing entrypoints. Notification testing sends live test messages, but only uses the current page draft values and is not automatically saved; clicking save configuration is still required for persistence.

The desktop client can restore `.env` via configuration export / import. To roll back a notification channel, clear the channel's minimal key and save it; keeping advanced keys will not enable channels on their own, but it is recommended to clean them up concurrently to reduce subsequent troubleshooting noise.

## Rollback Methods

- Local / Docker: Restore the old `.env`, or delete the corresponding channel's minimal key and restart the process.
- GitHub Actions: Clear or delete the corresponding Secret / Variable; unmapped keys will not enter the workflow running process.
- Desktop: Use configuration backup to import the old `.env`, or clear the corresponding channel configurations on the settings page and save.
- Version Rollback: The `NTFY_*`, `GOTIFY_*`, routing, and noise reduction keys added in P6/P7 will be ignored in older versions; to avoid misleading, they should also be removed from `.env` or Actions configurations.
