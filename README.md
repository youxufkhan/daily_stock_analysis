<div align="center">

# 📈 Daily Stock Analysis System

[![GitHub stars](https://img.shields.io/github/stars/ZhuLinsen/daily_stock_analysis?style=social)](https://github.com/ZhuLinsen/daily_stock_analysis/stargazers)
[![CI](https://github.com/ZhuLinsen/daily_stock_analysis/actions/workflows/ci.yml/badge.svg)](https://github.com/ZhuLinsen/daily_stock_analysis/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-Ready-2088FF?logo=github-actions&logoColor=white)](https://github.com/features/actions)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?logo=docker&logoColor=white)](https://hub.docker.com/r/zhulinsen/daily_stock_analysis)

<p align="center">
  <img src="https://trendshift.io/api/badge/trendshift/repositories/18527/daily?language=Python" alt="#1 Python Repository Of The Day | Trendshift" width="250" height="55"/>&nbsp;<a href="https://hellogithub.com/repository/ZhuLinsen/daily_stock_analysis" target="_blank"><img src="https://api.hellogithub.com/v1/widgets/recommend.svg?rid=6daa16e405ce46ed97b4a57706aeb29f&claim_uid=pfiJMqhR9uvDGlT&theme=neutral" alt="Featured｜HelloGitHub" width="230" /></a>
</p>

> 🤖 An intelligent stock analysis system based on AI Large Language Models for A-shares, Hong Kong, US, Japan, and Korea markets. Automatically analyzes and pushes a "Decision Dashboard" daily to WeCom, Feishu, Telegram, Discord, Slack, or Email.

[**Product Preview**](#-product-preview) · [**Features**](#-features) · [**Quick Start**](#-quick-start) · [**Push Notification Examples**](#-push-notification-examples) · [**Documentation**](docs/INDEX.md) · [**Full Guide**](docs/full-guide.md)

[简体中文](README_ZH.md) | English | [繁體中文](docs/README_CHT.md)

</div>

## 💖 Sponsors
<div align="center">
  <p align="center">
    <a href="https://open.anspire.cn/?share_code=QFBC0FYC" target="_blank"><img src="./docs/assets/anspire.png" alt="Anspire Open One-stop Model and Search Service" width="300" height="141" style="width: 300px; height: 141px; object-fit: contain;"></a>
    <a href="https://serpapi.com/baidu-search-api?utm_source=github_daily_stock_analysis" target="_blank"><img src="./docs/assets/serpapi_banner_zh.png" alt="Easily scrape real-time financial news data from search engines - SerpApi" width="300" height="141" style="width: 300px; height: 141px; object-fit: contain;"></a>
  </p>
</div>


## 🖥️ Product Preview

<p align="center">
  <img src="docs/assets/readme_workspace_tour_20260510.gif" alt="DSA Web Workspace Demo" width="720">
</p>

## ✨ Features

| Capability | Coverage |
|------|------|
| AI Decision Report | Core conclusions, scoring, trends, buy/sell points, risk alerts, catalysts, operation checklists |
| Multi-market Data Aggregation | A-shares, HK shares, US shares, ETFs: quotes, K-lines, technical indicators, capital flow, chips, news, announcements, and fundamentals; Japanese/Korean shares (`.T` / `.KS` / `.KQ`): YFinance daily lines and basic quotes, technical indicators available, `capital_flow`, `dragon_tiger`, `boards` and some advanced blocks will fallback to `not_supported` depending on market boundaries (see [Market Support Boundaries](docs/market-support.md)) |
| Web / Desktop Workspace | Manual analysis, task progress, historical reports, full Markdown, backtesting, positions, configuration management, light/dark themes |
| Agent Strategy Stock Q&A | Multi-turn queries, supports 15 built-in strategies including moving averages, Chanlun (Zen), Elliot waves, trends, hot topics, events, growth, expectations, etc., covering Web/Bot/API |
| Smart Import and Completion | Image, CSV/Excel, clipboard import; stock code/name/pinyin/alias auto-completion |
| Automation and Pushing | GitHub Actions, Docker, local cron jobs, FastAPI service, and WeCom/Feishu/Telegram/Discord/Slack/Email pushing |

> For details on features, field contracts, fundamental P0 timeout semantics, trading disciplines, data source priorities, and Web/API behavior, please see the [Full Configuration and Deployment Guide](docs/full-guide.md).

### Tech Stack and Data Sources

| Type | Support |
|------|------|
| AI Models | [Anspire](https://open.anspire.cn/?share_code=QFBC0FYC), [AIHubMix](https://aihubmix.com/?aff=CfMq), Gemini, OpenAI-compatible, DeepSeek, Qwen, Claude, Ollama local models, etc. |
| Market Data | [TickFlow](https://tickflow.org/auth/register?ref=WDSGSPS5XC), AkShare, Tushare, Pytdx, Baostock, YFinance, Longbridge |
| News Search | [Anspire](https://open.anspire.cn/?share_code=QFBC0FYC), [SerpAPI](https://serpapi.com/baidu-search-api?utm_source=github_daily_stock_analysis), [Tavily](https://tavily.com/), [Bocha](https://open.bocha.cn/), [Brave](https://brave.com/search/api/), [MiniMax](https://platform.minimaxi.com/), SearXNG |
| Social Sentiment | [Stock Sentiment API](https://api.adanos.org/docs) (Reddit / X / Polymarket, US stocks only, optional) |

> For complete rules, see [Data Source Configuration](docs/full-guide.md#数据源配置).

## 🚀 Quick Start

### Method 1: [GitHub Actions (Recommended)](https://www.bilibili.com/video/BV11FEb66EXG/)

> Deploy in 5 minutes, zero cost, no server required.


#### 1. Fork this Repository

Click the `Fork` button in the upper right corner (and give us a Star⭐ to support).

#### 2. Configure Secrets

`Settings` → `Secrets and variables` → `Actions` → `New repository secret`

**AI Model Configuration (Configure at least one)**

First, choose a model service provider and fill in the API Key by default; when multiple models, image recognition, local models, or advanced routing are needed, refer to the [LLM Configuration Guide](docs/LLM_CONFIG_GUIDE.md).

| Secret Name | Description | Required |
|------------|------|:----:|
| `ANSPIRE_API_KEYS` | [Anspire](https://open.anspire.cn/?share_code=QFBC0FYC) API Key. One key to enable globally popular large models and web search at the same time, without VPN, includes free quota | **Recommended** |
| `AIHUBMIX_KEY` | [AIHubMix](https://aihubmix.com/?aff=CfMq) API Key. One key to switch among all models, without VPN, 10% discount for this project | **Recommended** |
| `GEMINI_API_KEY` | Google Gemini API Key | Optional |
| `ANTHROPIC_API_KEY` | Anthropic Claude API Key | Optional |
| `OPENAI_API_KEY` | OpenAI compatible API Key (supports DeepSeek, Qwen, etc.) | Optional |
| `OPENAI_BASE_URL` / `OPENAI_MODEL` | Fill in when using OpenAI compatible services | Optional |

> Ollama is more suitable for local / Docker deployment, GitHub Actions recommends using Cloud APIs.

**Notification Channel Configuration (Configure at least one)**

| Secret Name | Description |
|------------|------|
| `WECHAT_WEBHOOK_URL` | WeCom Bot |
| `FEISHU_WEBHOOK_URL` | Feishu Bot |
| `TELEGRAM_BOT_TOKEN` + `TELEGRAM_CHAT_ID` | Telegram |
| `DISCORD_WEBHOOK_URL` | Discord Webhook |
| `SLACK_BOT_TOKEN` + `SLACK_CHANNEL_ID` | Slack Bot |
| `EMAIL_SENDER` + `EMAIL_PASSWORD` | Email Push |

For more channels, signature verification, grouped emails, Markdown to image and other configurations, see [Notification Channel Detailed Configuration](docs/full-guide.md#通知渠道详细配置).

**Watchlist Configuration (Required)**

| Secret Name | Description | Required |
|------------|------|:----:|
| `STOCK_LIST` | Watchlist codes, e.g., `600519,hk00700,AAPL,7203.T,005930.KS` | ✅ |

**News Source Configuration (Recommended)**

News sources will significantly affect the quality of public sentiment, announcements, events, and catalysts. It is recommended to configure at least one search service.

| Secret Name | Description | Required |
|------------|------|:----:|
| `ANSPIRE_API_KEYS` | [Anspire AI Search](https://aisearch.anspire.cn/): Specially optimized for Chinese content, suitable for A-share news and public sentiment search; the same Key can be reused for the Anspire large model | **Recommended** |
| `SERPAPI_API_KEYS` | [SerpAPI](https://serpapi.com/baidu-search-api?utm_source=github_daily_stock_analysis): Reinforcement of search engine results, suitable for real-time financial news | **Recommended** |
| `TAVILY_API_KEYS` | [Tavily](https://tavily.com/): General news search API | Optional |
| `BOCHA_API_KEYS` | [Bocha Search](https://open.bocha.cn/): Chinese search optimization, supports AI summary | Optional |
| `BRAVE_API_KEYS` | [Brave Search](https://brave.com/search/api/): Privacy-first, US stock news reinforcement | Optional |
| `MINIMAX_API_KEYS` | [MiniMax](https://platform.minimaxi.com/): Structured search results | Optional |
| `SEARXNG_BASE_URLS` | SearXNG self-built instance: No quota limit, suitable for private deployment | Optional |

For more search sources, social sentiment and fallback rules, see [Search Service Configuration](docs/full-guide.md#搜索服务配置).

#### 3. Enable Actions

`Actions` tab → `I understand my workflows, go ahead and enable them`

#### 4. Manual Test

`Actions` → `每日股票分析` (Daily Stock Analysis) → `Run workflow` → `Run workflow`

#### Done

It will run automatically every **working day at 18:00 (Beijing Time)** by default, and can also be triggered manually. By default, it will not run on non-trading days (including A/H/US holidays); for forced runs, trading day checks, breakpoint resumes and other rules, see the [Full Guide](docs/full-guide.md#定时任务配置).

### Method 2: [Client Configuration Tutorial](https://www.bilibili.com/video/BV11FEb66Eyr/) / Local Run / Docker Deployment

```bash
# Clone the project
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

> For Docker deployment, cron jobs, and cloud server access, please refer to the [Full Guide](docs/full-guide.md); for desktop client packaging, please refer to the [Desktop Packaging Instructions](docs/desktop-package.md).

## 📱 Push Notification Examples

### Decision Dashboard
```
🎯 2026-02-08 Decision Dashboard
Total 3 stocks analyzed | 🟢Buy:0 🟡Watch:2 🔴Sell:1

📊 Analysis Result Summary
⚪ Zhongwu High-tech (000657): Watch | Score 65 | Bullish
⚪ Yongding Corporation (600105): Watch | Score 48 | Sideways
🟡 Xinlai Applied Materials (300260): Sell | Score 35 | Bearish

⚪ Zhongwu High-tech (000657)
📰 Important Info Quick Glance
💭 Public Sentiment: Market focuses on its AI attributes and high performance growth. Sentiment is relatively positive, but short-term profit-taking and main force outflow pressure need to be digested.
📊 Performance Expectations: Based on public information, the company's performance in the first three quarters of 2025 has increased significantly year-on-year, and strong fundamentals provide support for the stock price.

🚨 Risk Alerts:

Risk Point 1: On Feb 5, the main funds significantly net sold 363 million yuan, warning of short-term selling pressure.
Risk Point 2: The concentration of chips is as high as 35.15%, indicating scattered chips, which may result in strong resistance to upside movement.
Risk Point 3: The sentiment mentioned the company's historical compliance records and restructuring-related risk warnings, requiring continued attention.
✨ Catalysts:

Catalyst 1: The company is positioned by the market as a core HDI supplier for AI servers, benefiting from the development of the AI industry.
Catalyst 2: In the first three quarters of 2025, non-net profit surged by 407.52% year-on-year, with strong performance.
📢 Latest Dynamics: [Latest News] Sentiment shows the company is a leading player in the AI PCB micro-drill sector, deeply tied to global top PCB/substrate factories. On Feb 5, main funds net sold 363 million yuan, need to monitor subsequent fund flows.

---
Generation Time: 18:00
```

### Market Review
```
🎯 2026-01-10 Market Review

📊 Main Indices
- Shanghai Composite: 3250.12 (🟢+0.85%)
- Shenzhen Component: 10521.36 (🟢+1.02%)
- ChiNext Index: 2156.78 (🟢+1.35%)

📈 Market Overview
Up: 3920 | Down: 1349 | Limit Up: 155 | Limit Down: 3

🔥 Sector Performance
Leading: Internet Services, Culture & Media, Minor Metals
Laggards: Insurance, Aviation & Airports, Photovoltaic Equipment
```

## ⚙️ Configuration Instructions

For complete environment variables, model channels, notification channels, data source priorities, trading disciplines, fundamental P0 semantics, and deployment instructions, please refer to the [Full Configuration Guide](docs/full-guide.md).

## 🖥️ Web Interface

The Web workspace provides configuration management, task monitoring, manual analysis, historical reports, full Markdown reports, Agent stock Q&A, backtesting, position management, smart import, and light/dark themes. Startup method:

```bash
python main.py --webui
python main.py --webui-only
```

Visit `http://127.0.0.1:8000` to use it. For details such as authentication, smart import, search completion, historical report copying, and cloud server access, see [Local WebUI Management Interface](docs/full-guide.md#本地-webui-管理界面).

## 🤖 Agent Strategy Stock Q&A

After configuring any available AI API Key, you can use strategy stock Q&A on the Web `/chat` page; to explicitly turn it off, set `AGENT_MODE=false`.

- Supports built-in strategies such as moving average golden cross, Chanlun (Zen), Elliot waves, bullish trends, hot topics, event-driven, growth quality, and expectation revaluation.
- Supports real-time quotes, K-lines, technical indicators, news, and risk information calls.
- Supports multi-turn queries, session export, pushing to notification channels, and background execution.
- Supports custom strategy files and multi-Agent orchestration (experimental).

> For specific Agent parameters, `skill` naming compatibility, multi-Agent mode, and budget guardrails, see the [Full Guide](docs/full-guide.md#本地-webui-管理界面) and the [LLM Configuration Guide](docs/LLM_CONFIG_GUIDE.md).

## 🧩 Related Projects

> DSA focuses on daily analysis reports; the following two projects in the same series cover stock picking, strategy verification, and strategy evolution, suitable for on-demand extended use. They are currently maintained independently, and will explore candidate stock importing, backtest verification, and report linkage with DSA in the future.

| Project | Positioning |
|------|------|
| [AlphaSift](https://github.com/ZhuLinsen/alphasift) | Multi-factor stock picking and full-market scanning, used to extract candidate targets from the stock pool |
| [AlphaEvo](https://github.com/ZhuLinsen/alphaevo) | Strategy backtesting and self-evolution, used to verify strategy rules and iterate to explore strategy parameters and combinations |

## 📬 Contact and Cooperation

<table>
  <tr>
    <td width="92" valign="top"><strong>Cooperation Email</strong></td>
    <td valign="top">
      <a href="mailto:zhuls345@gmail.com">zhuls345@gmail.com</a><br>
      Project consultation, deployment support and functional expansion
    </td>
    <td align="center" rowspan="3" valign="middle" width="148">
      <a href="http://xhslink.com/m/tU520DWCKT" target="_blank"><img src="./docs/assets/xiaohongshu_tick.jpg" width="112" alt="Xiaohongshu QR Code"></a><br>
      <sub>Scan to follow on Xiaohongshu</sub>
    </td>
  </tr>
  <tr>
    <td width="92" valign="top"><strong>Xiaohongshu</strong></td>
    <td valign="top"><a href="http://xhslink.com/m/tU520DWCKT">Welcome to follow on Xiaohongshu</a></td>
  </tr>
  <tr>
    <td width="92" valign="top"><strong>Issue Feedback</strong></td>
    <td valign="top"><a href="https://github.com/ZhuLinsen/daily_stock_analysis/issues">Submit Issue</a></td>
  </tr>
</table>

## 📄 License

[MIT License](LICENSE) © 2026 ZhuLinsen

When performing secondary development or citation, please indicate the source of this repository. Thank you for your support in continuous project maintenance.

## ⚠️ Disclaimer

This project is for learning and research use only and does not constitute any investment advice. The stock market is risky, and investment should be cautious. The author is not responsible for any losses incurred by using this project.

---
