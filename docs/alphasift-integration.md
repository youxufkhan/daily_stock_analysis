# AlphaSift Stock Screening Integration Guide

AlphaSift is maintained as an independent repository and integrated into DSA as a stock screening engine. DSA does not enable it by default, nor does it copy AlphaSift's strategy logic into the main repository. Backend dependencies are installed via `requirements.txt`. Once enabled, it is called solely through the stable adapter layer `alphasift.dsa_adapter`.

## Current Approach

- Disabled by default: `ALPHASIFT_ENABLED=false`.
- Enable entry points: Toggle on via the Settings page or Stock Screening page, or configure `ALPHASIFT_ENABLED=true` in `.env`.
- Dependency source: Pin to the verified AlphaSift adapter layer commit in `requirements.txt`: `git+https://github.com/ZhuLinsen/alphasift.git@377049857cc04175dc3cca62121ee41adec6cdb8#egg=alphasift` (corresponding to commit `https://github.com/ZhuLinsen/alphasift/commit/377049857cc04175dc3cca62121ee41adec6cdb8`, from PRs `https://github.com/ZhuLinsen/alphasift/pull/16` and `https://github.com/ZhuLinsen/alphasift/pull/19`). This source covers the `alphasift.dsa_adapter` contract, `screen/list_strategies/get_status` calls, Tencent daily K-lines, Sina snapshots, source health, stale daily fallback, candidate quote context, as well as the LLM ranking `LLM_MAX_TOKENS` output limit and boundaries for not retrying JSON-mode repeatedly after timeouts.
- Repair installation source: `ALPHASIFT_INSTALL_SPEC` is still preserved, defaulting to the same trusted commit. It is no longer the main runtime installation path for the strategy list or stock screening APIs; it is used only for repair installations and source verification when explicitly calling `/api/v1/alphasift/install`. It falls back to the code constant `DEFAULT_ALPHASIFT_INSTALL_SPEC` only when not explicitly configured.
- Migration boundaries (explicit `.env` takes precedence):
  - If `.env` explicitly retains an old pin (such as `...de54ea0da367be85770d9589a5bf7ded4f62d386`), DSA will treat this value as a user override and will not automatically replace it with the new pin at runtime.
  - To enable the new commit after upgrading, please manually clean up or rewrite that line and rebuild the dependencies.
  - `ALPHASIFT_INSTALL_SPEC` is strictly bound to the `/api/v1/alphasift/install` allow-list. Modifying only `.env` without simultaneously reverting the `requirements.txt` and `src/config.py` constants will be rejected with `alphasift_install_spec_not_allowed`.
- Rollback methods:
  - Path A (quick business rollback, ~5 minutes): Set `ALPHASIFT_ENABLED=false` and restart to restore the original analysis pipeline.
  - Path B (adapter layer version rollback): Revert `requirements.txt`, `src/config.py` (`DEFAULT_ALPHASIFT_INSTALL_SPEC`), and `.env.example` placeholder values concurrently, reinstall dependencies, and rebuild the backend image/desktop package.
- Missing dependency boundaries: If the runtime environment lacks `alphasift.dsa_adapter`, `status` returns `available=false + diagnostics.reason=missing_module`; `strategies` and `screen` return `424` suggesting execution of `pip install -r requirements.txt` or rebuilding Docker/desktop backend artifacts. It will not automatically execute `pip install` during business requests.
- Runtime exception boundaries: If the adapter layer can be imported but `get_status()` throws an error or returns `available=false`, DSA returns `424 + diagnostics` to preserve troubleshooting diagnostics, preventing masking of real runtime errors with re-installations.
- Strategy ownership: Strategy lists, strategy parameters, market-wide snapshots, initial screening, factor scoring, and LLM re-ranking are handled by AlphaSift. DSA is responsible for toggles, API wrappers, data providers, rendering, and error prompts.

## External Contract Source and Migration Boundaries

- External contract basis: The current AlphaSift runtime contract (including hot cache and topic details fields for `schema_version=2`) corresponds to GitHub commit `https://github.com/ZhuLinsen/alphasift/commit/377049857cc04175dc3cca62121ee41adec6cdb8`.
  This commit takes effect in DSA via the following links: `requirements.txt` installation pin, `src/config.py` default `DEFAULT_ALPHASIFT_INSTALL_SPEC`, and `.env.example` default example value.
- Upgrade path:
  - The deployment side only needs to run `git pull` + `pip install -r requirements.txt` + restart the service according to the deployment method.
  - Before adopting new behavior, confirm that `ALPHASIFT_INSTALL_SPEC` is not explicitly overridden with an old value.
  - If `ALPHASIFT_INSTALL_SPEC` has been manually configured, DSA only validates the source during `install` calls and does not perform silent migration at runtime or replace the original value.
- Rollback boundaries (two paths):
  - Path A (temporary business rollback, executable within 5 minutes): Set `ALPHASIFT_ENABLED=false` and restart the service/process. The core analysis, daily reports, and original LLM call pipelines are unaffected by this switch; this path does not affect dependency versions.
  - Path B (adapter layer version rollback): Revert `requirements.txt` and `src/config.py` (`DEFAULT_ALPHASIFT_INSTALL_SPEC`) to their old values, revert default examples in `.env.example` accordingly, rebuild the backend image/desktop backend artifacts (equivalent to a full revert of this PR), and restart. Reverting `ALPHASIFT_INSTALL_SPEC` by modifying only `.env` will be rejected by the current allow-list; it must be reverted along with `requirements.txt` and the code allow-list.
  - Installation endpoint description: `/api/v1/alphasift/install` only allows sources in the current code's `ALLOWED_ALPHASIFT_INSTALL_SPECS` (currently a single-value set). If there is a genuine need to temporarily use other sources, manually install them in the environment, confirm that the adapter layer can be imported, and then restart the service.
- Compatibility description: `ALPHASIFT_INSTALL_SPEC` only affects source validation during `install` calls; the constants in `requirements.txt` and `src/config.py` are the actual runtime source code constraints. `status` returns `install_spec_is_default` to quickly determine whether the current configuration matches the default source in the DSA code.

- DSA enhancement: AlphaSift uses the DSA provider context to supplement only Top candidates with lightweight real-time market data and fundamental contexts before LLM re-ranking, and does not fetch news during the initial screening phase. The DSA API return phase appends news and auxiliary summaries for the final Top candidates, and records reuse or completion status via `dsa_enrichment`.
- Daily K-line feature supplement: When DSA calls AlphaSift, it will prioritize reusing the DSA historical market data loading pipeline (database cache, Tushare, Efinance, Akshare, Pytdx, Baostock, Yfinance, and other fallbacks). It falls back to AlphaSift's original daily data source only when no data is available from the DSA pipeline, reducing the risk of a single upstream timeout dragging down stock screening.
- LLM environment: When DSA calls AlphaSift, it bridges the parsed `LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, `LLM_CHANNELS`, `LLM_<NAME>_*`, `LITELLM_CONFIG`, channel extra request headers, and api keys for each model. AlphaSift still uses its own `.env`/environment variables when running independently. `LLM_TIMEOUT_SEC` and `LLM_MAX_TOKENS` can be read by the AlphaSift stock screening LLM re-ranking to limit the single-request duration and output token ceiling, respectively.
- Snapshot source: When DSA calls AlphaSift, if `SNAPSHOT_SOURCE_PRIORITY` is not explicitly configured, it is injected in token-aware order: `tushare,sina,efinance,akshare_em,em_datacenter` when `TUSHARE_TOKEN` is present, and `sina,efinance,akshare_em,em_datacenter` when the token is absent. It also injects `DAILY_SOURCE=auto` and default candidate contexts `news,fund_flow,announcement,quote`. Explicitly configured source orders and candidate context providers are preserved as-is.
- Latest AlphaSift capabilities: The locked commit `377049857cc04175dc3cca62121ee41adec6cdb8` includes stock screening pipeline performance optimizations, Tencent daily K-lines, Sina snapshots, source health, stale daily fallback, candidate quote context, LLM ranking timeout/max tokens boundaries, last-good snapshot fallback, daily history caching, industry/concept provider caching, hotspot/industry heat factors, hotspot theme boards, and local scorecard/post-analysis metadata. When called, DSA will inject isolated cache default paths `data/alphasift`, `data/alphasift/snapshot.last_good.json`, `data/alphasift/daily_history`, and `data/alphasift/industry_provider_cache`. The Web screening page provides a manual refresh entry for "Hotspot Themes". Requests to `/api/v1/alphasift/hotspots` will explicitly use the `akshare` provider to prioritize pulling specific concept/theme abnormalities (e.g., real-time sector movements like molybdenum, lead-zinc, copper, diagnostic services, etc.), with industry sectors as a backup. By default, when the page is opened, it preferentially reads the last successful hotspot cache containing at least 3 items; clicking refresh pulls data in real-time and overwrites the cache. When real-time pulling fails, it tries to roll back to the old cache. If the AlphaSift contract layer returns hotspots with few items or missing critical fields like price change percentages, DSA will replace them directly with Eastmoney sector abnormality boards. Clicking a theme requests `/api/v1/alphasift/hotspots/{topic}` to display the fermenting timeline and concept stocks. Theme details have a separate DSA-side 30-minute disk cache located at `data/alphasift/hotspot_details` or custom `ALPHASIFT_DATA_DIR/hotspot_details`. Reopening the same theme will preferentially return cached data, falling back to expired cache when real-time details fail. Manually refreshing the hotspot list while keeping the current theme passes `refresh=true` to bypass details caching. The DSA deep-analysis callback of AlphaSift will not be triggered by default, preventing unexpected recursion expansion.
- Hotspot refresh fault tolerance: The direct Eastmoney hotspot connection source performs a short backoff retry upon encountering connection drops, timeouts, or `Connection aborted`. When manual refresh fails and no valid hotspot cache is available, `/api/v1/alphasift/hotspots` returns a stable empty state payload with `source_errors=["eastmoney_hotspot_unavailable"]` and a user-readable `message`. The original exception is preserved only in server logs or diagnostic channels. Desktop updates preserve `data/alphasift/hotspots.json`, `data/alphasift/hotspot.history.jsonl`, `data/alphasift/hotspot_details`, and `data/alphasift/snapshot.last_good.json` to prevent losing the last-good cache after updates.
- Hotspot data source supplement: The DSA provider uses direct HTTP logic. The Eastmoney sector fallback source uses `push2.eastmoney.com/api/qt/clist/get` and retains fields like price change percentage, top stock, and count of advancing/declining stocks. Theme details cache and merge Eastmoney constituents, Tonghuashun page parsing, and sector movement leading stocks fallbacks within a single provider lifecycle, prioritizing returning multiple concept stocks. Fermentation timelines are aggregated and shown by date to avoid splitting observations during the same trading session into multiple timestamps. Event catalysts no longer use static text built into DSA; they display the real information retrieved from the AlphaSift contract timeline, Tonghuashun summaries, configured news search sources, or Eastmoney sector movements. Messages hit by news search are preferentially compressed into a single theme catalyst summary using the configured LLM, falling back to local short summaries if the LLM is unavailable, avoiding displaying full reports in the timeline.
- Risk warning: The front-end Settings page and Stock Screening page display third-party source and investment risk disclosures; they will not interrupt users with popups.

## AlphaSift Adapter Layer Requirements

AlphaSift needs to provide the `alphasift.dsa_adapter` module and maintain the following stable functions:

- `/api/v1/alphasift/hotspots` supports `include_details=true`: The list response will attempt to include the `details` mapping of top themes. This is enabled by default in the Web client to reuse fermentation timelines and concept stock caches in batches, reducing secondary waiting times when switching between different themes.

```python
def get_status() -> dict: ...
def list_strategies() -> list[dict]: ...
def screen(
    strategy: str,
    *,
    market: str = "cn",
    max_results: int = 20,
    use_llm: bool = True,
    context: dict | None = None,
) -> dict: ...
```

`get_status()` should return:

```json
{
  "available": true,
  "contract_version": "1",
  "version": "0.2.0",
  "strategy_count": 8,
  "supported_markets": ["cn"]
}
```

`list_strategies()` must return at least `id`, and should also return `name`, `description`, `category`, `tags`, `market_scope`.

`screen()` return value should include:

```json
{
  "run_id": "20260531-...",
  "strategy": "dual_low",
  "market": "cn",
  "snapshot_count": 100,
  "after_filter_count": 5,
  "llm_ranked": true,
  "llm_coverage": 1.0,
  "warnings": [],
  "source_errors": [],
  "candidates": []
}
```

Candidates should include `code`, `name`, `score`, `reason`, `risk_level`, `risk_flags`, `price`, `change_pct`, `amount`, `industry`, `factor_scores`, and LLM fields: `llm_score`, `llm_confidence`, `llm_thesis`, `llm_catalysts`, `llm_risks`, `llm_watch_items`, etc.

DSA will pass in the following under adapter layers supporting `context`:

```python
context = {
    "llm": {
        "model": "...",
        "fallback_models": [...],
        "channels": [...],
        "model_list": [...],
    },
    "dsa": {
        "contract_version": "1",
        "mode": "pre_rank_light",
        "max_candidates": 3,
        "include_news": False,
        "news_max_results": 0,
        "capabilities": ["candidate_context", "daily_history", "realtime_quote", "fundamental_context"],
        "get_candidate_context": callable,
        "get_daily_history": callable,
        "get_realtime_quote": callable,
        "get_fundamental_context": callable,
    },
}
```

AlphaSift will invoke the providers in `context["dsa"]` after L1 screening and before LLM re-ranking to supplement a limited number of Top candidates with DSA market data and fundamental lightweight contexts, returning `dsa_context` alongside the candidates. News search, full summaries, and missing field completions are executed by the DSA API during the final Top candidates stage; if candidates already carry full news contexts, the DSA API return phase will reuse these fields to avoid redundant requests.

The AlphaSift side has already provided DSA provider context support, DSA adapter contract, and supports reusing DSA's `LLM_TIMEOUT_SEC` in `ZhuLinsen/alphasift@377049857cc04175dc3cca62121ee41adec6cdb8`. The same pin also reads `LLM_MAX_TOKENS` to limit the output of LLM re-ranking, and no longer blindly retries requests without JSON mode after timeouts.

## DSA Backend Behavior

- `/api/v1/alphasift/status`: Returns toggle state, availability, default installation source identifier, and adapter layer metadata; it does not expose the full installation source.
- `/api/v1/alphasift/install`: Explicit endpoint for repair installation. Desktop mode (`DSA_DESKTOP_MODE=true`) does not require administrator sessions, whereas non-desktop deployments must enable `ADMIN_AUTH_ENABLED=true` and carry a valid administrator session, otherwise returning `401/403`. The endpoint only allows the default trusted installation source and forces a reinstallation of the locked commit to avoid residual older versions of the `alphasift` package.
- `/api/v1/alphasift/strategies`: Reads the AlphaSift strategy list. If `ALPHASIFT_ENABLED=true` but the adapter layer is missing or in an abnormal state, it returns `424 + diagnostics` without triggering runtime installations.
- `/api/v1/alphasift/screen`: Calls the adapter layer `screen(..., use_llm=True)` and temporarily injects the parsed DSA LLM environment during the call, passing structured LLM/DSA provider configurations to the adapter layer. AlphaSift only consumes lightweight DSA provider context before LLM re-ranking, prioritizing supplementing AlphaSift factor features through the DSA daily line pipeline. The DSA return phase appends news for the final Top candidates and reuses enhanced fields. Returns `424 + diagnostics when the adapter layer is missing or runtime exceptions occur, preserving original error boundaries.
- `/api/v1/alphasift/screen/tasks`: Background task entry point used by the Web/desktop stock screening page. It returns a `task_id` immediately upon submission, with the actual stock screening executing asynchronously in the shared task queue, avoiding browser long requests from timing out due to snapshot, market, news, or LLM delays.
- `/api/v1/alphasift/screen/tasks/{task_id}`: Queries the status of background stock screening tasks. Returns `pending/processing + progress/message` when running, returns the same candidate structures as `/screen` in `result` upon completion, and returns `failed + error` upon failure. It only accepts task IDs with `report_type=alphasift_screen`; ordinary analysis tasks will not be misread as screening results.

## Configuration Compatibility Boundaries (LLM / LiteLLM / Base URL)

- Compatibility semantics and version evidence (traceable):
  - Running dependency constraints: `requirements.txt` pins LiteLLM to `litellm>=1.80.10,!=1.82.7,!=1.82.8,<2.0.0` and installs the AlphaSift adapter layer via `git+https://github.com/ZhuLinsen/alphasift.git@377049857cc04175dc3cca62121ee41adec6cdb8`.
  - Document sources:
    - LiteLLM Providers: https://docs.litellm.ai/docs/providers
    - LiteLLM OpenAI-compatible: https://docs.litellm.ai/docs/providers/openai_compatible
    - LiteLLM model_list/proxy configuration (including `api_base`, `api_key`, `extra_headers`): https://docs.litellm.ai/docs/proxy/configs
    - OpenAI request semantics and authorization headers: https://platform.openai.com/docs/api-reference/making-requests, https://platform.openai.com/docs/api-reference/authentication

- Structural check clarification: This PR touches `.env.example`, `requirements.txt`, `src/config.py`, and this document because the AlphaSift dependency pin update and invocation runtime bridge need to transparently pass existing DSA LLM configurations to the external adapter layer. This PR does not upgrade the major version of LiteLLM, introduce new or renamed provider protocols, or modify the persistent parsing semantics of `LITELLM_MODEL`/`LITELLM_FALLBACK_MODELS`/`LLM_CHANNELS`/`LLM_<NAME>_*`.
- LLM runtime compatibility boundaries: AlphaSift does not alter the main configuration pipeline, it only injects parsed `LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, `LLM_CHANNELS`, and `LLM_<NAME>_*` into the process environment during calls. The fallback filtering behavior of managed providers retains the existing strategy, without silent migrations of historical configurations. `ALPHASIFT_ENABLED` is the only newly added persistent branch in this scenario.
- Note: This injection is a **short-term memory injection**. It does not rewrite `.env`, write back historical configurations, or silently migrate user-defined provider/model routing. Except for the AlphaSift stock screening capabilities themselves, other DSA business pipelines continue to execute with existing configurations upon failure or when disabled.
- Injection sources and rollback principles:
  - `LITELLM_MODEL` and `LITELLM_FALLBACK_MODELS` preferentially originate from routes already declared by DSA: `LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS`, and `llm_model_list`. Undeclared custom providers/models will retain user original configurations and will not be rewritten.
  - `OPENAI_BASE_URL` preferentially reuses the main configuration's `OPENAI_BASE_URL`. It falls back to the `LLM_CHANNEL` base_url declared as openai only when unconfigured; it will not overwrite private gateways or alias configurations in the main setup.
  - `LLM_<NAME>_API_KEYS/BASE_URL/MODELS` are only merged and injected according to declared channels; undeclared channels will not receive new injected fields.
- If there are already custom model names, channels, Base URLs, or extra headers, enabling/retrying AlphaSift will not automatically overwrite `.env`. To roll back, restore according to the original configuration:
  - Rollback to old model names: Modify `LITELLM_MODEL`, `LITELLM_FALLBACK_MODELS` directly, or clear custom `LLM_CHANNELS`.
  - Restore old channels: Keep historical `LLM_<NAME>_API_KEYS/BASE_URL` and restart the configuration to take effect, without executing extra migration scripts.
- Compatibility validation basis (operations verification):
  - Dependency version basis: The current server constraint is `litellm>=1.80.10,!=1.82.7,!=1.82.8,<2.0.0` (see `requirements.txt`). AlphaSift only reuses the provider/model parsing, `model_list`, and invocation parameter semantics of this dependency.
  - Official provider/model basis: The LiteLLM Providers documentation ([https://docs.litellm.ai/docs/providers](https://docs.litellm.ai/docs/providers)) defines provider prefixes; the OpenAI-compatible documentation ([https://docs.litellm.ai/docs/providers/openai_compatible](https://docs.litellm.ai/docs/providers/openai_compatible)) explains the compatible semantics of `openai/<model>`, `api_base`, and `api_key`.
  - Official `model_list`/extra headers basis: The LiteLLM config documentation ([https://docs.litellm.ai/docs/proxy/configs](https://docs.litellm.ai/docs/proxy/configs)) indicates that `litellm_params` supports `model`, `api_base`, `api_key`, and `extra_headers`. DSA only converts declared channels into similar structures and passes them to AlphaSift, without introducing new model routing mappings or performing provider mode migrations.
  - Compatible header semantics basis: OpenAI request conventions ([https://platform.openai.com/docs/api-reference/making-requests](https://platform.openai.com/docs/api-reference/making-requests)) and authentication conventions ([https://platform.openai.com/docs/api-reference/authentication](https://platform.openai.com/docs/api-reference/authentication)) correspond to the transmission behavior of `Authorization` and custom headers. `extra_headers` is only used to supplement session headers, not to rewrite model routing.
  - The rollback path is "turn off AlphaSift in Settings page or keep `ALPHASIFT_ENABLED=false`" while retaining the original `LITELLM_*` and `LLM_*` configurations. If failure is triggered, verify the `diagnostics` in `status`/`screen` first before restarting the service.
- Evidence of preserving old configurations:
  - `_alphasift_runtime_env()` in `src/services/alphasift_service.py` saves identical `os.environ` values before calling and restores or deletes temporarily added keys item by item after the call. This path does not call `dotenv_values()` to write back, nor does it modify the `.env` file.
  - `_build_alphasift_runtime_env()` in `src/services/alphasift_service.py` only generates a temporary env dict from the current `Config`. Undeclared channels will not generate `LLM_<NAME>_*`, and existing custom provider/model/base URLs will not be renamed or cleaned up.
  - `tests/test_alphasift_api.py` covers `test_screen_bridges_dsa_llm_config_into_alphasift_runtime`, `test_screen_bridges_legacy_openai_fields_into_alphasift_runtime_env`, `test_screen_injects_openai_compatible_model_headers_into_alphasift_litellm_calls`, `test_screen_disabled_preserves_existing_llm_env_state`, and `test_screen_filters_undeclared_managed_fallbacks_for_dsa_routes`, proving that injections, OpenAI-compatible headers/base URLs, disabled states, and undeclared fallbacks do not rewrite users' original configurations.
- Failure visibility: The `status`/`screen` endpoints return clear error codes and `messages`. The front-end Settings page or Stock Screening page will display errors like `403/424/400/422` directly to the user, making it easy to locate and roll back to "disable AlphaSift + maintain original LLM running pipeline".

## Compatibility Acceptance Index (Verification Before Release)

- Dependency and source code constraint verification: `litellm` constraints in `requirements.txt` match `src/config.py`/`requirements.txt`.
- Hotspot contract compatibility verification: `docs/alphasift-integration.md`, `api/v1/endpoints/alphasift.py`, and `src/services/alphasift_service.py` maintain consistency on `hotspots`/`hotspots/{topic}` fields with `tests/test_alphasift_api.py`, defaulting to `snapshot.last_good` cache fallback before and after calls.
- External version source: The dependency source for this integration is `https://github.com/ZhuLinsen/alphasift/commit/377049857cc04175dc3cca62121ee41adec6cdb8`. Re-verification must replay imports and API contracts against this commit pin.
- Behavior verification: `_build_alphasift_runtime_env` and `_build_alphasift_context` in `src/services/alphasift_service.py` only write to the process environment during calls; `/api/v1/alphasift/screen`, `strategies`, and `status` do not write back to `.env` at runtime.
- Rollback verification: After disabling `ALPHASIFT_ENABLED` and restarting the configuration pipeline, the system restores the original `LITELLM_MODEL/FALLBACK_MODELS`, `LLM_CHANNELS`, and `LLM_*` running semantics, without executing migration cleanup scripts.
- Semantic source verification: The LiteLLM documentation (https://docs.litellm.ai/docs/providers), OpenAI-compatible documentation (https://docs.litellm.ai/docs/providers/openai_compatible) and LiteLLM configuration documentation (https://docs.litellm.ai/docs/proxy/configs) are used to crosscheck provider/model/base_url/extra_headers mapping pipelines.
- Status diagnostics: `/api/v1/alphasift/status` maintains compatible semantics of `200` + `available=false` when the AlphaSift package or `alphasift.dsa_adapter` is not installed; if unexpected exceptions occur during imports, `get_status()` calls, or returning structures, the backend logs warnings and appends a `diagnostics` field without revealing installation source plaintexts in responses, easing issue location from API status and server logs.

Error Strategy:

- Returns `403 alphasift_disabled` when not enabled.
- Returns `403 alphasift_install_spec_not_allowed` when the repair installation endpoint source is untrusted.
- Returns `424` when AlphaSift is not installed, the adapter layer is missing, or the adapter layer is not callable.
- Returns `400/422` when markets or strategies are rejected by the adapter layer.
- Returns `424 alphasift_screen_failed` when execution fails.

## Web Behavior

- The Settings page provides an AlphaSift toggle. Enabling it writes `ALPHASIFT_ENABLED=true` and checks if the adapter layer is available. If missing, it rolls back the toggle and prompts the user to run `pip install -r requirements.txt` or rebuild Docker/desktop backend artifacts.
- `ALPHASIFT_ENABLED` is the persistent state behind the "Enable screening" button and is not displayed repeatedly as a common data source configuration item.
- The Stock Screening page displays an enable button when not enabled; it reads the AlphaSift strategy list once enabled.
- Currently, only the A-share `cn` market is exposed.
- The default return count is 3 to prevent stock screening from being too slow or returning too many results.
- The Stock Screening page submits background tasks and polls status to retrieve results. Task IDs are saved in the current browser tab's `sessionStorage`, allowing the progress or final results to be restored when returning to the screening page after navigating away. If the backend restarts or the task is cleared, the frontend alerts that the task cannot be restored and allows running it again.
- The results page displays run ID, sample count, filtered count, whether LLM re-ranked, LLM coverage, and DSA enhancement counts. If AlphaSift returns warnings/source errors/LLM parse errors or `llm_ranked=false`, the page clearly displays the reason for degradation to avoid presenting local factor results as normal LLM judgments. Duplicate snapshot source fallback warnings/source errors are merged into a single "Data Source Degraded" prompt on the frontend.
- Expanding candidates displays AlphaSift summaries, factors, and LLM judgments. If enhanced by DSA, it also displays `DSA Enhanced Summary`, `DSA News`, and `DSA Enhanced Tips`.

## Desktop Instructions

The desktop application running from source code reuses the same Python backend environment and sets `DSA_DESKTOP_MODE=true`. If the adapter layer is missing when enabling via the Settings page, it prompts updating dependencies or rebuilding backend artifacts.

The packaged desktop application does not rely on runtime `pip install`. Windows/CI uses `scripts/build-backend.ps1` and macOS uses `scripts/build-backend-macos.sh`. Both execute `pip install -r requirements.txt` first, then validate and collect `alphasift.dsa_adapter` into PyInstaller artifacts. The release package is still disabled by default. When the user enables it via the Web Settings page, it checks the adapter layer first. If the packaged artifact is abnormally missing, the desktop backend should be rebuilt or updated.

## Docker Instructions

The Docker image aligns with the desktop release packages: `docker/Dockerfile` installs AlphaSift via `requirements.txt` and validates that `alphasift.dsa_adapter` can be imported. AlphaSift is still disabled by default at container runtime. When users enable it via `ALPHASIFT_ENABLED=true` or the Web Settings page, it uses the image-embedded dependencies. If the runtime environment lacks the adapter layer, the image should be rebuilt.

## Verification Records

- `python -m pytest tests/test_alphasift_api.py -q`
- `python -m pytest tests/test_main_schedule_mode.py -q -k "start_api_server_fails_before_thread_when_port_is_busy"`
- `python -m py_compile api/v1/endpoints/alphasift.py src/services/alphasift_service.py tests/test_alphasift_api.py src/config.py src/core/config_registry.py`
- `cd apps/dsa-web && npm run test -- alphasift.test.ts StockScreeningPage.test.tsx SettingsPage.test.tsx --run`
- `cd apps/dsa-web && npm run lint`
- `cd apps/dsa-web && npm run build`

## Rollback

- Turn off feature: Disable AlphaSift on the Settings page or configure `ALPHASIFT_ENABLED=false`.
- Version rollback: To downgrade the alphasift adapter layer, you must revert both the repository's `requirements.txt` and the trusted pins in `src/config.py`. Otherwise, modifying only the `ALPHASIFT_INSTALL_SPEC` in `.env` will be rejected by `alphasift_install_spec_not_allowed`. Rebuild dependencies and restart the service after confirmation.
- Special sources: To use an AlphaSift installation package outside the default sources, complete the manual installation in the backend Python environment and confirm that `alphasift.dsa_adapter` can be imported before restarting the service (do not trigger the allow-list verification path of `/api/v1/alphasift/install` before installation).
- Roll back code: Removing the AlphaSift API registration, Web stock screening entrance, and related configuration items restores the pipeline to its pre-integration state. It does not affect original stock analysis, report generation, or notification pipelines when disabled.
