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

## Експлуатаційні процедури

### Розгортання версії

Процедура, health-перевірка і відкат — у [RB-001](../runbooks/RB-001.md).

### Оновлення з міграціями

1. Прочитати запис версії в [журналі змін](../changelog.md): чи є міграція даних.
2. Зробити позачерговий дамп (крок 2 RB-001).
3. Запустити міграцію до старту нової версії бекенду; міграція має бути зворотною.

### Відновлення після відмови

Порядок підняття з урахуванням залежностей:

1. `docker compose up -d db` → дочекатися `pg_isready` (healthy).
2. За потреби відновити дані: `pg_restore -U app -d tasks --clean < останній.dump`.
3. `docker compose up -d backend` → `GET /api/health` = 200.
4. `docker compose up -d frontend`.

### RTO і RPO

| Показник | Ціль | Розрахунок |
|---|---|---|
| RTO | **30 хв** | виявлення алертом 1.5 хв + реакція L1 15 хв + підняття БД 1 хв + `pg_restore` (< 5 МБ) 2 хв + backend і frontend 2 хв + перевірка 5 хв ≈ 27 хв |
| RPO | **24 год** | щоденна повна копія; при збої перед черговою копією втрачаються зміни за добу |

## Backup policy

| Параметр | Значення |
|---|---|
| Обсяг даних | < 5 МБ (таблиця `tasks`) |
| Тип і розклад | повна копія `pg_dump -Fc` щодня о 03:00 UTC; позачергова — перед кожним релізом |
| Інкрементні копії | не використовуються: повна копія займає секунди |
| Retention | 7 щоденних + 4 щотижневих + 3 щомісячні |
| Шифрування | `gpg --symmetric --cipher-algo AES256`, ключ у менеджері паролів власника |
| Правило 3-2-1 | 3 копії: робоча БД, `/backup` на хості (диск), хмарне сховище (об'єктне); 2 типи носіїв; 1 поза майданчиком |

## Restore drill

Щомісяця (перший понеділок) на окремому контейнері:

```bash
docker run -d --name drill -e POSTGRES_PASSWORD=x postgres:16-alpine
gpg -d /backup/latest.dump.gpg > /tmp/latest.dump
docker exec -i drill pg_restore -U postgres -d postgres --create < /tmp/latest.dump
docker exec drill psql -U postgres -d tasks -c "SELECT count(*) FROM tasks;"
docker rm -f drill
```

Критерій успіху: відновлення < 10 хв, кількість рядків збігається з production на
момент копії. Результат записується в журнал drill; копія, відновлення з якої не
перевірялося, резервною не вважається.
