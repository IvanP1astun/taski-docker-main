# Taski

![CI](https://github.com/IvanP1astun/taski-docker-main/actions/workflows/main.yml/badge.svg)

Учебный проект: менеджер задач (Django REST Framework + React) в Docker с полным CI/CD.

## Стек

- Backend: Django 3.2, Django REST Framework, PostgreSQL 13, gunicorn
- Frontend: React (Create React App)
- Gateway: nginx (раздаёт статику, проксирует `/api/` и `/admin/` в backend)
- CI/CD: GitHub Actions → Docker Hub → деплой на сервер по SSH

## Архитектура

```
браузер → nginx (gateway) ─┬─ /api/, /admin/ → backend (gunicorn) → PostgreSQL
                           └─ /              → статика React
```

## API

| Метод | URL | Описание |
|---|---|---|
| GET | `/api/tasks/` | список задач |
| POST | `/api/tasks/` | создать (`title`, `description`) |
| GET/PUT/PATCH | `/api/tasks/{id}/` | получить / изменить |
| DELETE | `/api/tasks/{id}/` | удалить (в ответе — удалённая задача) |

## Запуск локально

```bash
cp .env.example .env     # заполните значения
docker compose up --build
```

Приложение: http://localhost:8000. Миграции и сбор статики:

```bash
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py collectstatic --noinput
docker compose exec backend cp -r /app/collected_static/. /backend_static/static/
docker compose exec backend python manage.py createsuperuser
```

## Переменные окружения

| Переменная | Назначение |
|---|---|
| `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | параметры БД |
| `DB_HOST`, `DB_PORT` | адрес БД (`db`, `5432` в Docker) |
| `SECRET_KEY` | секретный ключ Django (обязателен) |
| `DEBUG` | `True` / `False`, по умолчанию `False` |
| `ALLOWED_HOSTS` | допустимые хосты через запятую |

## Тесты

```bash
cd backend
SECRET_KEY=test python manage.py test      # нужен PostgreSQL, см. .env.example
python -m flake8 .
```

## CI/CD

Workflow `.github/workflows/main.yml`:

1. **Pull request** — только проверки: flake8, тесты backend (с PostgreSQL), тесты frontend.
2. **Push в `master`** — те же проверки, затем сборка образов backend / frontend / gateway,
   публикация в Docker Hub.

Секреты репозитория: `DOCKER_USERNAME`, `DOCKER_PASSWORD`.

Автоматический деплой отключён: боевого сервера у проекта сейчас нет. Образы публикуются в Docker Hub
(`taski_backend`, `taski_frontend`, `taski_gateway`), на любом сервере проект запускается через
`docker-compose.production.yml` (`docker compose -f docker-compose.production.yml pull && ... up -d`,
затем миграции и сбор статики, как в разделе «Запуск локально»; в `.env` нужен `SECRET_KEY`).

## Автор

Иван Пластун — [IvanP1astun](https://github.com/IvanP1astun)
