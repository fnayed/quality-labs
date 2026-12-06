---
owner: fnayed
status: published
review_date: 2027-03-06
tags: [ops]
---

# Як долучитися до розробки

1. Налаштувати [локальне середовище](local-setup.md).
2. Дотримуватися [стандартів коду](code-standards.md).
3. Створити гілку від `main`, відкрити Pull Request.
4. Перед релізом пройти чек-лист нижче та оновити [журнал змін](../changelog.md).

## Чек-лист «docs-or-don't-merge»

Pull Request, що змінює публічну поведінку (новий ендпоінт, зміна конфігурації,
формат відповіді), **не зливається**, доки не виконано:

- [ ] оновлено `docs/api/openapi.yaml` і contract-тест проходить;
- [ ] оновлено зачеплені сторінки `docs/` (SDD, ISD, runbook);
- [ ] додано запис у `CHANGELOG.md`;
- [ ] у змінених сторінках оновлено `review_date`;
- [ ] конвеєр `docs` зелений.

## Definition of Done для документації

| Що перевіряється | Інструмент |
|---|---|
| Контракти API | Spectral + contract-тест |
| Розмітка | markdownlint |
| Посилання і навігація | `mkdocs build --strict` |
| Актуальність | `review_date` у front matter (скрипт `scripts/check_review_dates.sh`) |

Застарілі сторінки не видаляються: їм ставиться `status: deprecated` і посилання
на актуальний документ.
