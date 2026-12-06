---
owner: fnayed
status: published
review_date: 2027-03-06
tags: [architecture, ops]
---

# Legacy-компонент: ініціалізація БД і health-перевірка

Компонент обрано за аудитом ЛР10: функція `init_db` і ендпоінт `/api/health`
не мали жодного документа — знання були лише в коді й коментарях
(Code-Doc Ratio 2 : 0). Від них залежить старт і здоров'я всього API.

Рівні довіри: **verified** — перевірено читанням коду або запуском тесту;
**assumed** — гіпотеза, потребує перевірки.

## Граф залежностей

```mermaid
flowchart LR
  uvicorn -->|lifespan| init_db
  init_db -->|create_all| engine[(engine / DATABASE_URL)]
  compose[docker compose healthcheck] -->|GET| health["/api/health"]
  frontend -->|depends_on healthy| compose
  routes["/api/tasks*"] --> get_db --> SessionLocal --> engine
  health -.->|до CAPA-1 не звертався до БД| engine
```

## Твердження

| № | Твердження | Рівень довіри | Доказ |
|---|---|---|---|
| 1 | `init_db` викликається один раз у `lifespan` при старті процесу | verified | `backend/app/main.py`, `lifespan()` |
| 2 | 15 спроб з паузою 2 с, потім `RuntimeError` — процес не стартує | verified | `init_db(attempts=15, delay=2.0)` |
| 3 | `create_all` створює лише відсутні таблиці і не змінює існуючі | verified | документація SQLAlchemy, поведінка `MetaData.create_all` |
| 4 | `/api/health` повертає 200 без звернення до БД | verified | код до CAPA-1; тест `test_health_reports_db_outage` падав |
| 5 | при втраті БД після старту запити до `/api/tasks` дають 500 з тілом `text/plain` | verified | тест `test_db_outage_returns_json_error`, інцидент INC-001 |
| 6 | пул з'єднань SQLAlchemy сам відновлюється після повернення БД | assumed | не перевірено; потрібен тест з перезапуском PostgreSQL |
| 7 | 30 с сумарного очікування достатньо для старту PostgreSQL у Compose | assumed | на практиці БД стартує за 3–5 с; на повільних хостах не перевірено |

## Конфігурація

| Змінна | За замовчуванням | Призначення |
|---|---|---|
| `DATABASE_URL` | `sqlite:///./local.db` | адреса БД; у Compose — PostgreSQL |
| `LOG_LEVEL` | `info` | рівень логування, повідомлення про спроби підключення — `WARNING` |

## Реєстр технічного боргу

| ID | Тип | Опис | Наслідки | Пріоритет |
|---|---|---|---|---|
| TD-1 | architecture | схема створюється `create_all`, міграцій немає | нове поле на production потребує ручного SQL, ризик втрати даних | високий → RFC-001 |
| TD-2 | code | health-перевірка не перевіряє БД | оркестратор вважає сервіс здоровим під час відмови БД (INC-001) | критичний → CAPA-1 |
| TD-3 | code | помилки БД повертаються як `500 text/plain` | порушення контракту `Error`, клієнт не може розібрати помилку | високий → CAPA-2 |
| TD-4 | test | немає тестів сценарію «БД недоступна» | регресія TD-2/TD-3 непомітна | високий → CAPA-3 |
| TD-5 | documentation | поведінка старту не описана | черговий не знає порядку відновлення | середній → ISD «Відновлення після відмови» |
| TD-6 | test | твердження 6 не перевірене | можливий повторний простій після повернення БД | середній, у плані супроводу |
