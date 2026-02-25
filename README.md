# Task Service

Мини-сервис обработки задач на **FastAPI + RQ + PostgreSQL + Redis**, упакованный в Docker. Управление зависимостями через **uv**.

---
## Быстрый старт

```bash
docker-compose -f .\docker-compose.yml up -d --build
```

---

## API

| Метод | URL | Описание |
|-------|-----|----------|
| POST | `/api/v1/tasks/` | Создать задачу |
| GET  | `/api/v1/tasks/` | Список задач (`?status=new&offset=0&limit=20`) |
| GET  | `/api/v1/tasks/{id}/` | Одна задача |

---

## Что улучшить

- **Observability**: метрики (Prometheus + Grafana)
- **Аутентификация**: JWT или API-ключи на уровне middleware.
