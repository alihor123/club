import os
from uuid import uuid4

import pytest
from sqlalchemy import delete, select
from sqlalchemy.orm import Session

from club_platform.database import get_engine
from club_platform.modules.activity_log import record_event
from club_platform.modules.activity_log.models import ActivityLog


DATABASE_URL = os.environ.get("DATABASE_URL")
pytestmark = pytest.mark.skipif(
    not DATABASE_URL,
    reason="Set DATABASE_URL to run the PostgreSQL 17 integration tests",
)


def make_event_type(prefix: str) -> str:
    return f"test_{prefix}_{uuid4().hex}"


def remove_event(event_type: str) -> None:
    with Session(get_engine()) as session:
        with session.begin():
            session.execute(
                delete(ActivityLog).where(ActivityLog.event_type == event_type)
            )


def test_record_event_is_visible_after_caller_commits() -> None:
    event_type = make_event_type("commit")
    try:
        with Session(get_engine()) as session:
            with session.begin():
                event = record_event(
                    session,
                    event_type=event_type,
                    entity_type="test",
                    entity_id=1,
                    details="committed integration event",
                )
                assert event.id is None
                session.flush()

        with Session(get_engine()) as session:
            stored_event = session.scalar(
                select(ActivityLog).where(ActivityLog.event_type == event_type)
            )

        assert stored_event is not None
        assert stored_event.id is not None
        assert stored_event.actor_id is None
        assert stored_event.occurred_at.tzinfo is not None
    finally:
        remove_event(event_type)


def test_record_event_is_rolled_back_with_callers_transaction() -> None:
    event_type = make_event_type("rollback")

    with pytest.raises(RuntimeError, match="rollback test"):
        with Session(get_engine()) as session:
            with session.begin():
                record_event(
                    session,
                    event_type=event_type,
                    entity_type="test",
                    entity_id=2,
                    details="rolled back integration event",
                )
                session.flush()
                raise RuntimeError("rollback test")

    with Session(get_engine()) as session:
        stored_event = session.scalar(
            select(ActivityLog).where(ActivityLog.event_type == event_type)
        )

    assert stored_event is None
