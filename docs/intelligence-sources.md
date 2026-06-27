# Information / Intelligence Sources MVP

The first version capability of Issue #1707 focuses on "compliant information source collection, local accumulation, and queryable evidence", without mixing RSS/Atom into on-demand search semantics, and does not add a separate public opinion page by default.

## Scope of Capabilities

- Support configuring RSS / Atom HTTP(S) information sources.
- Support NewsNow HTTP JSON sources, with built-in mainstream financial sources such as Cailian Press Hot, Xueqiu Hot Stocks, Wall Street CN Flash, Jin10 Data, and Gelonghui Events by default.
- Support querying built-in RSS/Atom/NewsNow templates, and creating testable, startable/stoppable information sources from templates; all built-in default sources can also be created with one click.
- Save information source configuration, enabled status, scope, and the latest fetch status.
- Fetch items and store them in `intelligence_items`, saving title, summary, URL, source, publication time, fetch time, market, and scope.
- Deduplicate by URL; items without a URL use `no-url:intel:<hash>` as a fallback key.
- Support `symbol` / `market` / `sector` scopes, as well as `cn` / `hk` / `us` / `jp` / `kr` / `tw` / `global` market tags.
- Fetch batch processing uses fail-open: the failure of a single source will not block other sources or the main analysis pipeline.
- Support retention cleanup to prevent the information pool from growing infinitely.

## Safety Boundaries

Custom URLs undergo basic validation:

- Only absolute `http` / `https` URLs are allowed;
- Usernames/passwords in URLs are prohibited;
- `localhost`, `.local`, loopback addresses, private addresses, link-local addresses, reserved addresses, shared address blocks, and multicast addresses are prohibited;
- Environment proxies (e.g., `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`) are explicitly disabled during the resolution and fetching phases to prevent bypassing validation boundaries through environment proxies;
- The target host DNS resolution result is verified again during the actual connection phase to prevent resolution drift to restricted addresses after validation;
- The final URL after redirection will also be verified again;
- Error messages will desensitize common `token` / `key` / `secret` query parameters.

Explicit Non-goals: Do not do anti-scraping, simulated login, Cookie scraping, or unauthorized portal direct scraping.

## Configuration Items

```env
NEWS_INTEL_RETENTION_DAYS=30
NEWS_INTEL_FETCH_TIMEOUT_SEC=8
NEWS_INTEL_MAX_ITEMS_PER_SOURCE=50
NEWSNOW_BASE_URL=https://newsnow.busiyi.world
```

`NEWSNOW_BASE_URL` is used to construct `GET {NEWSNOW_BASE_URL}/api/s?id=<source_id>`.

**External Dependency Compatibility Note:**

- **Official Project & Deployment Guide**: https://github.com/qqhann/newsnow
- **Current Default Value** `https://newsnow.busiyi.world` is a public demo instance, **non-official deployment**, presenting the following risks:
  - May become unavailable due to official maintenance, rate limiting, or service shutdown
  - Stability, reliability, or data accuracy are not guaranteed; for demonstration and testing purposes only
  - All users point to the same public instance, which may cause rate limiting
- **Strongly Recommended for Production**: Build your own NewsNow instance or connect to a confirmed controllable private/enterprise deployment to ensure stability and data reliability

**API Contract Compatibility Verification (Must do before deployment):**

- Verify basic accessibility and response format:
  ```bash
  curl -sS "${NEWSNOW_BASE_URL}/api/s?id=cls-hot" | python -c "import sys, json; data=json.load(sys.stdin); assert isinstance(data, dict) and isinstance(data.get('items'), list); print('OK')"
  ```
- Detailed field compatibility can refer to automated tests: `test_newsnow_source_fetches_json_items`, covering fields such as `status`, `id`, `items[].title`, `items[].url`/`mobileUrl`, `items[].pubDate`/`items[].extra.date`, etc.
- **Deployed instances are not covered by automated launch guarantees**; if relying on the public demo instance, make sure to execute the verification above in the actual production environment before deployment.

## API

All endpoints are located at `/api/v1/intelligence`.

- `POST /sources`: Create information source.
- `GET /sources`: Query information sources.
- `GET /sources/templates?market=hk`: Query built-in information source templates.
- `POST /sources/templates/{template_id}`: Create information source from built-in template, with support for overriding name, enabled status, scope, and description.
- `POST /sources/defaults`: One-click creation of all built-in default sources; the endpoint is idempotent, and existing sources with the same name will return `created=false` without duplicate insertion. When `enabled` is not passed by default, they are created as `false`; pass `{ "enabled": true }` if you need them enabled by default.
- `POST /sources/test`: Test payload, does not write to database.
- `POST /sources/{source_id}/fetch?dry_run=false`: Fetch a single source.
- `POST /sources/fetch-enabled`: Fetch all enabled sources with fail-open.
- `GET /items?scope_type=market&market=cn&days=7`: Query information items.

## NewsNow Default Sources

NewsNow is not RSS, but a hot topic aggregation platform. DSA directly reads its JSON response via HTTP API without needing MCP:

```text
GET {NEWSNOW_BASE_URL}/api/s?id=cls-hot
```

This PR first integrates the following finance-related default sources to ensure that the workflow runs smoothly from "source configuration -> fetch -> database storage -> analysis reading":

- `cls-hot`: Cailian Press Hot, biased towards A-shares and theme hot spots.
- `xueqiu-hotstock`: Xueqiu Hot Stocks, biased towards individual stock attention.
- `wallstreetcn-quick`: Wall Street CN Flash, biased towards macro, commodities, and market events.
- `jin10`: Jin10 Data, biased towards global macro and foreign market events.
- `gelonghui`: Gelonghui Events, biased towards Hong Kong stocks and US-listed Chinese stocks context.

If more domestic platforms are needed, you can continue to manually add NewsNow sources via `POST /sources`, setting `source_type=newsnow` and `url` to `https://<your-newsnow>/api/s?id=<source_id>`. If RSS is preferred, you can also connect via `source_type=rss` using compliant RSS sources like RSSHub.

## Future Integration Recommendations

On top of the first version baseline, the analysis pipeline will read the local information pool on a best-effort basis:

- Individual stock traditional analysis will prioritize reading information for `symbol=<stock_code>`, and supplement it with market-level information for the same market; the content is appended to the existing `news_context` and saved along with the AnalysisContextPack summary and historical `news_content`.
- Agent analysis also injects local information evidence through `news_context`, preventing the Agent from having to search again to see accumulated news.
- Market review will merge market-level information from the same market into the market news list; source links will be visible in the Prompt, structured payload, and report news fields.
- This capability only adds a local information consumption path, without modifying model names, provider/base URL, default model strategies, rollback strategies, cleanup logic before `save_context_snapshot`, or runtime configuration semantics; it is compatible with existing deployment configurations, and rollback is achieved by removing the local information access points or deleting local information source configurations/data.

Subsequent PRs can continue to improve the NewsNow HTTP provider, report evidence display, and Web settings/report viewing entries.

## Compatibility and Rollback Instructions (Issue #1707)

- This feature does not modify third-party LLM provider semantics, and does not add provider/model/base URL/default model strategies/runtime routing or configuration migration branches.
- Model/API compatibility risks in structured detection prompts do not apply in this change: the `news_context` injection pipeline only reuses the existing LLM analysis input construction flow (`src/core/pipeline.py`, `src/market_analyzer.py`, `src/analyzer.py`), and does not add `.env` writes, cleanup before saving, or clearing/backfilling logic.
- Rollback method: `revert` this PR; if downgrade configuration is required, you only need to deactivate and remove the local information source configuration (including the `sources` table and existing `intelligence_items`), without affecting the original models, providers, or other historical analysis pipelines.

## PR Description Reusable Content (Issue #1707)

- Refs: `#1707`
- Compatibility Conclusion: This change only adds local information consumption pipeline, without modifying model names/providers/base URL/default model strategies/rollback strategies/cleanup logic before saving/runtime configuration migration. The expansion of `news_context` and `market_review_payload` is appended on a best-effort basis and does not affect existing contracts and compatibility boundaries.
- Rollback Plan: The minimum rollback path is `revert this PR`; if only a downgrade of connection is needed, the local information sources (`sources` and `intelligence_items`) can be deactivated and cleaned up at runtime.
