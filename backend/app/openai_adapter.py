"""Simple OpenAI images adapter.

Requirements: set OPENAI_API_KEY in environment (or in .env loaded by python-dotenv).

This adapter uses the OpenAI Images API to generate base64 PNG images and returns raw bytes.
For the `generate_video` prototype it will call the image endpoint multiple times and stitch a GIF.
"""
import os
import base64
from typing import Dict, Any

try:
    import openai
except Exception:
    openai = None  # handled at runtime

try:
    from PIL import Image
except Exception:
    Image = None


class OpenAIAdapter:
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY")
        if openai is not None and self.api_key:
            openai.api_key = self.api_key

    def info(self) -> Dict[str, Any]:
        return {"name": "openai-image", "type": ["image", "video"], "description": "OpenAI Images API adapter (requires OPENAI_API_KEY)"}

    def _require_openai(self):
        if openai is None:
            raise RuntimeError("openai package not installed. Run pip install openai")
        if not self.api_key:
            raise RuntimeError("OPENAI_API_KEY not set in environment")

    def generate_image(self, prompt: str, width: int = 512, height: int = 512, **kwargs) -> bytes:
        """Return PNG bytes from OpenAI Images API."""
        self._require_openai()
        size = f"{width}x{height}"
        # Use the OpenAI images endpoint
        resp = openai.Image.create(prompt=prompt, n=1, size=size)
        # response contains b64_json
        b64 = resp["data"][0].get("b64_json")
        if not b64:
            raise RuntimeError("OpenAI returned no image data")
        raw = base64.b64decode(b64)
        return raw

    def generate_video(self, prompt: str, frames: int = 8, width: int = 512, height: int = 512, **kwargs) -> bytes:
        """Prototype: generate `frames` images and stitch into an animated GIF. Expensive on API side."""
        self._require_openai()
        if Image is None:
            raise RuntimeError("Pillow not installed; required to build GIF frames")
        imgs = []
        for i in range(frames):
            # append a small frame index so frames differ slightly
            frame_prompt = f"{prompt} (frame {i+1}/{frames})"
            raw = self.generate_image(frame_prompt, width=width, height=height)
            # decode into PIL image
            from io import BytesIO

            img = Image.open(BytesIO(raw)).convert("RGB")
            imgs.append(img)

        # build GIF
        from io import BytesIO

        out_buf = BytesIO()
        imgs[0].save(out_buf, format="GIF", save_all=True, append_images=imgs[1:], duration=200, loop=0)
        return out_buf.getvalue()

