from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import base64

from . import generator

try:
    # helpful: if Pillow not installed yet, endpoints return clear error when used
    pass
except Exception:
    pass

app = FastAPI(title="AI Social - Backend Prototype")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ImageRequest(BaseModel):
    prompt: str
    model: Optional[str] = "mock-image-video"
    width: Optional[int] = 512
    height: Optional[int] = 512


class VideoRequest(BaseModel):
    prompt: str
    model: Optional[str] = "mock-image-video"
    frames: Optional[int] = 8
    width: Optional[int] = 512
    height: Optional[int] = 512


@app.get("/api/health")
async def health():
    return {"status": "ok"}


@app.get("/api/models")
async def models():
    return generator.list_adapters()


@app.post("/api/generate/image")
async def generate_image(req: ImageRequest):
    try:
        adapter = generator.get_adapter(req.model)
    except KeyError:
        raise HTTPException(status_code=404, detail="Model adapter not found")
    raw = adapter.generate_image(req.prompt, width=req.width, height=req.height)
    b64 = base64.b64encode(raw).decode("utf-8")
    return {"mime": "image/png", "data": b64}


@app.post("/api/generate/video")
async def generate_video(req: VideoRequest):
    try:
        adapter = generator.get_adapter(req.model)
    except KeyError:
        raise HTTPException(status_code=404, detail="Model adapter not found")
    raw = adapter.generate_video(req.prompt, frames=req.frames, width=req.width, height=req.height)
    b64 = base64.b64encode(raw).decode("utf-8")
    # prototype returns GIF bytes
    return {"mime": "image/gif", "data": b64}
