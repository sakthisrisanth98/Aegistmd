# AegisMTD

Adaptive cloud-based Moving Target Defense (MTD) and cyber deception platform with a SOC-style dashboard and **dual operating modes**:

- **Demo Mode**: simulated traffic for presentations and safe testing
- **Real Defense Mode**: live runtime monitoring (no simulated threat data)

This repository contains the full platform:

- Flask backend API + mode logic + auth
- Static frontend (enterprise dashboard UI)
- Optional honeypots (Docker)
- Incident reporting (download + delete)

## Screenshots

Add your screenshots into `docs/screenshots/` and reference them like this:

```md
![Overview](docs/screenshots/overview.png)
![Global Threat Intelligence](docs/screenshots/globe.png)
![Reports](docs/screenshots/reports.png)
![Settings](docs/screenshots/settings.png)
![Login](docs/screenshots/login.png)
```

Notes:
- Keep file names simple (lowercase, no spaces).
- Recommended size: 1600px wide or more.

## Live Pages

When running locally:

- Main dashboard: `http://127.0.0.1:5000/enterprise.html`
- Login: `http://127.0.0.1:5000/login.html`
- API status: `http://127.0.0.1:5000/api/status`

## Default Accounts

- `admin / admin@123` (full access)
- `viewer / viewer@123` (read-only monitoring)

## Active Runtime Files (Source Of Truth)

These are the primary files that drive the running platform:

- Backend entrypoint: `backend/app.py`
- Main dashboard: `frontend/enterprise.html`
- Dashboard styles: `frontend/enterprise.css`
- Dashboard logic: `frontend/enterprise.js`
- Globe module: `frontend/globe.js`
- Login screen: `frontend/login.html`
- Login styles: `frontend/login.css`
- Login logic: `frontend/login.js`

Non-runtime / testing utilities were moved to `archive/` for safety (not deleted).

## Run Locally (Windows)

From the repo root (`C:\\Users\\Admin\\Documents\\AegisMTD`):

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Then open `http://127.0.0.1:5000/enterprise.html`.

## Run With Docker (Recommended For Deployment)

```bash
docker compose up --build -d
docker compose ps
docker compose logs -f backend
```

Open:
- `http://127.0.0.1/` (frontend container on port 80)
- `http://127.0.0.1/login.html`

Stop:

```bash
docker compose down
```

## Demo Mode vs Real Defense Mode

### Demo Mode
- Generates realistic simulated attacks, markers, and activity.
- Great for presentations and functional UI testing.
- No real network changes are required for the demo visuals.

### Real Defense Mode
- Shows only real runtime events and responses.
- If no real activity exists yet, UI shows premium empty states.
- GeoIP locations are based on public IP geolocation (approximate).

Important:
- Real Mode ignores localhost/loopback traffic for realistic reporting.
- When deployed behind a reverse proxy (Nginx/ALB/Cloudflare), ensure client IP forwarding headers are passed:
  - `X-Forwarded-For`
  - `X-Real-IP`
  - `CF-Connecting-IP`

## Features

- Authentication and role-based UI (Admin, Viewer)
- Strict Demo vs Real mode separation (no cross-contamination of simulated data)
- Threat dashboard: risk score, threat level, activity feed, charts
- Global Threat Intelligence globe visualization with clickable markers
- Network security: blocked IPs and firewall actions (mode-aware)
- Honeypot tracking (web/ssh) and interaction counters (mode-aware)
- Service mutation tracking (MTD) and counters (mode-aware)
- Incident report generation with download + delete workflow
- System/containers monitoring (Docker deployment)

## API (Selected)

The frontend uses these endpoints:

- `GET /api/status`
- `GET /api/auth/me`
- `POST /api/auth/login`
- `POST /api/auth/logout`
- `GET /api/dashboard/summary`
- `GET /api/threat-globe`
- `POST /api/demo/initialize` (Demo Mode only)
- `GET /api/blocked-ips`
- `GET /api/firewall-rules`
- `GET /api/reports`
- `GET /api/reports/<filename>`
- `DELETE /api/reports/<filename>`

## Project Layout

```text
AegisMTD/
  backend/                 Flask app + core defense logic
  frontend/                Static UI (enterprise dashboard)
  data/                    Runtime DB / persistent data (gitignored)
  logs/                    Runtime logs (gitignored)
  reports/                 Generated incident reports (gitignored)
  docs/screenshots/        README screenshots live here
  archive/                 Non-runtime tests/scripts moved here for safety
```

## Troubleshooting

### Globe not showing
The globe requires Three.js + Globe.gl. This repo includes local vendor files to avoid CDN issues:
- `frontend/assets/vendor/three.min.js`
- `frontend/assets/vendor/globe.gl.min.js`

If the globe still doesn’t render:
1. Hard refresh: `Ctrl+F5`
2. Open DevTools console and check for errors
3. Confirm `frontend/assets/images/earth-blue-marble.jpg` exists

### “No live threats detected”
That is normal in Real Mode until real runtime events are recorded.

## Publish To GitHub (From Your Laptop)

From `C:\\Users\\Admin\\Documents\\AegisMTD`:

```powershell
git init
git add .
git commit -m "Initial commit: AegisMTD platform"
```

Create a new empty GitHub repo (no README/license), then:

```powershell
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

After pushing:
1. Add screenshots into `docs/screenshots/`
2. Commit and push again:

```powershell
git add docs/screenshots
git commit -m "Add platform screenshots"
git push
```
