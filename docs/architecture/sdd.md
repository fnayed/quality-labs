---
owner: fnayed
status: published
review_date: 2027-06-04
tags: [architecture]
---

# System Design Document — Task List

## C4: контейнерна діаграма

```mermaid
C4Container
  title Task List — контейнери
  Person(user, "Користувач", "Веде список задач у браузері")
  System_Boundary(s, "Task List") {
    Container(fe, "Frontend", "nginx, HTML/JS", "Сторінка, проксування /api")
    Container(api, "Backend API", "Python 3.12, FastAPI", "CRUD задач, статистика, health, info")
    ContainerDb(db, "Database", "PostgreSQL 16", "Таблиця tasks")
  }
  Rel(user, fe, "HTTP", ":8080")
  Rel(fe, api, "REST/JSON", "/api -> :8000")
  Rel(api, db, "SQL", "SQLAlchemy + psycopg")
```

## Компоненти

| Компонент | Відповідальність | Залежності | Взаємодіє з | Розгортання |
|---|---|---|---|---|
| Frontend | сторінка списку задач, лічильник виконаних, проксування `/api` | nginx, `app.js`, `utils.js` | Backend API | [ISD: Frontend](isd.md#frontend) |
| Backend API | CRUD, статистика задач, валідація Pydantic, створення схеми з повторними спробами (`init_db`) | FastAPI, SQLAlchemy 2, psycopg 3 | Frontend, Database | [ISD: Backend](isd.md#backend) |
| Database | зберігання задач | PostgreSQL 16, том `db-data` | Backend API | [ISD: Database](isd.md#database) |

## Модель даних

```mermaid
erDiagram
  TASKS {
    int id PK
    string title "1..200, NOT NULL"
    boolean done "default false"
  }
```

## API-контракти

| Метод | Шлях | Запит | Відповідь |
|---|---|---|---|
| GET | `/api/health` | — | 200 `{"status":"ok"}` |
| GET | `/api/info` | — | 200 `{version, env, log_level, pod}` |
| GET | `/api/tasks` | — | 200 `[Task]` |
| POST | `/api/tasks` | `{"title": str}` | 201 `Task`; 422 |
| PATCH | `/api/tasks/{id}` | `{"done": bool}` | 200 `Task`; 404 |
| DELETE | `/api/tasks/{id}` | — | 204; 404 |
| GET | `/api/tasks/stats` | — | 200 `{total, done, open}` |

Рішення: [ADR-0001](adr/ADR-0001-postgresql.md), [ADR-0002](adr/ADR-0002-fastapi-rest.md).
