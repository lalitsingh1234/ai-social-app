"""Generator adapters and registry.

This file defines a ModelAdapter interface and includes a simple mock image/video adapter
implemented with Pillow. Replace or extend adapters to connect to OpenAI, Hugging Face,
Stable Diffusion, or local model servers.
"""
from abc import ABC, abstractmethod
from io import BytesIO
from typing import Dict, Any
try:
    from PIL import Image, ImageDraw, ImageFont
except Exception:
    # Pillow may not be installed in the dev env until user runs setup script.
    Image = ImageDraw = ImageFont = None
import base64


class ModelAdapter(ABC):
    """Abstract model adapter. Real adapters should implement these methods."""

    @abstractmethod
    def info(self) -> Dict[str, Any]:
        """Return info dict like {"name":..., "type":"image"|"video"|"text", ...}"""
        pass

    @abstractmethod
    def generate_image(self, prompt: str, width: int = 512, height: int = 512, **kwargs) -> bytes:
        """Return raw PNG bytes for an image generated from prompt."""
        pass

    @abstractmethod
    def generate_video(self, prompt: str, frames: int = 8, width: int = 512, height: int = 512, **kwargs) -> bytes:
        """Return raw bytes for a short video representation (GIF in prototype)."""
        pass


class MockAdapter(ModelAdapter):
    """Simple mock adapter that paints the prompt text onto an image and builds a GIF for video."""

    def info(self):
        return {"name": "mock-image-video", "type": ["image", "video"], "description": "Mock adapter using Pillow"}

    def _make_image(self, prompt: str, width: int, height: int, frame_idx: int = None):
        if Image is None:
            raise RuntimeError("Pillow is not installed. Run ./scripts/setup_backend.sh to install backend dependencies.")
        img = Image.new("RGB", (width, height), (30, 30, 30))
        draw = ImageDraw.Draw(img)
        # try to use a default font; PIL picks a default if not found
        try:
            font = ImageFont.truetype("DejaVuSans.ttf", 18)
        except Exception:
            font = ImageFont.load_default()
        text = f"{prompt}"
        if frame_idx is not None:
            text = f"[{frame_idx}] {text}"
        # wrap text roughly
        margin = 8
        maxw = width - margin * 2
        lines = []
        words = text.split()
        line = ""
        for w in words:
            test = (line + " " + w).strip()
            tw, th = draw.textsize(test, font=font)
            if tw <= maxw:
                line = test
            else:
                lines.append(line)
                line = w
        if line:
            lines.append(line)
        y = margin
        for l in lines:
            draw.text((margin, y), l, fill=(230, 230, 230), font=font)
            y += 20
        # small signature
        draw.text((margin, height - 20), "AI Social (mock)", fill=(160, 160, 160), font=font)
        return img

    def generate_image(self, prompt: str, width: int = 512, height: int = 512, **kwargs) -> bytes:
        img = self._make_image(prompt, width, height)
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    def generate_video(self, prompt: str, frames: int = 8, width: int = 512, height: int = 512, **kwargs) -> bytes:
        # create a simple animated GIF as prototype video
        imgs = []
        for i in range(frames):
            imgs.append(self._make_image(prompt, width, height, frame_idx=i + 1))
        buf = BytesIO()
        imgs[0].save(buf, format="GIF", save_all=True, append_images=imgs[1:], duration=200, loop=0)
        return buf.getvalue()


# Registry of adapters
ADAPTER_REGISTRY: Dict[str, ModelAdapter] = {
    "mock-image-video": MockAdapter(),
}


def list_adapters() -> Dict[str, Dict[str, Any]]:
    return {k: v.info() for k, v in ADAPTER_REGISTRY.items()}


def get_adapter(name: str) -> ModelAdapter:
    if name not in ADAPTER_REGISTRY:
        raise KeyError(f"Adapter not found: {name}")
    return ADAPTER_REGISTRY[name]


# Try to register OpenAI adapter if available and API key present
try:
    import importlib, os
    if os.getenv("OPENAI_API_KEY"):
        openai_mod = importlib.import_module(".openai_adapter", package=__package__)
        # adapter implements same contract (info, generate_image, generate_video)
        ADAPTER_REGISTRY["openai-image"] = openai_mod.OpenAIAdapter()
except Exception:
    # ignore if not available — adapter will raise helpful errors when used
    pass
