---
owner: fnayed
status: published
review_date: 2027-03-06
tags: [ops]
---

# Локальне середовище

## Бекенд без Docker

```bash
cd backend
python -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Без `DATABASE_URL` використовується SQLite-файл `local.db`.

## Документація

```bash
pip install -r requirements-docs.txt
mkdocs serve
```

Сайт: <http://127.0.0.1:8000>. Перед пушем: `mkdocs build --strict`.
