# Cloud Server Web UI Access Guide

If you have deployed the project to a cloud server but don't know what address to enter in your browser to open the Web management interface, this tutorial is for you.

> Actually, it only takes two steps: make the service listen to the public network, and then enter the address in the browser.

---

## Table of Contents

- [Method 1: Direct Deployment (pip + python)](#method-1-direct-deployment-pip--python)
- [Method 2: Docker Compose](#method-2-docker-compose)
- [How to Open the Interface in Your Browser](#how-to-open-the-interface-in-your-browser)
- [How to Confirm That Docker Rebuild Has Taken Effect](#how-to-confirm-that-docker-rebuild-has-taken-effect)
- [Can't Access? Check These First](#cant-access-check-these-first)
- [Optional: Nginx Reverse Proxy (Binding Domain Name / Port 80)](#optional-nginx-reverse-proxy-binding-domain-name--port-80)
- [Security Recommendations](#security-recommendations)

---

## Method 1: Direct Deployment (pip + python)

### Step 1: Modify the listening address in .env

Open `.env` (located in the project root directory, i.e., the directory containing `main.py`) with an editor and find this line:

```env
WEBUI_HOST=127.0.0.1
```

Change `127.0.0.1` to `0.0.0.0`:

```env
WEBUI_HOST=0.0.0.0
```

> `127.0.0.1` means only the local machine can access it, while `0.0.0.0` allows access from any source. You must change it to `0.0.0.0` on a cloud server to open the interface from the public network.

> **Note**: The current `python main.py` startup logic will read `WEBUI_HOST` from `.env` when host defaults to `0.0.0.0`; even if you explicitly pass `--host 0.0.0.0`, if `.env` still has `WEBUI_HOST=127.0.0.1`, it might end up listening only to the local machine. Please make sure to change `.env` to `WEBUI_HOST=0.0.0.0` first on a cloud server.

### Step 2: Start the service

Run the following in the project root directory:

```bash
# Only start the Web UI (do not run analysis automatically)
python main.py --webui-only

# Or: Start the Web UI (run analysis once on startup; if daily scheduled analysis is needed, add --schedule or set SCHEDULE_ENABLED=true)
python main.py --webui
```

After starting successfully, the terminal will output something like:

```
FastAPI service started: http://0.0.0.0:8000
```

If you want the service to continue running after exiting the terminal, you can use `nohup`:

```bash
nohup python main.py --webui-only > /dev/null 2>&1 &
```

> Log files will be automatically written to the `logs/` directory by the program, and you can view them with `tail -f logs/stock_analysis_*.log`.

### Modify the port (optional)

The default port is 8000. If you want to use a different port, set it in `.env`:

```env
WEBUI_PORT=8888
```

Then restart the service.

---

## Method 2: Docker Compose

### Step 1: Confirm the existing .env configuration

The project's `docker/docker-compose.yml` automatically sets `WEBUI_HOST=0.0.0.0` inside the container. You don't need to change the listening address in `.env`; Docker will handle it automatically.

`env_file: ../.env` in Docker Compose only injects `.env` as **startup environment variables** into the container; it does not create `/app/.env` inside the container, nor does it write back to the host `.env` when the WebUI saves configurations. The new version of WebUI will display startup-injected environment variables of the same name as a fallback when the active `.env` file is missing certain keys, so you can see the configuration injected during Docker startup on the page. However, "Export `.env`" still only exports the contents of the current active configuration file.

If you want the configurations saved in the WebUI to persist after container deletion, rebuild, or upgrade, please place the active configuration file in a mounted data volume. For example, add the following to the `environment` section of the Compose file:

```yaml
- ENV_FILE=/app/data/runtime.env
```

Meanwhile, keep the `../data:/app/data` volume mount. Note: If the startup `../.env`, `docker run -e`, or Compose `environment:` still retains the old value of the same name, these startup environment variables may still overwrite the values saved in the runtime file after the container restarts. To let the values saved in the WebUI take over, please update or remove the configuration of the same name in the startup environment in sync.

### Step 2: Start the service

Run the following in the project root directory:

```bash
# Start both scheduled analysis and the Web UI (recommended)
docker-compose -f ./docker/docker-compose.yml up -d

# Or only start the Web UI service
docker-compose -f ./docker/docker-compose.yml up -d server
```

After starting, check the status:

```bash
docker-compose -f ./docker/docker-compose.yml ps
```

If you see the state of the `server` service is `running`, it means the Web UI is already running.

### Modify the port (optional)

The default port is 8000. If you want to use a different port, set it in `.env`:

```env
API_PORT=8888
```

Then restart the container:

```bash
docker-compose -f ./docker/docker-compose.yml down
docker-compose -f ./docker/docker-compose.yml up -d
```

---

## How to Open the Interface in Your Browser

After the service is started, enter the following in your browser's address bar:

```
http://your_server_public_ip:8000
```

For example, if your server's IP is `1.2.3.4`, enter:

```
http://1.2.3.4:8000
```

If your domain name has already been resolved to this server, you can also access it directly using the domain name:

```
http://your-domain.com:8000
```

> **Where to check the public IP?** Log in to your cloud server console (Alibaba Cloud / Tencent Cloud / AWS, etc.), and you can find the "Public IP" or "Elastic IP" in the instance list.

---

## How to Confirm That Docker Rebuild Has Taken Effect

First, distinguish between two things:

1. **Docker image release version**: Look at the image tag you used during deployment, e.g., `ghcr.io/zhulinsen/daily_stock_analysis:v3.12.0`. The repository's Docker release is triggered by `.github/workflows/docker-publish.yml` based on the `v*.*.*` Git tag, so the Docker version should be based on the image tag / GitHub Releases.
2. **The frontend build currently loaded on the page**: Look at the version info card on the "System Settings" page of the WebUI to confirm if the static resources obtained by the browser have been updated.

In other words, **the version info in "System Settings" is more suitable for determining whether the frontend has been successfully rebuilt, and is not equivalent to the Docker image release version.**

The WebUI now displays a read-only "Version Info" card on the "System Settings" page, containing:

- `WebUI Version`
- `Build Identifier`
- `Build Time`

If the version number in `apps/dsa-web/package.json` is still the placeholder value `0.0.0`, the page will automatically fallback to display the `Build Identifier` generated by this frontend build, preventing you from mistaking the placeholder version for a real release version.

When you re-run `docker-compose -f ./docker/docker-compose.yml up -d --build`, or run the frontend `npm run build` separately, you can refresh the browser and go to "System Settings" to check if the "Build Time" has changed first. If it has, it usually means the currently loaded static resources have switched to the latest build.

If you want to confirm "which official version I am deploying right now", prefer using the following ways:

```yaml
# Method 1: Check the image tag in docker-compose / deployment script
image: ghcr.io/zhulinsen/daily_stock_analysis:v3.12.0
```

```bash
# Method 2: Look back at your pull command
docker pull ghcr.io/zhulinsen/daily_stock_analysis:v3.12.0
```

If you have been using `latest`, it is recommended to change it to an explicit version tag; otherwise, it is difficult to determine whether you have repeatedly updated to the same version based solely on the page info inside the container.

When confirming the local frontend packaging workflow, it is recommended to run the following commands as a minimal validation loop:

```bash
cd apps/dsa-web
npm ci
npm run lint
npm run build
```

Once `build` succeeds, the `index.html`/JS/CSS resources generated under `static` will contain the build time and build version info for this build. You should see the changes in the "Version Info" card after refreshing.

---

## Can't Access? Check These First

### 1. Port is not allowed in security groups / firewall

This is the most common reason. Cloud servers block all ports by default except port 22 (SSH), so you need to manually allow port 8000 (or the port you modified).

**How to operate** (taking Alibaba Cloud as an example):
1. Log in to the Alibaba Cloud Console -> Elastic Compute Service (ECS) -> find your instance.
2. Click "Security Groups" -> "Configure Rules" -> "Add Rule".
3. Choose "Inbound" direction, fill in `8000/8000` for the port range, and fill in `0.0.0.0/0` for the authorization object, then click "Save" (or "Determine").

The process is similar for Tencent Cloud, AWS, and other cloud providers. Find the "Security Groups" or "Firewall Rules" and add an inbound rule allowing TCP port 8000.

### 2. Blocked by server system firewall

If your system has `ufw` or `firewalld` enabled, you also need to allow the port:

```bash
# Ubuntu / Debian (ufw)
sudo ufw allow 8000

# CentOS / RHEL (firewalld)
sudo firewall-cmd --permanent --add-port=8000/tcp
sudo firewall-cmd --reload
```

### 3. WEBUI_HOST in .env was not changed for direct deployment

This is the second most common reason. By default, `.env` has `WEBUI_HOST=127.0.0.1`, which makes the service only listen to the local machine, making it inaccessible from the outside.

Fix: Open `.env`, change `WEBUI_HOST=127.0.0.1` to `WEBUI_HOST=0.0.0.0`, and restart the service.

> You can skip this for Docker deployment.

### 4. Port mismatch

Check if the port in the access address is consistent with the port set in `.env` / startup command.

- Direct deployment: Default 8000, can be modified via `WEBUI_PORT=xxxx`
- Docker: Default 8000, can be modified via `API_PORT=xxxx`

### 5. Page opens, but UI elements are abnormally large / layout is messed up

**Symptom**: The browser can access port 8000 and the page has content, but the text, buttons, and card sizes are abnormally large, and there is no normal layout or color scheme.

**Root cause**: `static/index.html` exists but CSS/JS resources are missing (`static/assets/` is empty or does not exist). The browser loads the HTML structure but cannot fetch the styles and scripts, falling back to raw HTML rendering.

You can first check if there are **404** errors for `/assets/index-*.js` or `/assets/index-*.css` using the browser developer tools (F12 -> Network tab). If so, fix it as follows:

**Docker Users**:

```bash
docker-compose -f ./docker/docker-compose.yml down
docker-compose -f ./docker/docker-compose.yml build --no-cache
docker-compose -f ./docker/docker-compose.yml up -d
```

After the rebuild is complete, force refresh the browser cache with `Ctrl+Shift+R`, and then access the page again.

**Direct Deployment Users**: Ensure that Node.js 18+ (20+ recommended) is installed first, and then build the frontend manually:

```bash
cd apps/dsa-web
npm ci
npm run build
cd ../..
python main.py --webui-only
```

---

## Optional: Nginx Reverse Proxy (Binding Domain Name / Port 80)

If you have a domain name, or don't want to include `:8000` in the address, you can use Nginx as a reverse proxy to forward traffic from ports 80/443 to the backend service.

### Install Nginx

```bash
# Ubuntu / Debian
sudo apt update && sudo apt install -y nginx

# CentOS
sudo yum install -y nginx
```

### Configuration File Example

Create a new file `/etc/nginx/conf.d/stock-analyzer.conf` with the following content (change `your-domain.com` to your domain or IP):

```nginx
server {
    listen 80;
    server_name your-domain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;

        # Support WebSocket (required for Agent chat page)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### Enable Configuration and Restart Nginx

```bash
sudo nginx -t            # Check if the configuration has syntax errors
sudo systemctl reload nginx
```

After a successful configuration, you can access the page directly using `http://your-domain.com` without specifying a port number.

> **Notes after using Nginx**:
> - If you enable Web login authentication (`ADMIN_AUTH_ENABLED=true`), it is recommended to also enable `TRUST_X_FORWARDED_FOR=true` in `.env`, otherwise the system might not correctly identify the real IP. This option is suitable for **single-layer trusted reverse proxy** (Nginx -> App) deployment; if using multi-stage proxy or CDN (CDN -> Nginx -> App), the login rate-limiting key might fallback to the edge proxy IP instead of the real client IP, which needs to be evaluated based on the actual topology.
> - For HTTPS, you can use [Certbot](https://certbot.eff.org/) to automatically apply for a free Let's Encrypt certificate.

---

## Security Recommendations

Before exposing the Web interface to the public network, it is highly recommended to enable login password protection:

Set the following in `.env`:

```env
ADMIN_AUTH_ENABLED=true
```

After restarting the service, you will be prompted to set an initial password upon your first visit to the webpage. Once configured, you will need to enter the password every time you open the settings page, which prevents others from seeing sensitive configurations such as API Keys.

> If you forget the password, you can run the following on the server: `python -m src.auth reset_password`

---

Encountered other issues? Feel free to [Submit an Issue](https://github.com/ZhuLinsen/daily_stock_analysis/issues).
