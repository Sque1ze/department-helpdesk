from secrets import token_urlsafe

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_lists_items(monkeypatch):
    key = token_urlsafe()
    monkeypatch.setenv("INTERNAL_API_KEY", key)
    storage.clear()
    try:
        assert client.post("/items", json={"title": "Тестова заявка"}).status_code == 201
        response = client.get("/summary", headers={"X-Internal-Key": key})
        assert response.status_code == 200
        assert response.headers["content-type"].startswith("text/plain")
        assert "Тестова заявка" in response.text
    finally:
        storage.clear()


def test_summary_requires_key_and_rejects_rotated_key(monkeypatch):
    old_key = token_urlsafe()
    monkeypatch.setenv("INTERNAL_API_KEY", old_key)
    assert client.get("/summary", headers={"X-Internal-Key": old_key}).status_code == 200

    monkeypatch.setenv("INTERNAL_API_KEY", token_urlsafe())
    assert client.get("/summary").status_code == 401
    assert client.get("/summary", headers={"X-Internal-Key": old_key}).status_code == 401


def test_summary_unavailable_without_configuration(monkeypatch):
    monkeypatch.delenv("INTERNAL_API_KEY", raising=False)
    assert client.get("/summary").status_code == 503
    assert client.get("/health").status_code == 200
