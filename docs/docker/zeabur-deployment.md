# Zeabur Deployment Guide

This guide details how to deploy the Smart Analysis System for A-Share Selected Stocks on Zeabur, including the WebUI and Discord bot functions.

## Table of Contents

- [1. Pre-deployment Preparation](#1-pre-deployment-preparation)
- [2. Deploying on Zeabur](#2-deploying-on-zeabur)
- [3. Configuring the Startup Command](#3-configuring-the-startup-command)
- [4. Discord Bot Deployment](#4-discord-bot-deployment)
- [5. Environment Variable Configuration](#5-environment-variable-configuration)
- [6. Mount Configuration](#6-mount-configuration)
- [7. Health Check](#7-health-check)
- [8. FAQ](#8-faq)

## 1. Pre-deployment Preparation

### 1.1 Prerequisites

- Zeabur account
- GitHub account (for connecting the repository)
- Discord Developer account (if deploying the bot)
- Relevant API keys (e.g., Gemini API Key, search service API Key, etc.)

### 1.2 Repository Preparation

Make sure your repository contains the following files:

- `.github/workflows/docker-publish.yml` (automatically created)
- `docker/Dockerfile` (already exists)
- Complete project code

## 2. Deploying on Zeabur

### 2.1 Connecting the GitHub Repository

1. Log in to the Zeabur console
2. Click "Create Project" (or "New Project")
3. Select "Import from GitHub"
4. Select your repository and branch (recommending `main`)
5. Click "Import"

### 2.2 Configuring Build Rules

Zeabur will automatically detect the `.github/workflows/docker-publish.yml` file and build the image using GitHub Actions.

If it is not automatically detected, you can configure it manually:

1. On the project page, click "Build Rules"
2. Select "Dockerfile"
3. Fill in the Dockerfile path: `docker/Dockerfile`
4. Click "Save"

### 2.3 Starting the Service

1. Wait for the image build to complete
2. Click "Start Service"
3. After the service starts, you can obtain the access address under the "Domain" (or "Access") tab

### 2.4 Frontend Build and Static Resources

FastAPI will automatically host the frontend resources under the `static/` directory. The frontend build output location is determined by `apps/dsa-web/vite.config.ts`, which defaults to the project root directory `static/`.

The Dockerfile uses multi-stage builds, so the frontend is automatically built during image construction.
If you need to override default static resources, you can manually build them on the host and mount them to `/app/static` inside the container.

### 2.5 Resource Configuration Suggestions

It is recommended to start Zeabur services with at least `1G` of memory; `512M` is only suitable for lightweight Web/API, single-stock, low-concurrency scenarios, and it is recommended to set `MAX_WORKERS=1` in that case.

- Minimum to try: `512M`, avoid running multiple heavy tasks simultaneously.
- Recommended: `1G`, suitable for regular single-service analysis.
- High load: `2G+`, suitable for running Web/API simultaneously with scheduled analysis, multi-stock analysis, market review, news expansion, image reports, or AlphaSift.

If you can only use `512M`, please avoid deploying a multi-service combination equivalent to `server + analyzer` simultaneously, and turn off unnecessary features like market review, news expansion, and image report generation.

## 3. Configuring the Startup Command

### 3.1 Supported Startup Modes

The system supports multiple startup modes. You can configure different startup commands based on your needs:

| Mode | Startup Command | Description |
|------|-----------------|-------------|
| Scheduled Task Mode (Default) | `python main.py --schedule` | Performs stock analysis on schedule |
| FastAPI Mode | `python main.py --serve` | Starts FastAPI and performs analysis |
| FastAPI Only Mode | `python main.py --serve-only` | Starts FastAPI only, does not perform analysis |
| Market Review Only | `python main.py --market-review` | Performs market review analysis only |

### 3.2 Configuring the Startup Command

1. In the Zeabur console, enter the service page
2. Click "Settings"
3. Find the "Startup Command" configuration item
4. Enter the required startup command, for example:
    - Start FastAPI: `python main.py --serve`
    - Start FastAPI only: `python main.py --serve-only --host 0.0.0.0 --port 8000`
    - Start scheduled tasks: `python main.py --schedule`
5. Click "Save"
6. Restart the service

## 4. Discord Bot Deployment

### 4.1 Preparation

1. Create a Discord application and bot
   - Access the [Discord Developer Portal](https://discord.com/developers/applications)
   - Click "New Application" to create a new application
   - Under the "Bot" tab, click "Add Bot" to create the bot
   - Copy the bot token

2. Configure Bot Permissions
   - Under the "Bot" tab, scroll down to "Privileged Gateway Intents"
   - Enable "Server Members Intent" and "Message Content Intent"
   - In "OAuth2" → "URL Generator", select the "bot" scope
   - Select the required permissions (e.g., "Send Messages", "Read Messages/View Channels", etc.)
   - Copy the generated invite link to add the bot to your server

### 4.2 Configuring Environment Variables

In the "Environment Variables" configuration of the Zeabur console, add the following variables:

| Variable Name | Description | Example Value |
|---------------|-------------|---------------|
| `DISCORD_BOT_TOKEN` | Discord Bot Token | `MTAxMjM0NTY3ODkwMTEyMzQ1Ng.GhIjKl.MnOpQrStUvWxYz1234567890` |
| `DISCORD_MAIN_CHANNEL_ID` | Main Channel ID | `123456789012345678` |
| `DISCORD_WEBHOOK_URL` | Discord Webhook URL (Optional) | `https://discord.com/api/webhooks/...` |

### 4.3 Starting the Bot

The bot functionality is enabled via configuration by default, with no special startup command needed. Ensure your configuration file contains bot-related configurations or set them via environment variables.

## 5. Environment Variable Configuration

### 5.1 Basic Environment Variables

| Variable Name | Description | Default Value |
|---------------|-------------|---------------|
| `PYTHONUNBUFFERED` | Enable unbuffered Python output | `1` |
| `LOG_DIR` | Log directory | `/app/logs` |
| `DATABASE_PATH` | Database path | `/app/data/stock_analysis.db` |

### 5.2 API Service Configuration

| Variable Name | Description | Default Value |
|---------------|-------------|---------------|
| `API_HOST` | API service listening address | `0.0.0.0` |
| `API_PORT` | API service port | `8000` |

> The older environment variables `WEBUI_HOST`/`WEBUI_PORT`/`WEBUI_ENABLED` are still compatible and will automatically forward to the API service.

### 5.3 Analysis Configuration

| Variable Name | Description |
|---------------|-------------|
| `ANSPIRE_API_KEYS` | Anspire Open API Key (shared for LLM and search, recommended) |
| `AIHUBMIX_KEY` | AIHubMix API Key (one key for multiple models, recommended) |
| `GEMINI_API_KEY` | Gemini API Key |
| `OPENAI_API_KEY` | OpenAI compatible API Key |
| `SERPAPI_API_KEYS` | SerpAPI Key (recommended) |
| `TAVILY_API_KEYS` | Tavily API Keys (comma-separated) |
| `BOCHA_API_KEYS` | Bocha API Keys (comma-separated) |
| `BRAVE_API_KEYS` | Brave Search API Keys (comma-separated) |
| `MINIMAX_API_KEYS` | MiniMax API Keys (comma-separated) |
| `SEARXNG_BASE_URLS` | SearXNG instance addresses (comma-separated, no quota fallback, requires enabling format: json in settings.yml); leave empty to automatically discover public instances |
| `SEARXNG_PUBLIC_INSTANCES_ENABLED` | Whether to automatically fetch public instances from `searx.space` when `SEARXNG_BASE_URLS` is empty (default `true`) |

### 5.4 Configuration Method

In the Zeabur console:

1. Enter the service page
2. Click "Environment Variables"
3. Click "Add Environment Variable"
4. Enter the variable name and value
5. Click "Save"
6. Restart the service

## 6. Mount Configuration

### 6.1 Supported Mount Directories

| Directory | Description |
|-----------|-------------|
| `/app/data` | Database and data files |
| `/app/logs` | Log files |
| `/app/reports` | Analysis reports |

### 6.2 Configuring Mounts

1. In the Zeabur console, enter the service page
2. Click "Storage"
3. Click "Add Volumes" (or "Add Storage Volume")
4. Select "Persistent Storage"
5. Configure the mount path:
   - Volume Path: `/app/data`
   - Container Path: `/app/data`
6. Click "Save"
7. Repeat the above steps for other directories that need to be mounted

### 6.3 Notes

- After mounting, the data will be persisted and will not be lost when the container restarts
- It is highly recommended to mount at least the `/app/data` directory to preserve the database

## 7. Health Check

The system has a built-in health check mechanism, checking by default:

- WebUI Mode: Checks the `http://localhost:8000/health` endpoint
- FastAPI Mode: Checks the `http://localhost:8000/api/health` endpoint
- Non-service Mode: Always returns a healthy status

The health check configuration is as follows:

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=10s --retries=3 \
    CMD curl -f http://localhost:8000/api/health || curl -f http://localhost:8000/health \
    || python -c "import sys; sys.exit(0)"
```

## 8. FAQ

### 8.1 API Service Inaccessible

- Check if the startup command contains the `--serve` or `--serve-only` parameter
- Check if a domain has been configured under the "Access" tab
- Check firewall settings

### 8.2 Bot Does Not Respond

- Check if the Discord Bot Token is correct
- Check if the bot has been added to the server
- Check if the bot has sufficient permissions
- Check the log files for error messages

### 8.3 Analysis Task Does Not Run

- Check if the scheduled task configuration is correct
- Check if the API keys are valid
- Check the log files for error messages

### 8.4 Data Loss

- Ensure that the `/app/data` directory is mounted
- Check if the volume configuration is correct

## 9. Advanced Configuration

### 9.1 Multi-instance Deployment

You can deploy multiple instances on Zeabur for different features:

1. One instance for the API service (`python main.py --serve-only`)
2. One instance for scheduled tasks (`python main.py --schedule`)
3. One instance for the bot (`python main.py --discord-bot`)

Ensure they share the same `/app/data` volume to share the database.

### 9.2 Custom Domains

In the "Access" tab of the Zeabur console, you can:

1. Use the automatically generated domain name
2. Bind a custom domain
3. Configure HTTPS

## 10. Update and Deployment

### 10.1 Automatic Updates

When you push new code to the repository:

1. GitHub Actions automatically builds the new image
2. Zeabur detects the new image
3. You can choose "Automatic Deployment" or trigger deployment manually

### 10.2 Manual Updates

1. In the Zeabur console, enter the service page
2. Click "Deployment History"
3. Select "Redeploy"
4. Or click "Update Image"

## 11. Monitoring and Logs

### 11.1 Viewing Logs

In the Zeabur console, enter the service page, click the "Logs" tab to view real-time and historical logs.

### 11.2 Monitoring Metrics

Zeabur provides basic monitoring metrics:

- CPU usage
- Memory usage
- Network traffic
- Disk usage

View detailed metrics in the "Monitoring" tab.

## 12. Troubleshooting

### 12.1 Viewing Detailed Logs

```bash
# Enter container
zeabur exec <service_name> bash

# View log file
cat /app/logs/stock_analysis_20260125.log
```

### 12.2 Checking Configuration

```bash
# Enter container
zeabur exec <service_name> bash

# Check environment variables
printenv | grep -i discord
printenv | grep -i webui
```

### 12.3 Testing Connection

```bash
# Test network connection
zeabur exec <service_name> curl -I https://api.discord.com

# Test API connection
zeabur exec <service_name> python -c "import requests; print(requests.get('https://api.discord.com').status_code)"
```

## 13. Best Practices

1. **Use Persistent Storage**: Always mount the `/app/data` directory to save the database.
2. **Configure Reasonable Health Checks**: Adjust health check parameters according to actual conditions.
3. **Use Environment Variables for Sensitive Information**: Do not hardcode API keys into the code.
4. **Back Up Data Regularly**: Regularly download the contents of the `/app/data` directory for backup.
5. **Use the Correct Startup Mode**: Select the appropriate startup command based on your needs.
6. **Monitor Service Status**: Check the service status and logs regularly.
7. **Configure Memory Based on Load**: A memory starting point of `1G` is recommended for full analysis; set `MAX_WORKERS=1` in `512M` low-end environments, and use `2G+` for high-load scenarios.

## 14. Contact Information

If you have any questions, feel free to contact the project maintainers or ask questions in GitHub Issues.
