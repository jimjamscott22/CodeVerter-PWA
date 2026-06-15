# CodeVerter PWA

Self-contained installable PWA that converts code between programming languages using a local LLM. FastAPI backend proxies requests to LM Studio. Designed to run on your Raspberry Pi and be accessed over WireGuard.

## Prerequisites

- Python 3.11+
- Node.js 18+
- [LM Studio](https://lmstudio.ai/) running locally with at least one model loaded and the local server enabled

## Local development (two terminals)

**Terminal 1 — backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env            # optionally edit LM_STUDIO_URL or DEFAULT_MODEL
uvicorn main:app --reload --port 8000
```

**Terminal 2 — frontend:**
```bash
cd frontend
npm install
npm run dev
```

Visit http://localhost:5173 — Vite proxies `/api` calls to the FastAPI backend on `:8000`.

## Environment variables

| Variable | Default | Description |
|---|---|---|
| `LM_STUDIO_URL` | `http://localhost:1234/v1` | Base URL of the LM Studio local server |
| `DEFAULT_MODEL` | _(empty)_ | Model ID to use if none selected in the UI; falls back to first available |

Copy `backend/.env.example` to `backend/.env` and edit as needed.

## Production build (single server)

```bash
cd frontend
npm run build          # outputs into ../backend/static

cd ../backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

FastAPI serves both the API and the built frontend on `:8000`.

## Raspberry Pi deployment

1. Copy the repo to the Pi
2. Build the frontend on your dev machine (`npm run build`) — the output lands in `backend/static/`
3. Copy the whole repo (or just `backend/`) to the Pi
4. Install Python deps and run:
   ```bash
   pip install gunicorn
   gunicorn main:app -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
   ```
5. Make sure LM Studio (or another OpenAI-compatible server) is reachable at the URL in `LM_STUDIO_URL`

## WireGuard access & PWA install

1. Connect to your WireGuard network
2. Open `http://<pi-wireguard-ip>:8000` in your mobile browser
3. Tap "Add to Home Screen" — CodeVerter installs as a standalone PWA

## Icons

Placeholder green square icons are included in `frontend/public/`. Replace `icon-192.png` and `icon-512.png` with your own artwork before deploying.
