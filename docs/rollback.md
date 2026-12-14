# Демонстрація rollback

## 1. Мета

Перевірити можливість відновлення працездатності
Department Helpdesk після невдалого оновлення.

Дата проведення: 14.12.2026.
Середовище: GitHub Codespaces, Docker.
Усі часові позначки наведено в UTC.

## 2. Версії сервісу

- v0.1.0 — стабільний реліз, PR #27.
- v0.1.1 — новий реліз, PR #28.

У версії v0.1.1 застосовано коміт викладача
db8306a з гілки course/challenge/lr06.

Змінна APP_ENV стала обов'язковою, а значення
local за замовчуванням було прибрано.

## 3. Перевірка стабільної версії

Завантаження образів:

```bash
docker pull ghcr.io/sque1ze/department-helpdesk:v0.1.0
docker pull ghcr.io/sque1ze/department-helpdesk:v0.1.1
```

Запуск стабільної версії:

```bash
docker run -d --name lr6-baseline \
  -p 127.0.0.1:18080:8000 \
  ghcr.io/sque1ze/department-helpdesk:v0.1.0
```

Перевірка API:

```bash
curl --fail http://127.0.0.1:18080/health
```

Фактична відповідь:

```json
{"status":"ok","version":"0.1.0"}
```

## 4. Невдале оновлення

Час початку оновлення: 2026-12-14T18:38:56Z.

```bash
docker stop lr6-baseline
docker rm lr6-baseline

docker run -d --name lr6-broken \
  -p 127.0.0.1:18080:8000 \
  ghcr.io/sque1ze/department-helpdesk:v0.1.1

docker wait lr6-broken
docker logs lr6-broken
```

Контейнер завершив роботу з кодом 3.

Фрагмент фактичного журналу:

```text
INFO:     Waiting for application startup.
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

Причина: попередня команда запуску контейнера
не передавала обов'язкову змінну APP_ENV.

## 5. Виконання rollback

Початок: 2026-12-14T18:38:59Z.

```bash
docker rm lr6-broken

docker run -d --name lr6-restored \
  -p 127.0.0.1:18080:8000 \
  ghcr.io/sque1ze/department-helpdesk:v0.1.0
```

Після запуску виконувалася повторна перевірка
endpoint /health до отримання успішної відповіді.

```bash
curl --fail http://127.0.0.1:18080/health
```

Фактична відповідь:

```json
{"status":"ok","version":"0.1.0"}
```

Фрагмент журналу відновленого контейнера:

```text
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     172.17.0.1:48348 - "GET /health HTTP/1.1" 200 OK
```

Завершення: 2026-12-14T18:39:01Z.

## 6. Час відкату

- Початок: 18:38:59 UTC.
- Завершення: 18:39:01 UTC.
- Тривалість rollback: 2 секунди.
- У хвилинах: 0 хвилин 2 секунди (0.033 хвилини).
- Код завершення скрипту: 0.

Час виміряно від початку процедури відкату
до отримання успішної відповіді /health.

Обидва Docker-образи були завантажені заздалегідь,
тому час завантаження образів не входить у вимірювання.

## 7. Що зробили б інакше

- Перед публікацією релізу перевіряли б запуск
  готового Docker-образу, а не лише його складання.
- Додали б smoke-тест контейнера до CI.
- Перевіряли б сумісність змін конфігурації
  з попередньою командою запуску.
- Документували б нові обов'язкові змінні оточення.
- Зберігали б попередній стабільний образ
  для швидкого відновлення сервісу.

Для запуску v0.1.1 потрібно явно передавати
змінну APP_ENV, наприклад:

```bash
docker run --rm -e APP_ENV=local -p 8000:8000 \
  ghcr.io/sque1ze/department-helpdesk:v0.1.1
```

## 8. Висновок

Rollback успішно виконано шляхом заміни контейнера
v0.1.1 на попередній стабільний образ v0.1.0.

Повторне складання образу або зміна історії Git
не знадобилися. Працездатність API відновлено
за 2 секунди та підтверджено відповіддю HTTP 200.

Обидва релізи та Git-теги збережено.

Відкат проведено в тестовому середовищі Codespaces.
Після завершення демонстрації тестові контейнери видалено.

## 9. Посилання

- Issue: https://github.com/Sque1ze/department-helpdesk/issues/26
- PR #27: https://github.com/Sque1ze/department-helpdesk/pull/27
- PR #28: https://github.com/Sque1ze/department-helpdesk/pull/28
- Release v0.1.0: https://github.com/Sque1ze/department-helpdesk/releases/tag/v0.1.0
- Release v0.1.1: https://github.com/Sque1ze/department-helpdesk/releases/tag/v0.1.1
- Release workflow v0.1.0: https://github.com/Sque1ze/department-helpdesk/actions/runs/49352045632
- Release workflow v0.1.1: https://github.com/Sque1ze/department-helpdesk/actions/runs/49354255713
