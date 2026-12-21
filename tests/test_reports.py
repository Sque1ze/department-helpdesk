import csv
import io

from fastapi.testclient import TestClient

from app.main import app
from app.storage import storage

client = TestClient(app)


def test_summary_counts_statuses():
    storage.clear()
    client.post("/items", json={"title": "Перший"})
    client.post("/items", json={"title": "Другий"})

    assert client.get("/reports/summary").json()["new"] == 2


def test_export_contains_created_item_without_writing_files(monkeypatch, tmp_path):
    storage.clear()
    monkeypatch.chdir(tmp_path)
    title = 'Заявка, "довідка"'
    created = client.post("/items", json={"title": title}).json()

    response = client.get("/reports/export.csv")

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert response.headers["content-disposition"] == 'attachment; filename="items.csv"'
    rows = list(csv.DictReader(io.StringIO(response.text)))
    assert len(rows) == 1
    assert rows[0]["title"] == title
    assert rows[0]["id"] == str(created["id"])
    assert not list(tmp_path.iterdir())
