from fastapi.testclient import TestClient

from app.main import app
from app.models import MAX_DESCRIPTION_LENGTH
from app.storage import storage

client = TestClient(app)


def test_create_rejects_description_above_limit():
    storage.clear()
    at_limit = "а" * MAX_DESCRIPTION_LENGTH
    assert (
        client.post("/items", json={"title": "Заявка", "description": at_limit}).status_code == 201
    )
    response = client.post("/items", json={"title": "Заявка", "description": at_limit + "а"})
    assert response.status_code == 422
    assert len(client.get("/items").json()) == 1


def test_patch_rejects_description_above_limit_without_modifying_item():
    storage.clear()
    item_id = client.post("/items", json={"title": "Заявка"}).json()["id"]
    path = f"/items/{item_id}"
    at_limit = "а" * MAX_DESCRIPTION_LENGTH
    assert client.patch(path, json={"description": at_limit}).status_code == 200
    assert client.patch(path, json={"description": at_limit + "а"}).status_code == 422
    assert client.get(path).json()["description"] == at_limit
