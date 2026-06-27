# LLM Provider Configuration Guide

This document is for first-time configuration users, explaining how to choose the LLM configuration method, how to map the Web settings page "AI Model Configuration" presets to `.env` / GitHub Actions, and how to handle common check errors.

> This page does not introduce new external providers, model names, or Base URL compatibility behaviors. It only organizes configuration references and official sources; actual compatibility is still subject to the repository's current runtime dependencies and test conclusions.

> - Runtime Base: `requirements.txt` currently locks `litellm>=1.80.10,!=1.82.7,!=1.82.8,<2.0.0`, and compatibility semantics are subject to the implementation under this version constraint.
> - Verification Loop: System configuration path regression can be found in `tests/test_system_config_service.py` and `tests/test_system_config_api.py`. Web side configuration page interaction regression can be found in the existing component test cases.
> - Fallback Path: Keep old variables without automatic migration; you can roll back via Web/Desktop export backup followed by `POST /api/v1/system/config/import`, or manually restore historical `LLM_*` / `LITELLM_*` / `AGENT_*` / `VISION_MODEL` configurations.

Actually available models, quotas, regional restrictions, and prices are subject to the consoles of each provider. If the model list retrieval fails, the model name can be filled in manually in the Web interface. The provider capability tags, official source links, and configuration notes displayed on the Web settings page are from static provider templates. They are for configuration reference only and do not represent that runtime capabilities have been verified.

## Choose Configuration Method First

| Method | Who is it for | Key Variables | Description |
| --- | --- | --- | --- |
| Minimalist legacy | Users who just want to quickly run a single model | `LITELLM_MODEL` + corresponding provider key | Minimum variables, suitable for local quick start; not suitable for complex fallbacks. |
| Channels | Users who need multiple providers, multiple keys, or fallbacks | `LLM_CHANNELS` + `LLM_<CHANNEL>_*` | Recommended default path; the Web settings page also saves configurations at this layer. |
| YAML | Users familiar with LiteLLM routing, load balancing, and enterprise gateways | `LITELLM_CONFIG` / `LITELLM_CONFIG_YAML` | Highest priority; once effectively active, Channels and legacy will no longer participate in the request. |

The priority remains unchanged: `LITELLM_CONFIG` / `LITELLM_CONFIG_YAML` > `LLM_CHANNELS` > legacy provider keys. P4 only adds documentation, and does not migrate, clear, or silently rewrite old configurations.

The generation backend configuration is a outer-layer runtime choice contract. Phase 2 supports `GENERATION_BACKEND=litellm|codex_cli`, but `codex_cli` is a local CLI backend, not a LiteLLM provider; do not configure it as `LITELLM_MODEL=codex_cli/...`. The `codex_cli` preset uses `codex exec --output-last-message <temp-file> -` to read the final response. Codex CLI will still print the same final response to stdout, and DSA will exclude this duplicate content from stdout diagnostic previews and output size statistics. Diagnostics of stdout/stderr along with the final response are together constrained by the `GENERATION_BACKEND_MAX_OUTPUT_BYTES` total limit, returning a structured `output_too_large` error when exceeded. Official references can be found at [Codex non-interactive mode](https://developers.openai.com/codex/noninteractive) and [Codex CLI command line options](https://developers.openai.com/codex/cli/reference). This repository currently only verifies `codex-cli 0.142.0` and does not declare a wider minimum version. An empty `GENERATION_FALLBACK_BACKEND=` value will disable backend-level fallback in local `.env`, defaulting back to `litellm` if unconfigured. The default GitHub Actions workflow will explicitly use `litellm` if this variable is unconfigured; to disable fallback, you can set it to the primary backend to perform a self no-op. Agent tool calls still use LiteLLM; the Web settings page only exposes `AGENT_GENERATION_BACKEND=auto|litellm`, and manually typing `codex_cli` will not enable text-only Agent mode, but will instead return a clear unsupported tool-calling diagnostic.

Local CLI Backend does not mean offline models. Docker, cloud servers, and CI do not naturally possess local CLI login sessions. DSA does not read Codex credential files, but subprocesses may use the CLI's own login state. Stock codes, news, holdings context, analysis prompts, and report drafts might be processed by the services behind the corresponding CLI.

## Web Settings Page Path

It is recommended to prioritize using the Web settings page to complete the Channels configuration:

1. Open the "AI Model Configuration" section of the settings page.
2. Select the provider preset in "Quick Add Channel".
3. Fill in the API Key, and click "Get Models" if necessary.
4. Select the primary model, Agent primary model, fallback model, and Vision model, then save.
5. Click "Test Connection" to confirm authentication, model names, quota, and response formats are normal.
6. To confirm JSON / tools / stream / vision capabilities, manually check "Runtime Capability Detection" before triggering. This detection produces real LLM requests, and the result only represents a single best-effort detection for the current account, model, and endpoint. It will not write back to `.env` nor block saving.

## Channels Examples

### DeepSeek Official Channel

```env
LLM_CHANNELS=deepseek
LLM_DEEPSEEK_PROTOCOL=deepseek
LLM_DEEPSEEK_BASE_URL=https://api.deepseek.com
LLM_DEEPSEEK_API_KEY=sk-xxx
LLM_DEEPSEEK_MODELS=deepseek-v4-flash,deepseek-v4-pro
LITELLM_MODEL=deepseek/deepseek-v4-flash
```

### OpenAI-compatible Aggregated or Custom Gateway

```env
LLM_CHANNELS=my_proxy
LLM_MY_PROXY_PROTOCOL=openai
LLM_MY_PROXY_BASE_URL=https://your-proxy.example.com/v1
LLM_MY_PROXY_API_KEY=sk-xxx
LLM_MY_PROXY_MODELS=gpt-5.5,claude-sonnet-4-6
```

OpenAI-compatible Base URL should only be filled up to the provider compatibility entry point, without appending `/chat/completions`. Local `.env`, Docker, and self-hosted scripts can directly use custom channels. GitHub Actions requires the workflow to explicitly pass variables with the same name `LLM_MY_PROXY_*`.
The same applies to the Xiaomi MiMo example: suitable for local `.env`, Docker, or self-hosted scripts. If using `LLM_CHANNELS=mimo` in GitHub Actions, you need to manually add `LLM_MIMO_*` mapping in the workflow for it to take effect.

## Common Provider Presets

| Provider | Channel Name | Protocol | Base URL | Model Examples |
| --- | --- | --- | --- | --- |
| AIHubmix | `aihubmix` | `openai` | `https://aihubmix.com/v1` | `gpt-5.5,claude-sonnet-4-6,gemini-3.1-pro-preview` |
| Anspire Open | `anspire` | `openai` | `https://open-gateway.anspire.cn/v6` (Example) | `Doubao-Seed-2.0-lite,Doubao-Seed-2.0-pro,qwen3.5-flash,MiniMax-M2.7` (Example) |
| OpenAI | `openai` | `openai` | `https://api.openai.com/v1` | `gpt-5.5,gpt-5.4-mini` |
| DeepSeek | `deepseek` | `deepseek` | `https://api.deepseek.com` | `deepseek-v4-flash,deepseek-v4-pro` |
| Gemini | `gemini` | `gemini` | Leave blank | `gemini-3.1-pro-preview,gemini-3-flash-preview` |
| Anthropic Claude | `anthropic` | `anthropic` | Leave blank | `claude-sonnet-4-6,claude-opus-4-7` |
| Kimi / Moonshot | `moonshot` | `openai` | `https://api.moonshot.cn/v1` | `kimi-k2.6,kimi-k2.5` |
| Tongyi Qianwen / DashScope | `dashscope` | `openai` | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `qwen3.6-plus,qwen3.6-flash` |
| Zhipu GLM | `zhipu` | `openai` | `https://open.bigmodel.cn/api/paas/v4` | `glm-5.1,glm-4.7-flash` |
| MiniMax | `minimax` | `openai` | `https://api.minimax.io/v1` | `MiniMax-M3,MiniMax-M2.7,MiniMax-M2.7-highspeed` |
| Xiaomi MiMo | `mimo` | `openai` | Provided by official console (Actions not mapped by default) | Subject to official docs/console |
| Volcengine / Doubao | `volcengine` | `openai` | `https://ark.cn-beijing.volces.com/api/v3` | `doubao-seed-1-6-251015,doubao-seed-1-6-thinking-251015` |
| SiliconFlow | `siliconflow` | `openai` | `https://api.siliconflow.cn/v1` | `deepseek-ai/DeepSeek-V3.2,Qwen/Qwen3-235B-A22B-Thinking-2507` |
| OpenRouter | `openrouter` | `openai` | `https://openrouter.ai/api/v1` | `~anthropic/claude-sonnet-latest,~openai/gpt-latest` |
| Ollama | `ollama` | `ollama` | `http://127.0.0.1:11434` | `llama3.2,qwen2.5` |

## Official Sources and Compatibility

| Provider | Official Source | Compatibility Notes |
| --- | --- | --- |
| Anspire Open | [Anspire Open](https://open.anspire.cn/?share_code=QFBC0FYC) | `ANSPIRE_API_KEYS` can be used for LLM gateways and search when higher priority OpenAI-compatible sources are not configured. The page and `.env` default example is `openai/Doubao-Seed-2.0-lite` + `https://open-gateway.anspire.cn/v6`. Availability is subject to the console and model permissions. |
| OpenAI | [Model List](https://platform.openai.com/docs/models) | The official model page suggests starting from `gpt-5.5`, and using `gpt-5.4-mini` or `gpt-5.4-nano` for low-latency/low-cost scenarios. |
| DeepSeek | [Quick Start](https://api-docs.deepseek.com/) | The official OpenAI Base URL is `https://api.deepseek.com`. `deepseek-chat` / `deepseek-reasoner` will be deprecated on 2026-07-24. Current templates use `deepseek-v4-flash` / `deepseek-v4-pro` directly. |
| Gemini | [Model List](https://ai.google.dev/gemini-api/docs/models) | Gemini 3.1 Pro / Gemini 3 Flash are still in preview; for production stability, you can change back to Gemini 2.5 stable models in the console. |
| Anthropic Claude | [Model Overview](https://docs.anthropic.com/en/docs/about-claude/models/all-models) | Claude's current API IDs include `claude-sonnet-4-6` and `claude-opus-4-7`. Sonnet is more suitable as a default cost-performance entry point. |
| Kimi / Moonshot | [Kimi K2.6 Quick Start](https://platform.kimi.com/docs/guide/kimi-k2-6-quickstart), [Model List](https://platform.kimi.com/docs/models) | Official recommends `kimi-k2.6`. The `kimi-k2` series will go offline on 2026-05-25. The old `moonshot-v1-*` models are kept only as choices for stable legacy workloads. |
| Tongyi Qianwen / DashScope | [Text Generation](https://help.aliyun.com/zh/model-studio/text-generation-model/) | Model Studio recommends `qwen3.6-plus`. After confirming the effects, `qwen3.6-flash` can be used to reduce costs. |
| Zhipu GLM | [Model Overview](https://docs.bigmodel.cn/cn/guide/start/model-overview), [GLM-5.1](https://docs.bigmodel.cn/cn/guide/models/text/glm-5.1) | `glm-5.1` is the current flagship; `glm-4.7-flash` serves as a lightweight/free model example. |
| MiniMax | [OpenAI API Compatibility](https://platform.minimax.io/docs/api-reference/text-chat), [Get Models API](https://platform.minimax.io/docs/api-reference/models/openai/list-models), [Pricing](https://platform.minimax.io/docs/guides/pricing-paygo) | The official OpenAI-compatible Base URL is `https://api.minimax.io/v1`, listing `MiniMax-M3` (default, supports image input, officially supports up to 1M input context, pricing splits into two tiers: `<=512K` and `>512K` input), `MiniMax-M2.7`, `MiniMax-M2.7-highspeed`, and the Legacy model `MiniMax-M2.5`. This repository's fallback cost estimation conservatively registers M3 under the `<=512K` pricing tier, keeping the legacy pricing for M2.5 to support historical configurations. Under Chinese coding tool scenarios, `.com`/Anthropic dedicated endpoints may be used, subject to the console. |
| Xiaomi MiMo | Official Docs / Console | Currently accessed via OpenAI-compatible mode. Base URL, model names, and permissions are subject to the MiMo official docs/console. The `mimo` channel is not explicitly mapped in the repository's default workflow. To use it in Actions, please follow the "GitHub Actions Configuration" section to add custom mappings. |
| Volcengine / Doubao | [Online Inference (General)](https://www.volcengine.com/docs/82379/2121998), [Model List](https://www.volcengine.com/docs/82379/1949118) | Official example uses `https://ark.cn-beijing.volces.com/api/v3` and `doubao-seed-1-6-251015`. If using Coding Plan, please use its dedicated Base URL and model names; do not apply the online inference templates in this table. |
| SiliconFlow | [Model List](https://docs.siliconflow.cn/quickstart/models), [Get Model List API](https://docs.siliconflow.cn/cn/api-reference/models/get-model-list) | Platform models are updated in real time, and `/models` requires an API Key. The template only provides examples of common new models. It is recommended to click "Get Models" on the Web settings page to confirm account visibility before saving. |
| OpenRouter | [Models API](https://openrouter.ai/docs/api/api-reference/models/get-models) | OpenRouter supports latest router aliases like `~anthropic/claude-sonnet-latest` and `~openai/gpt-latest`. A manual live smoke test on 2026-05-03 passed with Claude Sonnet latest as the default example, while GPT latest remains as an alternative switchable based on account permissions. |
| LiteLLM | [OpenAI-Compatible Endpoints](https://docs.litellm.ai/docs/providers/openai_compatible) | OpenAI-compatible endpoints require the runtime model to be written as `openai/<model>`. Base URL only fills up to the provider compatibility entry point, without appending `/chat/completions`. |

The presets on this page only ensure the configuration shape aligns with the OpenAI-compatible routing rules of the current dependencies. Actual connectivity still depends on the provider account permissions, region, quota, and model activation status. The current LiteLLM version constraint is `litellm>=1.80.10,!=1.82.7,!=1.82.8,<2.0.0` (see `requirements.txt`), keeping the historical minimum version, explicitly excluding PyPI incident versions, and avoiding automatic entry of future major versions.

## OpenAI-compatible and LiteLLM Rules

- The channel `protocol` for OpenAI-compatible providers is usually `openai`.
- The runtime model name is usually written as `openai/<model>`; for example, `gpt-5.5` in a custom gateway can be routed by LiteLLM as `openai/gpt-5.5`.
- Names like `Qwen/...` and `deepseek-ai/...` are provider or model repository organization name prefixes, which are not equivalent to LiteLLM provider prefixes. Do not misinterpret them as `provider/model` routing simply because they contain slashes.
- Base URL should only contain the compatible entry point provided by the vendor or gateway, typically ending in `/v1`, `/api/v3`, or the path specified in vendor docs. Do not manually append `/chat/completions`.
- If using YAML mode, configure according to the native semantics of LiteLLM `model_list` / `litellm_params`. When YAML is active, its priority is higher than Channels.

## GitHub Actions Configuration

The repository's default `.github/workflows/00-daily-analysis.yml` will only pass through environment variables explicitly listed in the workflow. When using channel mode, first set `LLM_CHANNELS` in Repository Variables or Secrets, then complete the corresponding `LLM_<CHANNEL>_*` variables according to the channel name.

| Field | Recommended Location | Description |
| --- | --- | --- |
| `LLM_CHANNELS` | Variables or Secrets | Comma-separated channel names, e.g., `deepseek,minimax,volcengine`. |
| `LLM_<CHANNEL>_PROTOCOL` | Variables or Secrets | Non-sensitive, typically `openai`, `deepseek`, `gemini`, `anthropic`, or `ollama`. |
| `LLM_<CHANNEL>_BASE_URL` | Variables or Secrets | Prefer Variables for non-sensitive values; private gateway addresses can be placed in Secrets. |
| `LLM_<CHANNEL>_MODELS` | Variables or Secrets | Non-sensitive model list, comma-separated. |
| `LLM_<CHANNEL>_ENABLED` | Variables or Secrets | Optional, enabled by default when unconfigured; set to `false` to skip the channel. |
| `LLM_<CHANNEL>_API_KEY` / `LLM_<CHANNEL>_API_KEYS` | Secrets | Key fields must be placed in Repository Secrets; same-name Variables will not be read by the workflow. |
| `LLM_<CHANNEL>_EXTRA_HEADERS` | Secrets or Variables | JSON string; should be placed in Secrets if it contains auth, tenant, organization, or private gateway details. |
| `LITELLM_CONFIG` | Variables or Secrets | YAML file path; when used with `LITELLM_CONFIG_YAML`, the workflow will write to this path. |
| `LITELLM_CONFIG_YAML` | Secrets Preferred | The YAML content itself may contain private gateways or headers; recommended to place in Secrets. |
| `LLM_USAGE_HMAC_SECRET` | Secrets | Optional; configure the same high-entropy random key (e.g., `openssl rand -hex 32`) only when you need to compare usage message HMACs across different deployments. Do not place in Variables or commit to version control. |
| `LLM_USAGE_HMAC_KEY_VERSION` | Variables or Secrets | Optional; update the version tag when rotating `LLM_USAGE_HMAC_SECRET` to avoid comparing HMACs generated by different keys. |

The default workflow explicitly maps `primary`, `secondary`, `aihubmix`, `anspire`, `deepseek`, `dashscope`, `zhipu`, `moonshot`, `minimax`, `volcengine`, `siliconflow`, `openrouter`, `gemini`, `anthropic`, `openai`, `ollama`. `mimo` is not mapped in the default workflow. If using `mimo` (or any unlisted channel name), in addition to configuring the corresponding `LLM_<CHANNEL>_*` variables in Variables/Secrets, you must also add the corresponding env mapping in the workflow. Local `.env`, Docker, and self-hosted scripts do not have this restriction.

When rolling back the HMAC telemetry explicit configuration, you can remove `LLM_USAGE_HMAC_SECRET` and restore or delete `LLM_USAGE_HMAC_KEY_VERSION`. When left blank, the system will fall back to the default behavior of generating `.llm_usage_hmac_secret` locally.

Ollama's default Base URL `http://127.0.0.1:11434` is mainly for local, Docker, or self-hosted runners that can access the service. GitHub-hosted runners usually do not have a local Ollama service, and configuring `LLM_CHANNELS=ollama` will likely fail to connect.

## Common Errors and Handling Recommendations

| `details.reason` / Symptom | Common Cause | Handling Recommendation |
| --- | --- | --- |
| `missing_api_key` | API Key is empty, or no non-empty segment remains after splitting `API_KEYS` by commas. | Fill in at least one valid key; except for local Ollama or localhost compatible services. |
| `api_key_rejected` | Provider returns 401 / 403, key is invalid, permissions are insufficient, or project is not activated. | Re-copy the key, check account project, organization, region, and model permissions. |
| `insufficient_balance` | Insufficient balance, billing not activated, or package quota exhausted. | Confirm balance, billing status, and model packages in the provider console. |
| `quota_exceeded` | Account or organization quota exhausted. | Check packages, project limits, organization limits, and the provider billing page. |
| `rate_limit` | RPM / TPM / concurrency limits triggered. | Reduce concurrency, switch to a lightweight model, or raise limits in the console. |
| `timeout` | Request timeout, which could be due to a slow network, slow provider response, or unresponsive local service. | Check proxies, firewalls, Base URL, model cold starts, and timeout settings. |
| `dns_error` | Domain name cannot be resolved. | Check Base URL spelling, DNS, proxies, and running environment network. |
| `tls_error` | TLS certificate, proxy, or man-in-the-middle certificate exception. | Check HTTPS certificate chain, corporate proxy, self-signed certificates, and system time. |
| `connection_refused` | No service on target port, or local service is not started. | Check Base URL, ports, firewalls; for Ollama, confirm local machine or runner can access the service. |
| `endpoint_not_found` | `/models` or chat endpoint path does not exist. | Confirm if the Base URL is filled up to the compatible entry point, without adding or missing vendor-required paths. |
| `invalid_url` | `base_url` contains unsupported forms (spaces/control characters, backslashes, `userinfo@host`, etc.) or insecure parsing semantics. | Clean up `LLM_<CHANNEL>_BASE_URL` (recommended to clear/delete this variable first), keeping the provider's default entry point; if a fixed gateway is needed, fill it in according to the official compatibility examples first. |
| `model_access_denied` | Best-effort model availability categorization based on observed provider messages: model might be disabled, not activated, invisible to the account, or the current key has no access. | Check the "Tested Model" in the test results, and confirm the model is activated in the provider console. Adjust model order, remove unavailable models, or click "Get Models" to verify account-visible models if necessary. |
| `provider_blocked` | The provider or transit gateway explicitly blocked this request, possibly due to account risk control, region, request source, model permissions, agent policies, or content security policies. | Check the "Tested Model" in test results and provider console logs. Check account/project status, region or source restrictions, gateway policies, and content security rules, rather than prioritizing Base URL, TLS, or local network troubleshooting. |
| `provider_prefix_mismatch` | LiteLLM provider prefix does not match the channel protocol. | OpenAI-compatible channels typically use `openai/<model>`. Do not mistake `Qwen/...` or `deepseek-ai/...` as provider prefixes. |
| `non_json` | The provider returns non-JSON or the proxy returns an HTML / text error page. | Check Base URL, gateway path, proxy error pages, and Chat Completions compatibility entry points. |
| `null_response` | LiteLLM did not return a parseable response object. | Check if the provider is compatible with Chat Completions; switch models or endpoints to retry if necessary. |
| `null_content` | Chat completion returned successfully but `content` is empty. | Switch to a model that supports text output, or check if tool / vision response is forced. |
| `malformed_choices` | Response is missing the compatible `choices` structure. | Confirm the endpoint is a Chat Completions compatible interface, not Embeddings, Responses, or other protocol entry points. |
| `capability_unsupported` | JSON / tools / stream / vision smoke parameters are not supported by the current model or endpoint. | Switch to a model supporting the capability, or treat the result as a capability diagnostic for the current account, model, and endpoint, which does not represent lack of support by the provider globally. |
| `unknown_error` | The provider or client threw an uncategorized exception. | Look at the original error in `details.message` / logs first, then troubleshoot sequentially by network, authentication, model name, and quota. |

The complete classification logic is subject to the error classification implementation in `src/services/system_config_service.py`.

`model_access_denied` is not an official error code mapping across providers. The reviewable evidence for this classification includes:

- SiliconFlow's official error handling documentation requires recording the HTTP error code and `message` during interface error troubleshooting. It states that 403 indicates insufficient balance or permissions, and other cases should refer to the error `message`, recommending switching to another model to confirm if the issue persists (Chinese: <https://docs.siliconflow.cn/cn/faqs/error-code>; English: <https://docs.siliconflow.cn/en/faqs/error-code>).
- In Issue #1208, a real sanitized sample from a SiliconFlow / OpenAI Compatible channel test returned `litellm.APIError: APIError: OpenAIException - Model disabled.` via LiteLLM.
- Online review record (2026-05-06T16:21:21Z): Under `litellm>=1.80.10,!=1.82.7,!=1.82.8,<2.0.0` constraints, local verification environment is Python `3.13.12`, LiteLLM `1.82.3`, Base URL `https://api.siliconflow.cn/v1`, model `Qwen/Qwen3-235B-A22B-Thinking-2507`. Direct connection to SiliconFlow Chat Completions returns HTTP `403` with response body `{"code":30003,"message":"Model disabled.","data":null}`. The same model via LiteLLM `completion(model="openai/Qwen/Qwen3-235B-A22B-Thinking-2507")` returns `APIError: OpenAIException - Model disabled.`.

Therefore, the current runtime treats this observed provider `message` as a best-effort model availability diagnostic rather than declaring it as an official cross-provider error code. The implementation only enters this diagnosis when the error text contains both `model` and a clear authorization, disablement, or unavailability signal; unmapped or semantically different provider texts will continue to go to the existing default diagnosis. `provider_blocked` is also a best-effort diagnostic based on explicit blocking text, used to distinguish provider/gateway policy blocks from local network, TLS, or model unavailability issues.

## Runtime Capability Detection Boundaries

- JSON / tools / stream / vision smoke tests must be explicitly triggered in the Web interface.
- Detection generates real LLM requests, which may incur token / image input charges, RPM/TPM limits, insufficient balance, or timeouts.
- Detection results only represent a single best-effort runtime result for the current account, model, and endpoint.
- Detection results will not write back to `.env`, nor will they prevent saving configurations.
- Capability detection failure is not equal to global lack of support by the provider. Failure may stem from account permissions, model not activated, endpoint region, balance, provider compatibility layer, or LiteLLM conversion path.
- The current implementation does not perform online smoke tests for all real providers. Compatibility is based on `litellm>=1.80.10,!=1.82.7,!=1.82.8,<2.0.0` (see `requirements.txt`), [LiteLLM Python SDK / OpenAI I/O format](https://docs.litellm.ai/), [LiteLLM OpenAI-compatible routing](https://docs.litellm.ai/docs/providers/openai_compatible), and the request shapes for OpenAI Chat Completions [JSON mode](https://platform.openai.com/docs/guides/structured-outputs?api-mode=chat), [tool calling](https://platform.openai.com/docs/guides/function-calling?api-mode=chat), [streaming](https://platform.openai.com/docs/guides/streaming-responses?api-mode=chat), and [vision input](https://platform.openai.com/docs/guides/images-vision?api-mode=chat).

## Rollback Methods

- Web settings page: Delete or disable the corresponding channel, then reselect the old primary model / Agent model / fallback.
- `.env`: Restore `LLM_*`, `LITELLM_MODEL`, `AGENT_LITELLM_MODEL`, `VISION_MODEL`, `LITELLM_FALLBACK_MODELS` from the backup.
- Back from Channels to legacy: Delete or empty `LLM_CHANNELS`, keeping the legacy provider key and `LITELLM_MODEL`.
- Back from YAML to Channels / legacy: Remove `LITELLM_CONFIG` / `LITELLM_CONFIG_YAML`; lower-layer configurations will take effect again after restarting.
- WebUI / Desktop: Restore using the configuration backup exported in System Settings.
- PR Rollback: Revert the corresponding docs PR; P4 does not involve configuration, data, or code migration.
