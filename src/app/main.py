"""HTTP-шар сервісу Department Helpdesk."""

from fastapi import FastAPI, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from app import __version__
from app.config import settings
from app.models import Item, ItemCreate, ItemStatus, ItemUpdate
from app.observability import log_event, metrics, observe_request
from app.reports import router as reports_router
from app.storage import storage
from app.summary import router as summary_router

app = FastAPI(title=settings.app_name, version=__version__, lifespan=settings.lifespan)
app.include_router(summary_router)
app.include_router(reports_router)
app.middleware("http")(observe_request)
app.get("/metrics")(metrics)


@app.exception_handler(Exception)
async def unexpected_error(request: Request, _error: Exception) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"detail": "Внутрішня помилка сервісу"},
        headers={"X-Request-ID": request.state.request_id},
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Проста перевірка живості. Потрібна пайплайну і моніторингу."""
    return {"status": "ok", "version": __version__}


@app.get("/items", response_model=list[Item])
def list_items(
    status: ItemStatus | None = None,
    sort: str = "created_at",
    q: str = "",
) -> list[Item]:
    items = storage.list_all()

    if status is not None:
        items = [item for item in items if item.status == status]

    if q:
        query = q.casefold()
        items = [item for item in items if query in item.title.casefold()]

    if sort not in ("created_at", "-created_at"):
        raise HTTPException(status_code=422, detail="Сортувати можна лише за created_at")

    newest_first = sort == "-created_at"
    return sorted(items, key=lambda item: item.created_at, reverse=newest_first)


@app.post("/items", response_model=Item, status_code=201)
def create_item(payload: ItemCreate) -> Item:
    item = storage.add(payload)
    log_event("item.created", item_id=item.id)
    return item


@app.get("/items/{item_id}", response_model=Item)
def get_item(item_id: int) -> Item:
    item = storage.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.patch("/items/{item_id}", response_model=Item)
def update_item(item_id: int, payload: ItemUpdate) -> Item:
    item = storage.update(item_id, payload)
    if item is None:
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return item


@app.delete("/items/{item_id}", status_code=204)
def delete_item(item_id: int) -> Response:
    if not storage.delete(item_id):
        raise HTTPException(status_code=404, detail="Запис не знайдено")
    return Response(status_code=204)
