"""Activity log shared module."""

from club_platform.modules.activity_log.service import record_event
from club_platform.modules.activity_log.purge import purge_old_activity_log

__all__ = ["purge_old_activity_log", "record_event"]
