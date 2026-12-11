from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_ok() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "ok"
    assert payload["app"] == "Language & Meaning Lab"
    assert "device" in payload
    assert "preferred" in payload["device"]
    assert "devices" in payload["device"]
    assert payload["device"]["devices"]["cpu"] is True
    assert "llm" in payload
    assert "configured" in payload["llm"]


def test_health_under_api_prefix() -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_device_probe_no_download() -> None:
    """Scaffold device probe must not require model weights."""
    from app.core.device import probe_device

    info = probe_device()
    assert info["preferred"] in {"cpu", "cuda", "mps"}
    assert "detail" in info
