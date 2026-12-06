# Task List — інженерія якості та супровід програмних систем

## Призначення

«Список задач» — вебзастосунок для ведення особистих справ: додати задачу, позначити
виконаною, видалити. Сторінка показує лічильник виконаних задач; зведена статистика
(усього / виконано / відкрито) доступна через `GET /api/tasks/stats`. Проєкт використовується
для лабораторних робіт з дисципліни «Інженерія якості та супровід програмних систем».

## Швидкий старт (5 хвилин)

1. Встановити Docker Desktop.
2. `git clone https://github.com/fnayed/quality-labs && cd quality-labs`
3. `docker compose up --build`
4. Відкрити http://localhost:8080 (API-довідка: http://localhost:8000/docs)

## Онбординг

1. Цей README.
2. [docs/architecture/sdd.md](docs/architecture/sdd.md) — як влаштована система.
3. [docs/architecture/isd.md](docs/architecture/isd.md) — де і як вона працює.
4. [docs/architecture/adr/](docs/architecture/adr/) — чому прийняті такі рішення.
5. Запустити тести: `cd backend && pytest`.

## Структура

- `backend/` — REST API (Python 3.12, FastAPI, SQLAlchemy)
- `frontend/` — веб-сторінка (nginx, HTML/JS)
- `docs/` — документація
- `.github/workflows/ci.yml` — CI: лінт і тести

## Документація

База знань: <https://fnayed.github.io/quality-labs/> (збирається з `docs/` конвеєром
`.github/workflows/docs.yml`).

| Перевірка (Definition of Done) | Інструмент |
|---|---|
| Контракти API | Spectral + contract-тест |
| Розмітка | markdownlint |
| Посилання і навігація | `mkdocs build --strict` |
| Актуальність | `review_date` у front matter |
