import json
import logging
from datetime import datetime
from io import StringIO

from fastapi.testclient import TestClient

from app.main import app
from app.observability import logger
from app.storage import storage


def test_request_logs_correlate_with_headers_and_count_unhandled_errors(monkeypatch):
    captured = StringIO()
    monkeypatch.setattr(logger, "handlers", [logging.StreamHandler(captured)])
    client = TestClient(app, raise_server_exceptions=False)
    before = client.get("/metrics").json()

    ok = client.get("/health")
    missing = client.get("/missing")

    def unavailable():
        raise RuntimeError("test fault")

    monkeypatch.setattr(storage, "list_all", unavailable)
    failed = client.get("/items")
    after = client.get("/metrics").json()

    responses = [ok, missing, failed]
    assert [response.status_code for response in responses] == [200, 404, 500]
    assert after["errors_total"] == before["errors_total"] + 1
    assert after["requests_total"] == before["requests_total"] + 4
    request_ids = {response.headers["X-Request-ID"] for response in responses}
    assert len(request_ids) == 3
    entries = [json.loads(line) for line in captured.getvalue().splitlines()]
    requests = [entry for entry in entries if entry["request_id"] in request_ids]
    assert [entry["level"] for entry in requests] == ["info", "warning", "error"]
    assert [entry["method"] for entry in requests] == ["GET"] * 3
    assert requests[-1]["exception"] == "RuntimeError"
    assert all(
        datetime.fromisoformat(entry["ts"]).utcoffset().total_seconds() == 0 for entry in requests
    )
