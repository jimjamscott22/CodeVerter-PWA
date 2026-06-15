import os
from pathlib import Path

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from dotenv import load_dotenv

load_dotenv()

LM_STUDIO_URL = os.getenv("LM_STUDIO_URL", "http://localhost:1234/v1").rstrip("/")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "")

app = FastAPI(title="CodeVerter API")

STATIC_DIR = Path(__file__).parent / "static"


class ConvertRequest(BaseModel):
    source_lang: str
    target_lang: str
    code: str
    model: str = ""


@app.get("/api/models")
async def get_models():
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            resp = await client.get(f"{LM_STUDIO_URL}/models")
            resp.raise_for_status()
            data = resp.json()
            models = [item["id"] for item in data.get("data", [])]
            return {"models": models}
    except Exception:
        return {"models": [], "error": "LM Studio unreachable"}


@app.post("/api/convert")
async def convert(req: ConvertRequest):
    if not req.code.strip():
        raise HTTPException(status_code=400, detail="No code provided")

    model = req.model or DEFAULT_MODEL
    if not model:
        # Try to pick the first available model
        models_resp = await get_models()
        models = models_resp.get("models", [])
        if not models:
            raise HTTPException(status_code=503, detail="No model available — load a model in LM Studio")
        model = models[0]

    prompt = (
        f"Convert the following {req.source_lang} code to {req.target_lang}. "
        f"Return only the converted code with no explanation or markdown fences:\n\n{req.code}"
    )

    try:
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f"{LM_STUDIO_URL}/chat/completions",
                json={
                    "model": model,
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": False,
                },
            )
            resp.raise_for_status()
            data = resp.json()
            text = data["choices"][0]["message"]["content"]
            return {"text": text}
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"LM Studio error: {e.response.status_code}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LM Studio unreachable: {e}")


# Serve the built frontend
if STATIC_DIR.exists():
    app.mount("/assets", StaticFiles(directory=STATIC_DIR / "assets"), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        candidate = STATIC_DIR / full_path
        if candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(STATIC_DIR / "index.html")
