from typing import Optional

from app.db.repositories import PostgresDatabaseAdapter
from app.db.session import (
    close_postgres_connection,
    connect_to_postgres,
    db_manager,
    get_db_session,
    ping_database,
)

_adapter = PostgresDatabaseAdapter()


async def connect_to_mongo() -> None:
    """Backward-compatible lifecycle hook delegating to PostgreSQL."""
    await connect_to_postgres()


async def close_mongo_connection() -> None:
    """Backward-compatible lifecycle hook delegating to PostgreSQL."""
    await close_postgres_connection()


def get_database() -> Optional[PostgresDatabaseAdapter]:
    """Return the active PostgreSQL repository adapter when engine is initialized."""
    if db_manager.engine is None or db_manager.session_factory is None:
        return None
    return _adapter


__all__ = [
    "db_manager",
    "connect_to_postgres",
    "close_postgres_connection",
    "connect_to_mongo",
    "close_mongo_connection",
    "ping_database",
    "get_database",
    "get_db_session",
]
