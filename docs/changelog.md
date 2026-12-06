---
owner: fnayed
status: published
review_date: 2027-03-06
tags: [ops]
---

# Журнал змін

## [1.1.1] — 2026-12-06

### Виправлено

- `GET /api/health` перевіряє БД і повертає 503 при її недоступності (INC-001, CAPA-1).
- Помилки БД повертаються як `503 {"detail": "Database unavailable"}` за схемою `Error` (CAPA-2).

## [1.1.0] — 2026-12-06

### Додано

- `GET /api/tasks/stats` — статистика задач.
- OpenAPI-специфікація `docs/api/openapi.yaml`, contract-тест, база знань MkDocs.

### Змінено

- Frontend стартує лише після успішної health-перевірки backend.

## [1.0.0] — 2026-12-06

- Базовий застосунок «Список задач»: CRUD задач, health, info.
