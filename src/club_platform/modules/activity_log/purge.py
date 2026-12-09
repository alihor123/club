from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from math import ceil, isfinite
from time import monotonic, sleep

from sqlalchemy import Engine, text

from club_platform.database import get_engine

RETENTION_DAYS = 1035
MAX_BATCH_SIZE = 5000
MAX_BUDGET_SECONDS = 300
DEFAULT_BUDGET_SECONDS = 285
LOCK_POLL_INTERVAL_SECONDS = 0.1

_DELETE_BATCH = text(
    """
    WITH candidates AS (
        SELECT id
        FROM activity_log
        WHERE occurred_at < :cutoff
        ORDER BY occurred_at, id
        LIMIT :batch_size
        FOR UPDATE SKIP LOCKED
    )
    DELETE FROM activity_log AS log
    USING candidates
    WHERE log.id = candidates.id
    RETURNING log.id
    """
)
_HAS_EXPIRED_ROWS = text(
    "SELECT EXISTS (SELECT 1 FROM activity_log WHERE occurred_at < :cutoff)"
)
_SET_TIMEOUTS = text(
    "SELECT set_config('statement_timeout', :statement_timeout, true), "
    "set_config('lock_timeout', :lock_timeout, true)"
)


class PurgeTimeBudgetExceeded(TimeoutError):
    """Raised when cleanup cannot finish within its time budget."""


@dataclass(frozen=True)
class PurgeResult:
    deleted_rows: int
    batches: int
    elapsed_seconds: float


def purge_old_activity_log(
    engine: Engine | None = None,
    *,
    now: datetime | None = None,
    budget_seconds: float = DEFAULT_BUDGET_SECONDS,
    batch_size: int = MAX_BATCH_SIZE,
) -> PurgeResult:
    if not isfinite(budget_seconds) or budget_seconds <= 0:
        raise ValueError("budget_seconds must be positive and finite")
    if budget_seconds > MAX_BUDGET_SECONDS:
        raise ValueError("budget_seconds cannot exceed 300 seconds")
    if not 0 < batch_size <= MAX_BATCH_SIZE:
        raise ValueError("batch_size must be between 1 and 5000")

    started_at = monotonic()
    deadline = started_at + budget_seconds
    current_time = now or datetime.now(timezone.utc)
    if current_time.tzinfo is None:
        raise ValueError("now must include a timezone")
    cutoff = current_time - timedelta(days=RETENTION_DAYS)
    db_engine = engine or get_engine()
    deleted_rows = 0
    batches = 0

    while True:
        remaining_seconds = deadline - monotonic()
        if remaining_seconds <= 0:
            raise PurgeTimeBudgetExceeded("activity log cleanup exceeded its time budget")

        deleted_in_batch = _delete_batch(
            db_engine,
            cutoff,
            batch_size,
            remaining_seconds,
        )
        if deleted_in_batch:
            deleted_rows += deleted_in_batch
            batches += 1
            continue

        remaining_seconds = deadline - monotonic()
        if remaining_seconds <= 0:
            raise PurgeTimeBudgetExceeded("activity log cleanup exceeded its time budget")

        if not _has_expired_rows(db_engine, cutoff, remaining_seconds):
            break

        sleep(min(LOCK_POLL_INTERVAL_SECONDS, remaining_seconds))

    return PurgeResult(
        deleted_rows=deleted_rows,
        batches=batches,
        elapsed_seconds=monotonic() - started_at,
    )


def _delete_batch(
    engine: Engine,
    cutoff: datetime,
    batch_size: int,
    remaining_seconds: float,
) -> int:
    with engine.begin() as connection:
        _set_transaction_timeouts(connection, remaining_seconds)
        result = connection.execute(
            _DELETE_BATCH,
            {"cutoff": cutoff, "batch_size": batch_size},
        )
        return len(result.fetchall())


def _has_expired_rows(
    engine: Engine,
    cutoff: datetime,
    remaining_seconds: float,
) -> bool:
    with engine.begin() as connection:
        _set_transaction_timeouts(connection, remaining_seconds)
        return bool(
            connection.scalar(_HAS_EXPIRED_ROWS, {"cutoff": cutoff})
        )


def _set_transaction_timeouts(connection, remaining_seconds: float) -> None:
    remaining_milliseconds = max(1, ceil(remaining_seconds * 1000))
    lock_timeout_milliseconds = min(5000, remaining_milliseconds)
    connection.execute(
        _SET_TIMEOUTS,
        {
            "statement_timeout": f"{remaining_milliseconds}ms",
            "lock_timeout": f"{lock_timeout_milliseconds}ms",
        },
    )
