from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_search_matches_title_case_insensitively_and_preserves_filters():
    storage.clear()
    for title, status in (
        ("Перша ДОВІДКА", "new"),
        ("Довідка готова", "done"),
        ("Друга довідка", "new"),
        ("Інша заявка", "new"),
    ):
        response = client.post("/items", json={"title": title, "status": status})
        assert response.status_code == 201

    response = client.get("/items", params={"q": "дОвІд", "status": "new", "sort": "-created_at"})
    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Друга довідка", "Перша ДОВІДКА"]
    assert client.get("/items", params={"q": ""}).json() == client.get("/items").json()
