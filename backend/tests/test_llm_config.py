from fastapi.testclient import TestClient

from app.main import app
from app.services import llm_config

client = TestClient(app)


def test_llm_config_round_trip(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(llm_config, "CONFIG_PATH", tmp_path / "llm_config.json")
    empty = client.get("/api/llm/config")
    assert empty.status_code == 200
    assert empty.json()["configured"] is False

    saved = client.put(
        "/api/llm/config",
        json={
            "base_url": "https://example.com/v1",
            "api_key": "sk-test-1234",
            "model": "demo-model",
        },
    )
    assert saved.status_code == 200
    body = saved.json()
    assert body["configured"] is True
    assert body["base_url"] == "https://example.com/v1"
    assert body["model"] == "demo-model"
    assert body["api_key_set"] is True
    assert "1234" in body["api_key_preview"]
    assert "sk-test" not in body["api_key_preview"]

    # Blank key keeps previous
    again = client.put(
        "/api/llm/config",
        json={"base_url": "https://example.com/v1", "api_key": "", "model": "demo-2"},
    )
    assert again.json()["api_key_set"] is True
    assert again.json()["model"] == "demo-2"
