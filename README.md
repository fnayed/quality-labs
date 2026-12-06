# Task List — інженерія якості та супровід програмних систем

Навчальний вебзастосунок «Список задач» (FastAPI + PostgreSQL + nginx), на якому
виконуються лабораторні роботи з дисципліни «Інженерія якості та супровід програмних систем».

## Запуск

```bash
docker compose up --build
```

Застосунок: http://localhost:8080, API: http://localhost:8000/docs

## Структура

- `backend/` — REST API (Python 3.12, FastAPI, SQLAlchemy)
- `frontend/` — веб-сторінка (nginx, HTML/JS)
- `.github/workflows/ci.yml` — CI: лінт і тести
