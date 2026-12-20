FROM python:3.12-slim

LABEL org.opencontainers.image.source="https://github.com/Sque1ze/department-helpdesk"

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0 \
    APP_PORT=8000 \
    APP_RELOAD=0

COPY requirements.txt ./

RUN pip install --no-cache-dir -r requirements.txt

RUN groupadd --system app \
    && useradd --system --gid app --no-create-home app

COPY src/ ./src/

USER app

EXPOSE 8000

CMD ["python", "-m", "app"]
