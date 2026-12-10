from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_created_item_is_readable_back():
    storage.clear()

    created = client.post("/items", json={"title": "Перший запис"})
    assert created.status_code == 201
    item_id = created.json()["id"]

    assert client.get("/items").json() != []
    assert client.get(f"/items/{item_id}").json()["title"] == "Перший запис"


def test_partial_item_update():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Питання щодо розкладу", "description": "Консультація"},
    ).json()

    item_id = created["id"]
    response = client.patch(
        f"/items/{item_id}",
        json={"status": "done"},
    )

    assert response.status_code == 200
    assert response.json() == {**created, "status": "done"}
    assert client.get(f"/items/{item_id}").json() == response.json()


def test_update_all_item_fields():
    storage.clear()

    created = client.post("/items", json={"title": "Заявка"}).json()
    item_id = created["id"]

    changes = {
        "title": "Нова назва",
        "description": "Новий опис",
        "status": "in_progress",
    }

    response = client.patch(f"/items/{item_id}", json=changes)

    assert response.status_code == 200
    assert response.json() == {**created, **changes}


def test_update_missing_item():
    storage.clear()

    response = client.patch("/items/999", json={"status": "done"})

    assert response.status_code == 404


def test_update_invalid_fields():
    storage.clear()

    created = client.post("/items", json={"title": "Заявка"}).json()
    item_id = created["id"]

    for payload in (
        {"title": ""},
        {"title": None},
        {"description": None},
        {"status": "invalid"},
        {"status": None},
    ):
        response = client.patch(f"/items/{item_id}", json=payload)
        assert response.status_code == 422

    assert client.get(f"/items/{item_id}").json() == created


def test_delete_item():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Помилкова заявка"},
    ).json()

    another = client.post(
        "/items",
        json={"title": "Інша заявка"},
    ).json()

    item_id = created["id"]
    response = client.delete(f"/items/{item_id}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/items/{item_id}").status_code == 404
    assert client.get("/items").json() == [another]


def test_delete_item_twice():
    storage.clear()

    created = client.post(
        "/items",
        json={"title": "Заявка для видалення"},
    ).json()

    item_id = created["id"]

    first = client.delete(f"/items/{item_id}")
    second = client.delete(f"/items/{item_id}")

    assert first.status_code == 204
    assert second.status_code == 404


def test_filter_and_sort_together():
    storage.clear()

    client.post("/items", json={"title": "Перша", "status": "done"})
    client.post("/items", json={"title": "Друга", "status": "new"})
    client.post("/items", json={"title": "Третя", "status": "done"})

    response = client.get("/items?status=done&sort=-created_at")

    assert response.status_code == 200
    assert [item["title"] for item in response.json()] == ["Третя", "Перша"]


def test_unknown_status_is_rejected():
    storage.clear()

    response = client.get("/items?status=invalid")

    assert response.status_code == 422
