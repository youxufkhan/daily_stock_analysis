# openclaw Skill Integration Guide

This document describes how to invoke the REST API of daily_stock_analysis through an [openclaw](https://github.com/openclaw/openclaw) Skill to enable stock analysis trigger capability within openclaw conversations.

## Overview

- **Integration Method**: openclaw Skill invokes the daily_stock_analysis (DSA) REST API via HTTP.
- **Applicable Scenario**: The DSA API service is already deployed, and you want to trigger analysis during openclaw conversations (e.g., "Help me analyze Moutai", "analyze AAPL").

## Prerequisites

1. **daily_stock_analysis must be running**: Execute `python main.py --serve-only` or deploy via Docker to keep the API service running continuously.
2. **openclaw must support HTTP calls**: Such as via `system.run` executing curl, or built-in HTTP tools (e.g., api-tester).
3. **Note**: GitHub Actions are only for scheduled tasks and do not expose a persistent API; you must run DSA locally or via Docker.

## Core API Reference

| Endpoint | Method | Purpose |
|------|------|------|
| `/api/v1/analysis/analyze` | POST | Trigger analysis (Main entry point) |
| `/api/v1/analysis/status/{task_id}` | GET | Asynchronous task status |
| `/api/v1/agent/chat` | POST | Agent strategy Q&A (requires `AGENT_MODE=true`) |
| `/api/health` | GET | Health check |

### Trigger Analysis Request Body

```json
{
  "stock_code": "600519",
  "report_type": "detailed",
  "force_refresh": true,
  "async_mode": false
}
```

- `stock_code`: Stock code (required).
- `report_type`: `simple` | `detailed` | `brief`
- `force_refresh`: Boolean, whether to force refresh (ignore cache).
- `async_mode`: Boolean. When `false`, returns synchronously; when `true`, returns 202 + `task_id` for polling.

**Note**: `force_refresh` and `async_mode` are boolean types, not strings.

### Response Example (Synchronous Mode)

```json
{
  "query_id": "abc123def456",
  "stock_code": "600519",
  "stock_name": "Kweichow Moutai",
  "report": {
    "summary": {
      "analysis_summary": "...",
      "operation_advice": "Hold",
      "action": "hold",
      "action_label": "Hold",
      "trend_prediction": "Bullish",
      "sentiment_score": 75
    },
    "strategy": {
      "ideal_buy": "1850",
      "stop_loss": "1780",
      "take_profit": "1950"
    }
  },
  "created_at": "2026-03-13T10:00:00"
}
```

## Important Limitations and Notes

- **Only stock codes are supported**: The API does not accept Chinese names (e.g., "茅台"). You must parse them on the Skill side or prompt the user to provide the code (e.g., 600519, AAPL).
- **Time consumption in synchronous mode**: When `async_mode: false`, a single analysis takes about 2–5 minutes. Ensure openclaw or the HTTP client has a sufficient timeout.
- **Asynchronous mode**: When `async_mode: true`, it returns 202 + `task_id`. You need to poll `GET /api/v1/analysis/status/{task_id}` until `status: completed`.

## Stock Code Formats

| Type | Format | Example |
|------|------|------|
| A-Share | 6 digits | `600519`, `000001`, `300750` |
| BSE (Beijing Stock Exchange) | 6 digits starting with 8/4/92, supports `BJ` prefix or `.BJ` suffix | `920748`, `BJ920493`, `920493.BJ` |
| Hong Kong Stocks | hk + 5 digits | `hk00700`, `hk09988` |
| US Stocks | 1-5 letters (optional .X suffix) | `AAPL`, `TSLA`, `BRK.B` |
| US Indices | SPX/DJI/IXIC, etc. | `SPX`, `DJI`, `NASDAQ`, `VIX` |

## Configuration

Configure in `~/.openclaw/openclaw.json`:

```json
{
  "skills": {
    "entries": {
      "daily-stock-analysis": {
        "enabled": true,
        "env": {
          "DSA_BASE_URL": "http://localhost:8000"
        }
      }
    }
  }
}
```

- Local deployment: `http://localhost:8000` or `http://127.0.0.1:8000`
- Remote deployment: Replace with the actual URL.
- **Recommendation**: Do not end `DSA_BASE_URL` with a `/`.

## Error Response Format

| Status Code | error Field | Description |
|--------|-------------|------|
| 400 | `validation_error` | Parameter error (e.g., missing stock_code) |
| 409 | `duplicate_task` | The stock is currently being analyzed; duplicate submission rejected |
| 500 | `internal_error` / `analysis_failed` | An error occurred during the analysis process |

## Complete SKILL.md Example

Save the following content to `~/.openclaw/skills/daily-stock-analysis/SKILL.md`:

```markdown
---
name: daily-stock-analysis
description: Call the daily_stock_analysis API for smart stock analysis. Use when the user asks "analyze Moutai", "analyze AAPL", "help me check 600519", etc. Only stock codes are supported, Chinese names are not supported.
metadata:
  {"openclaw": {"requires": {"env": ["DSA_BASE_URL"]}, "primaryEnv": "DSA_BASE_URL"}}
---

## Trigger Conditions

Use this Skill when a user requests an analysis of a stock (e.g., "analyze Moutai", "analyze AAPL", "help me check 600519").

## Workflow

1. **Extract Stock Code**: Identify the stock code (e.g., 600519, AAPL, hk00700) from the user's message. If the user only provides a Chinese name (e.g., "茅台"), prompt them to provide the stock code, or use a common mapping (Moutai → 600519).
2. **Call API**: Send a POST request to `{DSA_BASE_URL}/api/v1/analysis/analyze`, with the request body:
   ```json
   {"stock_code": "<extracted code>", "report_type": "detailed", "force_refresh": true, "async_mode": false, "skills": ["bull_trend"]}
   ```
   > `skills` is an optional array of strategy IDs; the historical `strategies` field is still retained for compatibility, but `skills` is preferred.
3. **Wait for Response**: Analysis in synchronous mode takes about 2–5 minutes. Ensure the HTTP client timeout is sufficient (recommended ≥300 seconds).
4. **Parse Results**: Extract `operation_advice`, `trend_prediction`, and `analysis_summary` from `report.summary` in the response, and `ideal_buy`, `stop_loss`, and `take_profit` from `report.strategy`, then present them to the user in a concise format. External integrations can continue to read only the free-text `operation_advice`; if structured presentation is needed, prefer reading the optional `action` / `action_label` (eight states: `buy|add|hold|reduce|sell|watch|avoid|alert`). For old history missing these fields, fall back to displaying the `operation_advice` text, but note that this fallback is not equivalent to a stable API action; old three-state statistics still rely on `decision_type`.
5. **Error Handling**:
   - Connection failure: Prompt the user to check if DSA is running and if DSA_BASE_URL is correct.
   - 400: Check the stock_code format.
   - 409: The stock is currently being analyzed; try again later or check the task status.
   - 500: Prompt the user to check DSA logs to troubleshoot.

## Stock Code Formats

- A-Shares: 6 digits (600519, 000001)
- BSE (Beijing Stock Exchange): 6 digits starting with 8/4/92, supports BJ prefix or .BJ suffix (920748, BJ920493, 920493.BJ)
- Hong Kong Stocks: hk + 5 digits (hk00700)
- US Stocks: 1–5 letters (AAPL, TSLA, BRK.B)
- US Indices: SPX, DJI, IXIC, etc.
```

## Agent Strategy Q&A (Optional)

If daily_stock_analysis has `AGENT_MODE=true` enabled, you can call the Agent strategy Q&A endpoint, which supports multi-turn conversations and various strategies (Chuan Theory, Moving Average Golden Cross, etc.):

```bash
# Replace {DSA_BASE_URL} with the actually configured API address (e.g., http://localhost:8000)
curl -X POST {DSA_BASE_URL}/api/v1/agent/chat \
  -H 'Content-Type: application/json' \
  -d '{"message": "analyze 600519 using Chuan Theory", "session_id": "optional-session-id"}'
```

The response contains `content` (analysis conclusion) and `session_id` (used for multi-turn conversations).

## Troubleshooting

| Phenomenon | Potential Cause | Action Suggestion |
|------|----------|----------|
| Connection failed | DSA not running, incorrect port, firewall | Confirm `python main.py --serve-only` has started, check `DSA_BASE_URL` |
| 400 Error | Incorrect or missing stock_code format | Check the code format (see table above), ensure the request body contains `stock_code` |
| 500 Error | AI configuration, data source, network issues | Check DSA logs, confirm GEMINI_API_KEY etc. are configured |
| Agent 400 | Agent mode not enabled | Set `AGENT_MODE=true` in DSA's `.env` |
| Analysis Timeout | Wait time in synchronous mode is too long | Increase HTTP client timeout, or use `async_mode: true` to poll status |

## Authentication Notes

By default, the DSA API does not require authentication. If `ADMIN_AUTH_ENABLED=true` is enabled in `.env`, the Skill must carry the Cookie obtained after logging in. The specific method depends on openclaw's HTTP tool capabilities (currently the API only supports Cookie authentication, not Bearer Token).
