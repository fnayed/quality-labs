---
owner: fnayed
status: published
review_date: 2027-03-06
tags: [ops]
---

# Пакет передачі знань (Handover Package)

## Карта знань

| Питання | Документ |
|---|---|
| Що це і як запустити? | [Головна](index.md) |
| Як влаштовано? | [SDD](architecture/sdd.md) |
| Де і як працює? | [ISD](architecture/isd.md) |
| Чому так? | [ADR-0001](architecture/adr/ADR-0001-postgresql.md) |
| Хто відповідає за документи? | [Регламент](maintenance.md) |
| Що вже перевірено аудитом? | [Аудит](audit/inventory.md) |

## Шлях онбордингу

1. Прочитати README і виконати `docker compose up --build`.
2. Прочитати SDD, відкрити <http://localhost:8000/docs>.
3. Запустити `pytest` у `backend/`.
4. Прочитати ISD: порядок старту, RTO/RPO, резервні копії.
5. Прочитати ADR-0001 і ADR-0002.

## Bus Factor

```text
$ git shortlog -sn
     7  fnayed
```

**Bus Factor = 1.** Single points of knowledge:

- логіка повторних підключень `init_db` (`backend/app/main.py`) — описано в ISD і ADR-0001;
- порядок старту з health-перевірками — описано в ISD;
- конфігурація проксі `/api` у `frontend/nginx.conf` — описано в ISD.

Після передачі пакета новий учасник може розгорнути, перевірити й відновити систему
без участі автора — стан «Always Ready to Handover».
