# Maintenance Guide for Settings Page Configuration Help

Settings page configuration help is used to place key explanations of configuration items directly inside the WebUI, reducing the need for users to repeatedly switch between the settings page and documentation. Short descriptions are still kept on the page, and detailed explanations are opened via the help icon next to the configuration item title.

This document only explains the maintenance rules of the help system and does not replace the complete configuration documentation. Configuration semantics, default values, runtime priority, and troubleshooting details still take `.env.example`, `docs/full-guide.md`, and the corresponding topic-specific documents as the source of truth.

## Data Structure

The backend configuration registry appends help metadata to fields in `src/core/config_registry.py`:

- `help_key`: Stable key for the frontend multi-language help copy.
- `examples`: Configuration examples that can be displayed directly. Sensitive fields must only use placeholders, such as `sk-xxxx` or `your_token`.
- `docs`: Links to relevant documents, prioritizing existing topic-specific documents or the full guide within the repository.
- `warning_codes`: Stable prompt codes for the frontend or subsequent validation extensions.

Frontend long copy is maintained in `apps/dsa-web/src/locales/settingsHelp.ts`:

- The Chinese copy is displayed by default.
- The English copy retains the same structure, making it easy to support language switching in the future.
- The copy should explain the purpose, value instructions, scope of impact, precautions, and related documents, and should not copy the complete topic-specific documents.

## WebUI Language Instructions (Non-Configuration Item)

This project adds an independent WebUI interface language capability (`zh` / `en`) for static page copy, navigation, and general control copy. This state is decoupled from `REPORT_LANGUAGE` and does not overwrite the report language semantics.

- State key: `dsa.uiLanguage` (`localStorage`, browser-side persistence).
- Initialization priority: Valid value in `localStorage` first, followed by detecting browser language (`zh-*` / `en-*`), and finally falling back to `zh`.
- This language toggle is not a `.env` configuration field and does not appear in the configurable fields list of `system/config`.
- Interface switching will synchronize `document.documentElement.lang` (`zh-CN` or `en`) to benefit accessibility and assistive semantics.

## Scope of Coverage

PR1 covers infrastructure and the first batch of representative configuration items:

- `STOCK_LIST`
- `LITELLM_MODEL`
- `LLM_CHANNELS`
- `FEISHU_WEBHOOK_URL`
- `WEBUI_HOST`

PR2 continues to cover high-frequency, error-prone configuration items:

- AI Model Runtime: Agent main model, fallback model, advanced YAML routing, temperature, provider API Key, OpenAI-compatible Base URL.
- LLM Channels Editor Internal Fields: Channel name, protocol, Base URL, API Key, model list, runtime capability detection, main model, Agent main model, fallback, Vision, and temperature.
- Data Source and Search: Tushare, stock index remote update switch, real-time market priority, real-time technical indicators, search API Key, SearXNG, chip distribution, news window.
- Notifications: Webhook, Telegram, email, Discord/Slack and other chat platforms, report output, Webhook SSL validation.
- WebUI / auth / schedule / proxy: Host, Port, login protection, trusted reverse proxy, scheduled tasks, trading day check, network proxy.

PR3 registered-field slice / Phased Completion: Focuses on Help completion for fields actually displayed/configurable in the Web settings page, including currently visible fields in general configuration cards and conditionally visible AI legacy fields:

- Agent Configuration (21 fields): Agent mode, max inference steps, strategy list, strategy directory, natural language routing, architecture, orchestrator mode, timeout, risk veto, Deep Research budget/timeout, memory, strategy automatic weight, strategy routing, visible dialogue context compression for asking stocks, event monitoring switch/interval, alarm rules JSON.
- Backtesting Configuration (5 fields): Backtest switch, evaluation window, minimum record age, engine version, neutral return band.
- Report Configuration (9 fields): Push summary only, display model name, template directory, rendering engine, integrity check/retry, historical signal comparison, stock-by-stock push, merge email.
- Notification Routing Configuration (9 fields): Report/alert/system error channel routing, deduplication/cooldown, silent period/timezone, minimum level, daily summary (reserved).
- System Runtime (7 fields): Log level, debug mode, max concurrency, analysis interval, market review switch/market/color scheme.
- AI Legacy and Anspire Configuration: Provider-specific multi-Keys, model name, temperature, Vision model, max tokens, and Anspire LLM gateway fields.
- Data Source and Search: TickFlow, SerpAPI, Brave, Bocha, MiniMax, SearXNG public instances, BIAS threshold, and Pytdx server fields.
- Notification Advanced Fields: Feishu advanced security/app fields, Telegram topic, Discord/Slack advanced fields, Pushover, ntfy, Gotify, PushPlus, ServerChan3, AstrBot, and custom Webhook advanced template/auth fields.

After closing Issue #1512, the Web settings page will only display formal fields from the backend configuration registry. Unregistered `.env` keys will no longer be displayed as common editable settings, avoiding raw keys, `Auto-inferred field metadata.` and configuration items without help buttons from entering the Chinese interface; these keys can still be retained and maintained through `.env` files or import/export capabilities.

Exception: Dynamic channel detail keys declared by `LLM_CHANNELS` (such as `LLM_DEEPSEEK_API_KEY`, `LLM_MY_PROXY_MODELS`) will be retained in the configuration interface response for the "AI Model Integration" editor to read and save; they are not displayed as common configuration cards, nor do they reuse the operational hiding semantics of `WEB_SETTINGS_HIDDEN_FROM_UI`.

Low-frequency/operational `.env` variables that are temporarily not included in the Web settings page display include `DATABASE_PATH`, `SQLITE_*`, `USE_PROXY`, `PROXY_HOST`, `PROXY_PORT`, etc. If these fields need to be edited in the Web in the future, they should first be formally registered in `src/core/config_registry.py` and have their help metadata completed, rather than relying on automatic inference.

### Coverage Boundaries

- The `settings.llm_channel.*` series in `settingsHelp.ts` represents internal field explanations for the LLM channel editor, which are only used for frontend rendering and do not correspond to individual configuration items in `.env`; this is a deliberate "built-in extension" design in PR2 to improve editor usability.
- All other help copy should map from the `help_key` of a field in `src/core/config_registry.py` to the backend registration metadata, making it easier to maintain collectively alongside the document sources and `warning_codes`.

## Source of Truth Priority

When adding or modifying help copy, verify against the following locations in order of priority:

1. `.env.example`: Configuration key names, default values, example formats, and sensitive placeholders.
2. `docs/full-guide.md`: Main configuration descriptions, execution entry points, and deployment context.
3. `docs/LLM_CONFIG_GUIDE.md`, `docs/llm-providers.md`: LLM priorities, Channels, provider/model, compatibility boundaries, and troubleshooting instructions.
4. Topic-specific documents: For example, `docs/bot/feishu-bot-config.md`, `docs/deploy-webui-cloud.md`, `docs/desktop-package.md`.
5. Code implementation and tests: When the documentation is inconsistent with the code, the executable implementation takes precedence, and the documentation should be corrected accordingly.

## Maintenance Boundaries

- Help copy cannot change configuration saving, validation, runtime priority, `.env` writeback, or environment variable override semantics.
- Do not display real keys, accounts, tokens, full Webhook values, or local absolute paths.
- If LLM-related examples include specific provider prefixes, model names, or Base URLs, they must be traceable to the current repository documentation or official sources; otherwise, placeholders or links to the source of truth should be used.
- Do not make standalone commitments in the settings help regarding the availability of third-party models/APIs, LiteLLM compatibility windows, or provider fallback rules; when changes are needed, the topic-specific documents and PR compatibility statements must be updated in sync.
- The Chinese and English copies should maintain the same semantic scope. If only one language is updated, the reasons must be specified in the delivery notes.
- Keep the initial short descriptions concise, and place detailed explanations in the help dialog to avoid duplication between hover tooltips and persistent short descriptions.

## Restart Semantics

Saving settings usually only writes to `.env` and triggers a runtime-reloadable configuration refresh. The help copy and `warning_codes` must explicitly distinguish between the following scenarios:

- `WEBUI_HOST`, `WEBUI_PORT`: Listening addresses and ports are only bound at process startup. After saving, the current process, Docker container, or service manager must be restarted for changes to take effect.
- `RUN_IMMEDIATELY`: Single-run configuration during the startup phase of non-schedule mode. Saving this will not immediately trigger analysis in already running WebUI/API processes.
- The Web settings page does not directly expose internal keys like `SCHEDULE_TIME`, `SCHEDULE_TIMES`, or `SCHEDULE_RUN_IMMEDIATELY`; users maintain the enabled state, multiple execution times, and execute-once-now actions via the "Scheduled Tasks" card.
- `SCHEDULE_ENABLED`: Long-running WebUI/API/Desktop processes (including `python main.py --serve --schedule`) will start or stop the runtime scheduler according to the new value after saving; pure CLI schedule mode (`python main.py --schedule`) still runs with the parameters and configuration at startup.
- `SCHEDULE_TIME`, `SCHEDULE_TIMES`: Not strictly required to restart. When `SCHEDULE_TIMES` is empty, `SCHEDULE_TIME` is used; the running scheduler will rebuild daily jobs according to the new times.
- `SCHEDULE_RUN_IMMEDIATELY`: Startup behavior in schedule mode. Saving this will not make the current process run an analysis immediately; for manual execution, use the run-now API of the runtime scheduler.
- The run-now API of the runtime scheduler only accepts requests when no analysis task is running; if an analysis is already executing, it returns a busy status, and the Web settings page will prompt to try again later.
