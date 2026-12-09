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

## Очистка журнала действий

После миграции очистку можно запустить вручную на тестовой базе:

```powershell
uv run purge-old-activity-log
```

Для ежедневного запуска служба systemd выполняет ту же команду в 03:30 по локальному времени сервера. В примере проект расположен в `/opt/club`, а служба работает от системного пользователя `club`. Создайте этого пользователя и подготовьте окружение в `/opt/club/.venv` на системном Python 3.12 или новее. Используйте установленный вне домашних каталогов Python, например `uv sync --locked --no-dev --python /usr/bin/python3`. Для подключения к PostgreSQL задайте `DATABASE_URL` в `/etc/club/club.env` и ограничьте доступ к файлу.

Установите файлы из `deploy/` в `/etc/systemd/system/`, затем включите расписание:

```sh
sudo systemctl daemon-reload
sudo systemctl enable --now club-activity-log-purge.timer
```

Проверить расписание и состояние можно командами `systemctl list-timers club-activity-log-purge.timer` и `systemctl status club-activity-log-purge.service`. Для ручного запуска используйте `sudo systemctl start club-activity-log-purge.service`.

## Проверки

Для полного набора тестов укажите `DATABASE_URL` в окружении и используйте отдельную тестовую базу PostgreSQL 17. Например, в PowerShell:

```powershell
$env:DATABASE_URL = 'postgresql+psycopg://user:password@127.0.0.1:5432/club_test'
uv sync --locked
uv run alembic upgrade head
uv run pytest
uv run lint-imports
uv build
```

Контракт слоёв в `pyproject.toml` проверяет направление межмодульных импортов. Отдельный контракт запрещает модулю импортировать пакет моделей другого модуля. Те же проверки выполняются в CI вместе с миграцией чистой PostgreSQL 17, HTTP smoke-check и запуском службы очистки.
