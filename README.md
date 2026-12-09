# Club Platform

Модульный монолит на FastAPI и PostgreSQL 17.

## Локальный запуск

Нужны Python 3.12+ и `uv`. Создайте локальный `.env` на основе `.env.example` и укажите строку подключения к PostgreSQL 17. `.env` не добавляется в Git.

```powershell
uv sync
uv run alembic upgrade head
uv run uvicorn club_platform.main:app --reload
```

Проверка готовности приложения и БД доступна по адресу `http://127.0.0.1:8000/health`.

## Проверки

```powershell
uv run pytest
uv run lint-imports
```

Контракт слоёв в `pyproject.toml` проверяет направление межмодульных импортов. Отдельный контракт запрещает модулю импортировать пакет моделей другого модуля. Те же проверки выполняются в CI вместе с миграцией чистой PostgreSQL 17 и HTTP smoke-check.
