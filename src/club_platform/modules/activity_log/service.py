from sqlalchemy.orm import Session

from club_platform.modules.activity_log.models.activity_log import ActivityLog


def record_event(
    session: Session,
    *,
    event_type: str,
    entity_type: str,
    entity_id: int,
    actor_id: int | None = None,
    details: str | None = None,
) -> ActivityLog:
    event = ActivityLog(
        event_type=event_type,
        actor_id=actor_id,
        entity_type=entity_type,
        entity_id=entity_id,
        details=details,
    )
    session.add(event)
    return event
