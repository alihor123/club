from functools import lru_cache

from sqlalchemy import Engine, create_engine

from club_platform.config import get_settings
from club_platform.db.base import Base


@lru_cache
def get_engine() -> Engine:
    return create_engine(get_settings().database_url, pool_pre_ping=True)
