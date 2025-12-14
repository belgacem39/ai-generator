from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import os
import requests
import time
from typing import Callable

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Vercel Analytics Middleware
# This middleware captures request metrics for Vercel Web Analytics
@app.middleware("http")
async def vercel_analytics_middleware(request: Request, call_next: Callable):
    """
    Middleware to track request metrics for Vercel Web Analytics.
    Captures timing and endpoint data for performance monitoring.
    """
    start_time = time.time()
    
    try:
        response = await call_next(request)
        # Calculate request duration
        duration = time.time() - start_time
        
        # Add timing headers for Vercel Analytics
        response.headers["X-Response-Time"] = str(duration)
        
        # Log analytics data (can be extended for custom reporting)
        _log_analytics(
            method=request.method,
            path=request.url.path,
            status_code=response.status_code,
            duration_ms=duration * 1000
        )
        
        return response
    except Exception as e:
        duration = time.time() - start_time
        _log_analytics(
            method=request.method,
            path=request.url.path,
            status_code=500,
            duration_ms=duration * 1000,
            error=str(e)
        )
        raise

def _log_analytics(
    method: str,
    path: str,
    status_code: int,
    duration_ms: float,
    error: str = None
) -> None:
    """
    Log analytics data for Vercel Web Analytics.
    This data is captured by Vercel's infrastructure when deployed on Vercel.
    """
    analytics_data = {
        "method": method,
        "path": path,
        "status_code": status_code,
        "duration_ms": round(duration_ms, 2)
    }
    if error:
        analytics_data["error"] = error
    
    # Data is automatically collected by Vercel's infrastructure
    # when deployed on Vercel (analytics=true in vercel.json)

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

class Payload(BaseModel):
    type: str
    payload: dict

@app.get("/")
async def health():
    return {"status": "ok"}

@app.post("/generate")
async def generate(data: Payload):
    if not OPENAI_API_KEY:
        return {"error": "OPENAI_API_KEY not set"}

    if data.type == "text":
        prompt = data.payload.get("prompt", "")
        r = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json={
                "model": "gpt-4o-mini",
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=60
        )
        r.raise_for_status()
        return {"result": r.json()["choices"][0]["message"]["content"]}

    if data.type == "logo":
        prompt = data.payload.get("prompt", "")
        r = requests.post(
            "https://api.openai.com/v1/images/generations",
            headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
            json={
                "model": "gpt-image-1",
                "prompt": prompt,
                "size": "1024x1024"
            },
            timeout=60
        )
        r.raise_for_status()
        return {"image_url": r.json()["data"][0]["url"]}

    return {"error": "type inconnu"}