"""Структурований журнал і метрики поточного процесу."""

import json
import logging
import math
from collections import Counter, deque
from datetime import UTC, datetime
from threading import Lock
from time import perf_counter
from uuid import uuid4

from fastapi import Request
from starlette.middleware.base import RequestResponseEndpoint
from starlette.responses import Response

logger = logging.getLogger("app.events")
logger.setLevel(logging.INFO)
logger.propagate = False
logger.addHandler(logging.StreamHandler())

_lock = Lock()
_status_codes: Counter[int] = Counter()
_durations: deque[float] = deque(maxlen=4096)


def log_event(event: str, level: int = logging.INFO, **fields: object) -> None:
    logger.log(
        level,
        json.dumps(
            {
                "ts": datetime.now(UTC).isoformat(),
                "level": logging.getLevelName(level).lower(),
                "event": event,
                **fields,
            },
            ensure_ascii=False,
        ),
    )


def metrics() -> dict[str, int | float | dict[int, int]]:
    with _lock:
        status_codes = dict(_status_codes)
        durations = list(_durations)
    durations.sort()
    return {
        "requests_total": sum(status_codes.values()),
        "errors_total": sum(count for status, count in status_codes.items() if status >= 500),
        "status_codes": status_codes,
        "duration_ms_p95": round(durations[math.ceil(0.95 * len(durations)) - 1], 2)
        if durations
        else 0.0,
    }


def _record_request(request: Request, started: float, status: int, **extra: object) -> None:
    duration_ms = round((perf_counter() - started) * 1000, 2)
    with _lock:
        _status_codes[status] += 1
        _durations.append(duration_ms)
    level = logging.ERROR if status >= 500 else logging.WARNING if status >= 400 else logging.INFO
    log_event(
        "request",
        level,
        request_id=request.state.request_id,
        method=request.method,
        path=request.url.path,
        status=status,
        duration_ms=duration_ms,
        **extra,
    )


async def observe_request(request: Request, call_next: RequestResponseEndpoint) -> Response:
    request.state.request_id = uuid4().hex
    started = perf_counter()
    try:
        response = await call_next(request)
    except Exception as error:
        _record_request(request, started, 500, exception=type(error).__name__)
        raise
    response.headers["X-Request-ID"] = request.state.request_id
    _record_request(request, started, response.status_code)
    return response
