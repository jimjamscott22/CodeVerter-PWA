# CodeVerter PWA — Project Scaffold

Self-contained installable PWA with a FastAPI backend proxying the Anthropic API. Designed to run on your Raspberry Pi and be accessed over WireGuard.

## Directory structure

```
codeverter-pwa/
├── backend/
│   ├── main.py
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── App.tsx
│   │   ├── main.tsx
│   │   └── index.css
│   ├── public/
│   │   ├── icon-192.png      (you provide)
│   │   └── icon-512.png      (you provide)
│   ├── index.html
│   ├── vite.config.ts
│   ├── package.json
│   └── tsconfig.json
└── README.md
```

---

## frontend/package.json

```json
{
  "name": "codeverter-pwa",
  "private": true,
  "version": "1.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build",
    "preview": "vite preview"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1",
    "lucide-react": "^0.383.0"
  },
  "devDependencies": {
    "@types/react": "^18.3.0",
    "@types/react-dom": "^18.3.0",
    "@vitejs/plugin-react": "^4.3.0",
    "@tailwindcss/vite": "^4.0.0",
    "tailwindcss": "^4.0.0",
    "typescript": "^5.5.0",
    "vite": "^5.4.0",
    "vite-plugin-pwa": "^0.20.0"
  }
}
```

---

## frontend/vite.config.ts

```ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import tailwindcss from '@tailwindcss/vite'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
  plugins: [
    react(),
    tailwindcss(),
    VitePWA({
      registerType: 'autoUpdate',
      includeAssets: ['icon-192.png', 'icon-512.png'],
      manifest: {
        name: 'CodeVerter',
        short_name: 'CodeVerter',
        description: 'AI-powered code language converter',
        theme_color: '#000000',
        background_color: '#000000',
        display: 'standalone',
        start_url: '/',
        icons: [
          { src: 'icon-192.png', sizes: '192x192', type: 'image/png' },
          { src: 'icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'any maskable' }
        ]
      }
    })
  ],
  // During dev, proxy API calls to the FastAPI backend
  server: {
    proxy: {
      '/api': 'http://localhost:8000'
    }
  },
  build: {
    outDir: '../backend/static'
  }
})
```

> Note `build.outDir` points into `backend/static` — `npm run build` drops the production bundle right where FastAPI will serve it from.

---

## frontend/index.html

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <link rel="icon" type="image/png" href="/icon-192.png" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="theme-color" content="#000000" />
    <title>CodeVerter</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
```

---

## frontend/src/index.css

```css
@import "tailwindcss";
```

---

## frontend/src/main.tsx

```tsx
import React from 'react'
import ReactDOM from 'react-dom/client'
import App from './App'
import './index.css'

ReactDOM.createRoot(document.getElementById('root')!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
)
```

---

## frontend/src/App.tsx

```tsx
import React, { useState, useRef, useEffect } from 'react';
import { ChevronDown, ArrowRight, Terminal, Loader2 } from 'lucide-react';

const languages = [
  'Python', 'JavaScript', 'TypeScript', 'Java', 'C++', 'C#', 'C', 'Go',
  'Rust', 'Swift', 'Kotlin', 'PHP', 'Ruby', 'Scala', 'R', 'MATLAB',
  'Perl', 'Haskell', 'Lua', 'Dart', 'Elixir', 'F#', 'Clojure',
  'Objective-C', 'Visual Basic'
];

const LanguageDropdown = ({ value, onChange }: { value: string; onChange: (v: string) => void }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [search, setSearch] = useState('');
  const ref = useRef<HTMLDivElement>(null);

  const filtered = languages.filter(l => l.toLowerCase().includes(search.toLowerCase()));

  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) {
        setIsOpen(false);
        setSearch('');
      }
    };
    document.addEventListener('mousedown', handler);
    return () => document.removeEventListener('mousedown', handler);
  }, []);

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center gap-2 px-3 py-1.5 border border-green-500 text-green-400 font-mono text-sm hover:bg-green-500 hover:text-black transition-colors min-w-40"
      >
        <span className="flex-1 text-left">{value}</span>
        <ChevronDown className={`w-3 h-3 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      </button>
      {isOpen && (
        <div className="absolute top-full left-0 mt-0.5 bg-black border border-green-500 z-50 w-48 shadow-lg shadow-green-900/40">
          <input
            autoFocus
            value={search}
            onChange={e => setSearch(e.target.value)}
            placeholder="> search..."
            className="w-full px-3 py-1.5 bg-black text-green-400 font-mono text-xs border-b border-green-800 outline-none placeholder-green-900"
          />
          <div className="max-h-48 overflow-y-auto">
            {filtered.map(l => (
              <button
                key={l}
                onClick={() => { onChange(l); setIsOpen(false); setSearch(''); }}
                className={`w-full text-left px-3 py-1.5 font-mono text-xs hover:bg-green-500 hover:text-black transition-colors ${value === l ? 'text-black bg-green-500' : 'text-green-400'}`}
              >
                {value === l ? '> ' : '  '}{l}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default function App() {
  const [sourceCode, setSourceCode] = useState('# Example Python code\ndef fibonacci(n):\n    if n <= 1:\n        return n\n    return fibonacci(n-1) + fibonacci(n-2)\n\nprint(fibonacci(10))');
  const [targetCode, setTargetCode] = useState('');
  const [sourceLang, setSourceLang] = useState('Python');
  const [targetLang, setTargetLang] = useState('JavaScript');
  const [isConverting, setIsConverting] = useState(false);
  const [error, setError] = useState('');
  const [dots, setDots] = useState('');

  useEffect(() => {
    if (!isConverting) return;
    const id = setInterval(() => setDots(d => d.length >= 3 ? '' : d + '.'), 400);
    return () => clearInterval(id);
  }, [isConverting]);

  const convert = async () => {
    if (!sourceCode.trim()) { setError('ERR: no input detected'); return; }
    setIsConverting(true); setError(''); setTargetCode('');
    try {
      const res = await fetch('/api/convert', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          source_lang: sourceLang,
          target_lang: targetLang,
          code: sourceCode
        })
      });
      if (!res.ok) throw new Error(`status ${res.status}`);
      const data = await res.json();
      setTargetCode(data.text || '');
    } catch (e) {
      setError('ERR: conversion failed — check connection and retry');
    } finally {
      setIsConverting(false);
    }
  };

  return (
    <div className="min-h-screen bg-black text-green-400 font-mono flex flex-col" style={{ fontFamily: "'Courier New', monospace" }}>
      <div className="pointer-events-none fixed inset-0 z-10" style={{
        backgroundImage: 'repeating-linear-gradient(0deg, transparent, transparent 2px, rgba(0,0,0,0.08) 2px, rgba(0,0,0,0.08) 4px)',
      }} />

      <div className="border-b border-green-800 px-6 py-3 flex items-center gap-3">
        <Terminal className="w-5 h-5 text-green-500" />
        <span className="text-green-500 text-lg font-bold tracking-widest">CODEVERTER</span>
        <span className="text-green-800 text-xs ml-2">v1.0.0 // AI-POWERED TRANSPILER</span>
        <div className="ml-auto flex gap-1.5">
          {['#f87171','#fbbf24','#4ade80'].map((c, i) => (
            <div key={i} className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: c, opacity: 0.7 }} />
          ))}
        </div>
      </div>

      <div className="border-b border-green-900 px-6 py-3 flex items-center gap-4 bg-black">
        <span className="text-green-800 text-xs">SOURCE</span>
        <LanguageDropdown value={sourceLang} onChange={setSourceLang} />
        <ArrowRight className="w-4 h-4 text-green-700" />
        <span className="text-green-800 text-xs">TARGET</span>
        <LanguageDropdown value={targetLang} onChange={setTargetLang} />
        <div className="ml-auto">
          <button
            onClick={convert}
            disabled={isConverting}
            className="flex items-center gap-2 px-4 py-1.5 border border-green-500 text-green-400 text-sm hover:bg-green-500 hover:text-black transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isConverting
              ? <><Loader2 className="w-3 h-3 animate-spin" />CONVERTING{dots}</>
              : <>{'>'} RUN CONVERT</>}
          </button>
        </div>
      </div>

      {error && (
        <div className="px-6 py-2 bg-red-950 border-b border-red-800 text-red-400 text-xs">
          {error}
        </div>
      )}

      <div className="flex flex-1 overflow-hidden" style={{ minHeight: '500px' }}>
        <div className="flex flex-col flex-1 border-r border-green-900">
          <div className="px-4 py-1.5 bg-green-950/30 border-b border-green-900 flex items-center gap-2">
            <span className="text-green-700 text-xs">01</span>
            <span className="text-green-600 text-xs">//</span>
            <span className="text-green-500 text-xs">{sourceLang.toUpperCase()} INPUT</span>
            <span className="ml-auto text-green-800 text-xs">{sourceCode.split('\n').length} lines</span>
          </div>
          <textarea
            value={sourceCode}
            onChange={e => setSourceCode(e.target.value)}
            spellCheck={false}
            className="flex-1 p-4 bg-black text-green-300 text-sm resize-none outline-none leading-relaxed"
            style={{ fontFamily: "'Courier New', monospace", caretColor: '#4ade80' }}
            placeholder="> paste source code here..."
          />
        </div>

        <div className="flex flex-col flex-1">
          <div className="px-4 py-1.5 bg-green-950/30 border-b border-green-900 flex items-center gap-2">
            <span className="text-green-700 text-xs">02</span>
            <span className="text-green-600 text-xs">//</span>
            <span className="text-green-500 text-xs">{targetLang.toUpperCase()} OUTPUT</span>
            {targetCode && <span className="ml-auto text-green-800 text-xs">{targetCode.split('\n').length} lines</span>}
          </div>
          <div className="relative flex-1">
            <textarea
              readOnly
              value={targetCode}
              spellCheck={false}
              className="absolute inset-0 w-full h-full p-4 bg-black text-green-300 text-sm resize-none outline-none leading-relaxed"
              style={{ fontFamily: "'Courier New', monospace" }}
              placeholder={isConverting ? `> processing${dots}` : '> awaiting conversion...'}
            />
            {isConverting && (
              <div className="absolute inset-0 bg-black/60 flex flex-col items-center justify-center gap-2">
                <Loader2 className="w-6 h-6 animate-spin text-green-500" />
                <span className="text-green-500 text-xs animate-pulse">TRANSPILING{dots}</span>
              </div>
            )}
          </div>
        </div>
      </div>

      <div className="border-t border-green-900 px-6 py-1.5 flex items-center gap-4 text-green-800 text-xs">
        <span className="text-green-600">●</span>
        <span>READY</span>
        <span className="ml-auto">CODEVERTER // POWERED BY CLAUDE AI</span>
      </div>
    </div>
  );
}
```

---

## frontend/tsconfig.json

```json
{
  "compilerOptions": {
    "target": "ES2020",
    "useDefineForClassFields": true,
    "lib": ["ES2020", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true
  },
  "include": ["src"]
}
```

---

## backend/main.py

```python
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
if not ANTHROPIC_API_KEY:
    raise RuntimeError("ANTHROPIC_API_KEY not set. Copy .env.example to .env and fill it in.")

client = Anthropic(api_key=ANTHROPIC_API_KEY)

app = FastAPI(title="CodeVerter API")

STATIC_DIR = Path(__file__).parent / "static"


class ConvertRequest(BaseModel):
    source_lang: str
    target_lang: str
    code: str


@app.post("/api/convert")
async def convert(req: ConvertRequest):
    if not req.code.strip():
        raise HTTPException(status_code=400, detail="No code provided")

    prompt = (
        f"Convert the following {req.source_lang} code to {req.target_lang}. "
        f"Return only the converted code, no explanation or markdown fences:\n\n{req.code}"
    )

    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1500,
            messages=[{"role": "user", "content": prompt}],
        )
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Anthropic API error: {e}")

    text = "".join(
        block.text for block in response.content if getattr(block, "type", None) == "text"
    )
    return {"text": text}


# --- Serve the built frontend ---
if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        candidate = STATIC_DIR / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(STATIC_DIR / "index.html")
```

---

## backend/requirements.txt

```
fastapi
uvicorn[standard]
anthropic
python-dotenv
```

---

## backend/.env.example

```
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

> Copy this to `.env` (same folder) and fill in your real key. `.env` should be in `.gitignore`.

---

## README.md

```markdown
# CodeVerter PWA

## Local development (two terminals)

Terminal 1 — backend:
    cd backend
    python -m venv venv && source venv/bin/activate
    pip install -r requirements.txt
    cp .env.example .env   # then edit in your API key
    uvicorn main:app --reload --port 8000

Terminal 2 — frontend:
    cd frontend
    npm install
    npm run dev

Visit http://localhost:5173 — Vite proxies /api calls to the FastAPI backend on :8000.

## Production build (single server)

    cd frontend
    npm run build          # outputs into ../backend/static

    cd ../backend
    uvicorn main:app --host 0.0.0.0 --port 8000

Now FastAPI serves both the API and the built frontend on :8000.

## Icons

Generate icon-192.png and icon-512.png (any square PNG works for testing —
real app icons recommended for production) and place them in frontend/public/.

## Raspberry Pi deployment

1. Copy the whole codeverter-pwa/ folder to the Pi
2. Build the frontend on your dev machine (or on the Pi if it has Node) and
   commit/copy backend/static/ over
3. Run with gunicorn + uvicorn workers for production:
       pip install gunicorn
       gunicorn main:app -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
4. Access over WireGuard at http://<pi-wireguard-ip>:8000
5. On your phone, open that URL in the browser and "Add to Home Screen" —
   it installs as a standalone PWA with the green terminal UI
```

---

## Notes

- **Model name**: `claude-sonnet-4-6` is used in `main.py`. Swap to whatever model string you want (Opus for higher quality conversions, Haiku for speed/cost).
- **CORS**: not needed here since the frontend is served by the same FastAPI app in production. If you ever split them onto different hosts, add `CORSMiddleware`.
- **Icons**: any 192x192 and 512x512 PNG will work for testing the install prompt — swap in a proper cyberpunk-styled icon later for the home screen.
- **Tailwind v4**: uses the new `@tailwindcss/vite` plugin + single `@import "tailwindcss"` — no `tailwind.config.js` needed for this setup.
