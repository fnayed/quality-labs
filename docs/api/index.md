---
owner: fnayed
status: published
review_date: 2027-03-06
tags: [api]
---

# API Docs

Довідка нижче **рендериться безпосередньо** з файлу `docs/api/openapi.yaml` —
копії контракту в Markdown немає, тому версія і формати відповідей у довідці не
можуть розійтися зі специфікацією.

<swagger-ui src="openapi.yaml"/>

## Генерація клієнтського SDK

```bash
docker run --rm -v "$PWD:/local" openapitools/openapi-generator-cli generate \
  -i /local/docs/api/openapi.yaml -g python -o /local/sdk-client
```

У CI SDK генерується автоматично й зберігається артефактом `sdk-client`.

## Довідник коду

Опис функцій бекенду з docstring-коментарів — у розділі [Довідник коду](reference.md).
