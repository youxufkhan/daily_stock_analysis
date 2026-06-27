<div align="center">

# Intelligent Stock Analysis System

[![GitHub stars](https://img.shields.io/github/stars/ZhuLinsen/daily_stock_analysis?style=social)](https://github.com/ZhuLinsen/daily_stock_analysis/stargazers)
[![CI](https://github.com/ZhuLinsen/daily_stock_analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/ZhuLinsen/daily_stock_analysis/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-Ready-2088FF?logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://hub.docker.com/r/zhulinsen/daily_stock_analysis)

<p align="center">
  <img src="https://trendshift.io/api/badge/trendshift/repositories/18527/daily?language=Python" alt="#1 Python Repository Of The Day | Trendshift" width="250" height="55"/>&nbsp;<a href="https://hellogithub.com/repository/ZhuLinsen/daily_stock_analysis" target="_blank"><img src="https://api.hellogithub.com/v1/widgets/recommend.svg?rid=6daa16e405ce46ed97b4a57706aeb29f&claim_uid=pfiJMqhR9uvDGlT&theme=neutral" alt="Featured｜HelloGitHub" width="230" /></a>
</p>

**An AI-LLM-based intelligent stock analysis system for A-shares, Hong Kong stocks, US stocks, Japanese stocks, and Korean stocks**

Automatically analyze watchlists daily -> Generate decision dashboards -> Push notifications to Telegram / Discord / Slack / Email / WeChat Work / Feishu.

[**Product Preview**](#-product-preview) · [**Features**](#-features) · [**Quick Start**](#-quick-start) · [**Push Notification Preview**](#-push-notification-preview) · [**Document Center**](./INDEX.md) · [**Full Guide**](./full-guide.md)

[繁體中文](README_CHT.md) | English | [简体中文](../README.md)

</div>

## 💖 Sponsors

<div align="center">
  <p align="center">
    <a href="https://open.anspire.cn/?share_code=QFBC0FYC" target="_blank"><img src="assets/anspire.png" alt="Anspire Open - One-stop model and search services" width="300" height="141" style="width: 300px; height: 141px; object-fit: contain;"></a>
    <a href="https://serpapi.com/baidu-search-api?utm_source=github_daily_stock_analysis" target="_blank"><img src="assets/serpapi_banner_zh.png" alt="Easily scrape real-time financial news data on search engines - SerpApi" width="300" height="141" style="width: 300px; height: 141px; object-fit: contain;"></a>
  </p>
</div>

## 🖥️ Product Preview

<p align="center">
  <img src="assets/readme_workspace_tour_20260510.gif" alt="DSA Web Workspace Tour" width="720">
</p>

## ✨ Features

| Capability | Coverage |
|------|------|
| AI Decision Report | Core conclusions, ratings, trends, buy/sell points, risk alerts, catalyst factors, operation checklist |
| Multi-market Data Aggregation | A-shares, Hong Kong stocks, US stocks, ETFs: market quotes, K-lines, technical indicators, capital flow, chip distribution, news, announcements, and fundamentals; Japanese/Korean stocks (`.T` / `.KS` / `.KQ`): currently only supports YFinance daily lines, basic market quotes, and technical indicators. Advanced blocks such as `capital_flow`, `dragon_tiger`, `boards` will be degraded to `not_supported` depending on market boundaries (see [Market Support Boundaries](market-support.md)) |
| Web / Desktop Workspace | Manual analysis, task progress, historical reports, full Markdown, backtesting, holdings, configuration management, light/dark themes |
| Agent Strategy Q&A | Multi-round Q&A supporting 15 built-in strategies including moving averages, Chan theory, Elliott wave, trend, hot spots, events, growth, expectation, etc., covering Web/Bot/API |
| Smart Import & Auto-completion | Import from images, CSV/Excel, and clipboard; auto-completion of stock codes/names/pinyin/aliases |
| Automation & Push | GitHub Actions, Docker, local scheduled tasks, FastAPI service, and pushes to WeChat Work, Feishu, Telegram, Discord, Slack, and Email |

> For details on features, field contracts, fundamental P0 timeout semantics, trading disciplines, data source priorities, and Web/API behaviors, please refer to the [Full Configuration and Deployment Guide](./full-guide.md).

### Tech Stack & Data Sources

| Type | Support |
|------|------|
| AI Models | [Anspire](https://open.anspire.cn/?share_code=QFBC0FYC), [AIHubMix](https://aihubmix.com/?aff=CfMq), Gemini, OpenAI compatibles, DeepSeek, Tongyi Qianwen, Claude, Ollama local models, etc. |
| Market Data | [TickFlow](https://tickflow.org/auth/register?ref=WDSGSPS5XC), AkShare, Tushare, Pytdx, Baostock, YFinance, Longbridge |
| News Search | [Anspire](https://open.anspire.cn/?share_code=QFBC0FYC), [SerpAPI](https://serpapi.com/baidu-search-api?utm_source=github_daily_stock_analysis), [Tavily](https://tavily.com/), [Bocha](https://open.bocha.cn/), [Brave](https://brave.com/search/api/), [MiniMax](https://platform.minimaxi.com/), SearXNG |
| Social Sentiment | [Stock Sentiment API](https://api.adanos.org/docs) (Reddit / X / Polymarket, US stocks only, optional) |

> See the full rules in [Data Source Configuration](./full-guide.md#数据源配置).

## 🚀 Quick Start

### Method 1: [GitHub Actions (Recommended)](https://www.bilibili.com/video/BV11FEb66EXG/)

> Complete deployment in 5 minutes, zero cost, no server required.

#### 1. Fork this Repository

Click the `Fork` button in the upper right corner (and give us a Star to support the project).

#### 2. Configure Secrets

`Settings` -> `Secrets and variables` -> `Actions` -> `New repository secret`

**AI Model Configuration (Configure at least one)**

Select an AI model provider first and fill in the API Key. For multi-model setups, image recognition, local models, or advanced routing, refer to the [LLM Configuration Guide](./LLM_CONFIG_GUIDE.md).

| Secret Name | Description | Required |
|-------------|------|:----:|
| `ANSPIRE_API_KEYS` | [Anspire](https://open.anspire.cn/?share_code=QFBC0FYC) API Key, enabling global popular LLMs and web search with a single Key, including free credits for this project | **Recommended** |
| `AIHUBMIX_KEY` | [AIHubMix](https://aihubmix.com/?aff=CfMq) API Key, enabling switching among all model series with a 10% discount for this project | **Recommended** |
| `GEMINI_API_KEY` | Google Gemini API Key | Optional |
| `ANTHROPIC_API_KEY` | Anthropic Claude API Key | Optional |
| `OPENAI_API_KEY` | OpenAI compatible API Key (supports DeepSeek, Tongyi Qianwen, etc.) | Optional |
| `OPENAI_BASE_URL` / `OPENAI_MODEL` | Fill in when using OpenAI compatible services | Optional |

> Ollama is more suitable for local/Docker deployments; cloud APIs are recommended for GitHub Actions.

**Notification Channels Configuration (Configure at least one)**

| Secret Name | Description |
|-------------|------|
| `WECHAT_WEBHOOK_URL` | WeChat Work Bot |
| `FEISHU_WEBHOOK_URL` | Feishu Bot |
| `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | Telegram |
| `DISCORD_WEBHOOK_URL` | Discord Webhook |
| `SLACK_BOT_TOKEN` + `SLACK_CHANNEL_ID` | Slack Bot |
| `EMAIL_SENDER` + `EMAIL_PASSWORD` | Email push |

For more channels, signature validation, group emails, and Markdown-to-image configurations, see [Detailed Notification Channel Configuration](./full-guide.md#通知渠道详细配置).

**Watchlist Configuration (Required)**

| Secret Name | Description | Required |
|-------------|------|:----:|
| `STOCK_LIST` | Watchlist stock codes, e.g., `600519,hk00700,AAPL,7203.T,005930.KS` | ✅ |

**News Source Configuration (Recommended)**

News sources significantly impact the quality of sentiment, announcements, events, and catalyst factors. It is recommended to configure at least one search service.

| Secret Name | Description | Required |
|-------------|------|:----:|
| `ANSPIRE_API_KEYS` | [Anspire AI Search](https://aisearch.anspire.cn/): Specially optimized for Chinese content, enhancing A-share analysis. The same Key can also serve as the fallback example for Anspire LLM gateway | **Recommended** |
| `SERPAPI_API_KEYS` | [SerpAPI](https://serpapi.com/baidu-search-api?utm_source=github_daily_stock_analysis): Supplements search engine results, suitable for real-time financial news | **Recommended** |
| `TAVILY_API_KEYS` | [Tavily](https://tavily.com/): General news search API | Optional |
| `BOCHA_API_KEYS` | [Bocha Search](https://open.bocha.cn/): Chinese search optimization, supports AI summaries | Optional |
| `BRAVE_API_KEYS` | [Brave Search](https://brave.com/search/api/): Privacy-first, supplements US stock information | Optional |
| `MINIMAX_API_KEYS` | [MiniMax](https://platform.minimaxi.com/): Structured search results | Optional |
| `SEARXNG_BASE_URLS` | Self-hosted SearXNG instance: No quota limit, suitable for private deployment | Optional |

For more search sources, social sentiment, and fallback rules, see [Search Service Configuration](./full-guide.md#搜索服务配置).

#### 3. Enable Actions

`Actions` tab -> `I understand my workflows, go ahead and enable them`

#### 4. Manual Test

`Actions` -> `Daily Stock Analysis` -> `Run workflow` -> `Run workflow`

#### Finished

By default, the workflow runs automatically at 18:00 (Beijing Time) every trading day, and can also be triggered manually. It does not run on non-trading days (including A/H/US holidays). For forced runs, trading day checks, breakpoint resumption rules, etc., see the [Full Guide](./full-guide.md#定时任务配置).

### Method 2: [Client Configuration Tutorial](https://www.bilibili.com/video/BV11FEb66Eyr/) / Local Run / Docker Deployment

```bash
# Clone the repository
git clone https://github.com/ZhuLinsen/daily_stock_analysis.git && cd daily_stock_analysis

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
cp .env.example .env && vim .env

# Run analysis
python main.py
```

Common commands:

```bash
python main.py --debug
python main.py --dry-run
python main.py --stocks 600519,hk00700,AAPL
python main.py --market-review
python main.py --schedule
python main.py --serve-only
```

> For Docker deployment, scheduled tasks, and cloud server access, please refer to the [Full Guide](./full-guide.md); for desktop client packaging, please refer to the [Desktop Packaging Instructions](./desktop-package.md).

## 📱 Push Notification Preview

### Decision Dashboard

```markdown
🎯 2026-02-08 Decision Dashboard
Analyzed 3 stocks | 🟢 Buy: 0 🟡 Wait-and-see: 2 🔴 Sell: 1

📊 Analysis Summary
🟡 China Tungsten (000657): Wait-and-see | Score 65 | Bullish
🟡 Everbright (600105): Wait-and-see | Score 48 | Volatile
🔴 Shinva (300260): Sell | Score 35 | Bearish

🚨 Risk Alerts:
Risk 1: Main funds showed significant outflow, watch out for short-term selling pressure.
Risk 2: High chip concentration, upward resistance might be high.

✨ Catalysts:
Catalyst 1: The company is positioned by the market as a core target of the AI supply chain.
Catalyst 2: Recent earnings growth provides fundamental support for the stock price.
```

### Market Review

```markdown
🎯 2026-01-10 Market Review

📊 Major Indices
- Shanghai Composite Index: 3250.12 (+0.85%)
- Shenzhen Component Index: 10521.36 (+1.02%)
- ChiNext Index: 2156.78 (+1.35%)

📈 Market Overview
Up: 3920 | Down: 1349 | Limit Up: 155 | Limit Down: 3
```

## ⚙️ Configuration Description

For full environment variables, model channels, notification channels, data source priorities, trading disciplines, fundamental P0 semantics, and deployment descriptions, please refer to the [Full Configuration Guide](./full-guide.md).

## 🖥️ Web UI

The Web Workspace provides configuration management, task monitoring, manual analysis, historical reports, full Markdown reports, Agent Q&A, backtesting, holdings management, smart import, and light/dark themes. How to start:

```bash
python main.py --webui
python main.py --webui-only
```

Visit `http://127.0.0.1:8000` to use. Details on authentication, smart import, search completion, historical report copying, cloud server access, etc., are in [Local WebUI Management Interface](./full-guide.md#本地-webui-管理界面).

## 🤖 Agent Strategy Q&A

After configuring any available AI API Key, you can access Strategy Q&A on the Web `/chat` page; to explicitly disable it, set `AGENT_MODE=false`.

- Supports built-in strategies such as moving average golden cross, Chan theory, Elliott wave theory, long trend, hot topic, event-driven, growth quality, expectation valuation, etc.
- Supports real-time quotes, K-lines, technical indicators, news, and risk information queries.
- Supports multi-round Q&A, exporting conversations, sending to notification channels, and background execution.
- Supports custom strategy files and multi-Agent orchestration (experimental).

> For details on Agent parameters, `skill` naming compatibility, multi-Agent mode, and budget guards, see the [Full Guide](./full-guide.md#本地-webui-管理界面) and [LLM Configuration Guide](./LLM_CONFIG_GUIDE.md).

## 🧩 Related Projects

> DSA focuses on daily analysis reports. The following two sister projects cover stock picking, strategy validation, and strategy evolution, respectively, which are suitable for extended usage as needed. They are currently maintained independently, and we will prioritize exploring watchlist imports, backtesting verification, and report linkages with DSA in the future.

| Project | Positioning |
|------|------|
| [AlphaSift](https://github.com/ZhuLinsen/alphasift) | Multi-factor stock picking and market-wide scanning, used to filter candidates from the stock pool |
| [AlphaEvo](https://github.com/ZhuLinsen/alphaevo) | Strategy backtesting and self-evolution, used to validate strategy rules and explore strategy parameters and combinations iteratively |

## 📬 Contact and Cooperation

<table>
  <tr>
    <td width="92" valign="top"><strong>Cooperation Email</strong></td>
    <td valign="top">
      <a href="mailto:zhuls345@gmail.com">zhuls345@gmail.com</a><br>
      Project consultation, deployment support, and feature extension
    </td>
    <td align="center" rowspan="3" valign="middle" width="148">
      <a href="http://xhslink.com/m/tU520DWCKT" target="_blank"><img src="assets/xiaohongshu_tick.jpg" width="112" alt="Xiaohongshu QR Code"></a><br>
      <sub>Scan to follow Xiaohongshu</sub>
    </td>
  </tr>
  <tr>
    <td width="92" valign="top"><strong>Xiaohongshu</strong></td>
    <td valign="top"><a href="http://xhslink.com/m/tU520DWCKT">Welcome to follow our Xiaohongshu</a></td>
  </tr>
  <tr>
    <td width="92" valign="top"><strong>Feedback</strong></td>
    <td valign="top"><a href="https://github.com/ZhuLinsen/daily_stock_analysis/issues">Submit an Issue</a></td>
  </tr>
</table>

## 📄 License

[MIT License](../LICENSE) © 2026 ZhuLinsen

If you use or develop secondary features based on this project in your own work, you are highly welcome to credit the source and include a link to this repository in your README or documentation.

## ⚠️ Disclaimer

This project is for learning and research purposes only and does not constitute any investment advice. The stock market is risky, and investment requires caution. The author is not responsible for any losses incurred from using this project.
