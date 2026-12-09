import os
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest
from sqlalchemy import delete, event, func, insert, select
from sqlalchemy.orm import Session

from club_platform.database import get_engine
from club_platform.modules.activity_log.models import ActivityLog
from club_platform.modules.activity_log.purge import (
    PurgeTimeBudgetExceeded,
    purge_old_activity_log,
)


DATABASE_URL = os.environ.get("DATABASE_URL")
pytestmark = pytest.mark.skipif(
    not DATABASE_URL,
    reason="Set DATABASE_URL to run the PostgreSQL 17 integration tests",
)


def make_prefix() -> str:
    return f"test_purge_{uuid4().hex}"


def insert_events(
    prefix: str,
    now: datetime,
    ages_in_days: list[int],
) -> None:
    rows = [
        {
            "event_type": f"{prefix}_{index}",
            "entity_type": "test",
            "entity_id": index,
            "occurred_at": now - timedelta(days=age),
        }
        for index, age in enumerate(ages_in_days)
    ]
    with get_engine().begin() as connection:
        connection.execute(insert(ActivityLog), rows)


def insert_expired_events(prefix: str, now: datetime, count: int) -> None:
    insert_events(prefix, now, [1036] * count)


def count_events(prefix: str) -> int:
    with Session(get_engine()) as session:
        return session.scalar(
            select(func.count()).select_from(ActivityLog).where(
                ActivityLog.event_type.like(f"{prefix}_%")
            )
        )


def remove_events(prefix: str) -> None:
    with get_engine().begin() as connection:
        connection.execute(
            delete(ActivityLog).where(ActivityLog.event_type.like(f"{prefix}_%"))
        )


def test_purge_removes_only_events_older_than_1035_days() -> None:
    prefix = make_prefix()
    now = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
    ages = [1036, 1035, 1034, 180]
    insert_events(prefix, now, ages)

    try:
        result = purge_old_activity_log(get_engine(), now=now)

        assert result.deleted_rows == 1
        assert result.batches == 1
        assert count_events(prefix) == 3

        replay_result = purge_old_activity_log(get_engine(), now=now)

        assert replay_result.deleted_rows == 0
        assert replay_result.batches == 0
        assert count_events(prefix) == 3
    finally:
        remove_events(prefix)


def test_purge_resumes_after_an_interrupted_batch() -> None:
    prefix = make_prefix()
    now = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
    insert_expired_events(prefix, now, 5001)
    engine = get_engine()
    delete_count = 0

    def interrupt_second_delete(
        connection,
        cursor,
        statement,
        parameters,
        context,
        executemany,
    ) -> None:
        nonlocal delete_count
        if statement.lstrip().startswith("WITH candidates AS"):
            delete_count += 1
            if delete_count == 2:
                raise RuntimeError("simulated worker interruption")

    event.listen(engine, "before_cursor_execute", interrupt_second_delete)
    try:
        with pytest.raises(RuntimeError, match="simulated worker interruption"):
            purge_old_activity_log(engine, now=now)
    finally:
        event.remove(engine, "before_cursor_execute", interrupt_second_delete)

    try:
        assert count_events(prefix) == 1

        resumed_result = purge_old_activity_log(engine, now=now)

        assert resumed_result.deleted_rows == 1
        assert resumed_result.batches == 1
        assert count_events(prefix) == 0
    finally:
        remove_events(prefix)


def test_parallel_purge_runs_share_the_expired_rows_safely() -> None:
    prefix = make_prefix()
    now = datetime(2026, 12, 9, 12, 0, tzinfo=timezone.utc)
    row_count = 5001
    insert_expired_events(prefix, now, row_count)

    try:
        with ThreadPoolExecutor(max_workers=2) as executor:
            runs = [
                executor.submit(purge_old_activity_log, get_engine(), now=now)
                for _ in range(2)
            ]
            results = [run.result(timeout=30) for run in runs]

        assert sum(result.deleted_rows for result in results) == row_count
        assert count_events(prefix) == 0
    finally:
        remove_events(prefix)


def test_purge_rejects_a_budget_over_five_minutes() -> None:
    with pytest.raises(ValueError, match="cannot exceed 300 seconds"):
        purge_old_activity_log(get_engine(), budget_seconds=301)


def test_purge_stops_when_its_deadline_has_expired() -> None:
    with pytest.raises(PurgeTimeBudgetExceeded):
        purge_old_activity_log(get_engine(), budget_seconds=1e-12)
