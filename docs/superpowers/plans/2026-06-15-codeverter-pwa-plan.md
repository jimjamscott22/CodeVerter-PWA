# CodeVerter PWA — Implementation Plan

## Context

Scaffold is at `docs/codeverter-pwa-scaffold.md`. Implement exactly that scaffold **with two modifications**:

1. **Backend uses LM Studio** (OpenAI-compatible API at `http://localhost:1234/v1`) instead of Anthropic
2. **Frontend adds model picker** with a "Refresh Models" button

Stack: React 18 + Vite 5 + TypeScript + Tailwind v4 + FastAPI + httpx. Production: `npm run build` outputs to `backend/static/`, FastAPI serves everything on one port.

---

## Task 1 — Project scaffolding

Create the directory structure and config files (no logic yet).

**Files to create:**

`backend/requirements.txt`
```
fastapi
uvicorn[standard]
httpx
python-dotenv
```

`backend/.env.example`
```
LM_STUDIO_URL=http://localhost:1234/v1
DEFAULT_MODEL=
```

`frontend/package.json` — exact content from scaffold (react 18, lucide-react, vite 5, tailwind v4, vite-plugin-pwa)

`frontend/vite.config.ts` — exact content from scaffold (dev proxy `/api` → `localhost:8000`, build outDir `../backend/static`)

`frontend/tsconfig.json` — exact content from scaffold

`frontend/index.html` — exact content from scaffold

`frontend/src/index.css`
```css
@import "tailwindcss";
```

`frontend/src/main.tsx` — exact content from scaffold

Commit: `chore: scaffold project structure`

**Done when:** all files exist, no logic implemented yet.

---

## Task 2 — FastAPI backend

Implement `backend/main.py` using **httpx + LM Studio**, not Anthropic.

### Endpoints

**`GET /api/models`**
- Call `GET {LM_STUDIO_URL}/models` with httpx
- Return `{"models": [<id strings>]}` — extract `id` from each item in `data[]`
- On connection error return `{"models": [], "error": "LM Studio unreachable"}`

**`POST /api/convert`**
- Body: `{source_lang, target_lang, code, model}` (model is optional, falls back to `DEFAULT_MODEL` env var, then first available model)
- Build prompt: `"Convert the following {source_lang} code to {target_lang}. Return only the converted code with no explanation or markdown fences:\n\n{code}"`
- POST to `{LM_STUDIO_URL}/chat/completions` with `{"model": model, "messages": [{"role": "user", "content": prompt}], "stream": false}`
- Extract `choices[0].message.content` and return `{"text": content}`
- On error: raise HTTP 502 with detail

**Static file serving** — same as scaffold: mount `backend/static/assets`, fallback to `index.html`

**Config:**
```python
LM_STUDIO_URL = os.getenv("LM_STUDIO_URL", "http://localhost:1234/v1").rstrip("/")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "")
```

No startup check — if LM Studio is down, the endpoints return errors gracefully.

Commit: `feat: FastAPI backend with LM Studio proxy`

**Done when:** `uvicorn main:app --reload --port 8000` starts cleanly, `GET /api/models` returns JSON (even `{"models": [], "error": ...}` is fine if LM Studio isn't running).

---

## Task 3 — Frontend App.tsx

Implement `frontend/src/App.tsx`. Base on scaffold's App.tsx and **add model picker**.

### Model picker additions (new vs scaffold)

1. **State:** `models: string[]`, `selectedModel: string`, `modelsError: string`, `isLoadingModels: boolean`

2. **`fetchModels()` function:**
   - Sets `isLoadingModels = true`
   - `GET /api/models`, sets `models` array
   - If `models.length > 0` and `selectedModel` not in list, set `selectedModel = models[0]`
   - Sets `modelsError` if error or empty list

3. **`useEffect`**: call `fetchModels()` on mount

4. **Toolbar row** (insert between the language row and error banner): a second toolbar row styled the same as the language selector row, containing:
   - Label: `MODEL`
   - Model picker: a `<select>` or custom dropdown showing `models` array; selected value = `selectedModel`; if `models` is empty show `-- no models --` disabled placeholder
   - **"⟳ REFRESH"** button: calls `fetchModels()`, shows spinner while loading, same border/hover style as the RUN CONVERT button
   - If `modelsError`: small red text `ERR: {modelsError}` inline

5. **Convert call**: include `model: selectedModel` in the POST body

Everything else (LanguageDropdown component, layout, styling, status bar, loading overlay) matches scaffold exactly.

Commit: `feat: React frontend with model picker`

**Done when:** `npm run dev` starts (no TS errors), UI renders with the model picker row visible.

---

## Task 4 — README update

Rewrite `README.md` for LM Studio instead of Anthropic.

Key points:
- Prerequisites: Python 3.11+, Node 18+, LM Studio running with at least one model loaded
- Dev setup (two terminals): backend with `uvicorn`, frontend with `npm run dev`
- Production build: `npm run build` → `uvicorn main:app --host 0.0.0.0 --port 8000`
- Env vars: `LM_STUDIO_URL` (default `http://localhost:1234/v1`), `DEFAULT_MODEL` (optional)
- Raspberry Pi deployment: copy repo, build frontend on dev machine, run with gunicorn + uvicorn workers
- WireGuard access: visit `http://<pi-wireguard-ip>:8000`, "Add to Home Screen" to install as PWA
- Icons note from scaffold

Commit: `docs: update README for LM Studio`

**Done when:** README accurately describes the LM Studio setup, no Anthropic references remain.
