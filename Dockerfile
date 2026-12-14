FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/Sque1ze/department-helpdesk"

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0 \
    APP_PORT=8000 \
    APP_RELOAD=0

COPY pyproject.toml ./

RUN python -c 'import tomllib; print("\n".join(tomllib.load(open("pyproject.toml", "rb"))["project"]["dependencies"]))' > /tmp/requirements.txt \
    && pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt

RUN groupadd --system app \
    && useradd --system --gid app --no-create-home app

COPY src/ ./src/

USER app

EXPOSE 8000

CMD ["python", "-m", "app"]
