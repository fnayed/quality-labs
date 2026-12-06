---
owner: fnayed
status: published
review_date: 2027-03-06
tags: [ops]
---

# Infrastructure Specification Document — Task List

## Середовища

| Середовище | Топологія | Запуск | Змінні (без секретів) |
|---|---|---|---|
| dev | Docker Compose, 3 контейнери | `docker compose up --build` | `APP_ENV=docker-compose`, `LOG_LEVEL=info` |
| test | GitHub Actions runner, SQLite | автоматично на PR | `DATABASE_URL=sqlite:///./test.db` |
| production | Docker-хост, Compose + зовнішній том | `docker compose -f docker-compose.yml up -d` | `APP_ENV=prod`, `LOG_LEVEL=warning` |

Пароль БД у production передається через `.env`, який не комітиться.

## Компоненти

### Frontend

Образ `nginx:alpine`, порт 8080 → 80, `nginx.conf` проксує `/api` на `backend:8000`.

### Backend

Образ `python:3.12-slim`, `uvicorn` на порту 8000. Health-перевірка: `GET /api/health`.
При старті 15 спроб підключитися до БД з інтервалом 2 с.

### Database

`postgres:16-alpine`, том `db-data`, healthcheck `pg_isready`.

## Порядок старту

`db` (healthy) → `backend` (healthy, `GET /api/health`) → `frontend`.

Frontend не стартує, доки backend не пройде health-перевірку: при падінні бекенду
спочатку відновлюють БД, потім backend, і лише після цього frontend.

## CI/CD

| Тригер | Стадії | Quality Gates |
|---|---|---|
| PR у main, push у main, тег `v*` | backend: install → compileall → ruff → pytest; frontend: npm ci → build → eslint → node:test | ruff 0 помилок, форматування, pytest зелені, eslint 0 помилок |

## Моніторинг і резервне копіювання

- Перевірка доступності: `GET /api/health` кожні 30 с.
- Логи: stdout контейнерів, `docker compose logs`.
- Резервна копія: щоденний `pg_dump` о 03:00 UTC.
- **RTO = 30 хв** — перезапуск контейнерів + відновлення дампу (обсяг БД < 5 МБ, ~2 хв).
- **RPO = 24 год** — щоденна копія.
