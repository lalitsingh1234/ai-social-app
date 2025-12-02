import base64
from fastapi.testclient import TestClient

from backend.app.main import app


client = TestClient(app)


def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json().get("status") == "ok"


def test_models_list():
    r = client.get("/api/models")
    assert r.status_code == 200
    j = r.json()
    # at least mock adapter should be present
    assert "mock-image-video" in j


def test_generate_image_mock():
    # Use the mock adapter explicitly for a predictable test
    payload = {"prompt": "test prompt", "model": "mock-image-video", "width": 128, "height": 128}
    r = client.post("/api/generate/image", json=payload)
    assert r.status_code == 200
    j = r.json()
    assert j.get("mime") == "image/png"
    data = j.get("data")
    assert data is not None
    # ensure it's valid base64
    raw = base64.b64decode(data)
    assert len(raw) > 0
