from typing import Any, Dict
import uuid
from fastapi import status
from sqlalchemy import text

from app.core.database import get_database, ping_database
from app.core.exceptions import AppException
from app.db.repositories import PostgresDatabaseAdapter, PostgresTableRepository
from app.db.session import db_manager


class DatabaseService:
    """Reusable async PostgreSQL access service built on SQLAlchemy 2.x."""

    @staticmethod
    def get_db() -> PostgresDatabaseAdapter:
        """Return the active PostgreSQL repository adapter or raise 503 if unavailable."""
        db = get_database()
        if db is None:
            raise AppException(
                message="Database connection is not initialized.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                error_code="DATABASE_UNAVAILABLE",
            )
        return db

    @classmethod
    def get_collection(cls, name: str) -> PostgresTableRepository:
        """Return a named PostgreSQL table repository."""
        return cls.get_db()[name]

    @staticmethod
    async def check_connection() -> bool:
        """Verify live PostgreSQL connectivity via SELECT 1."""
        return await ping_database()

    @classmethod
    async def run_crud_smoke_test(cls) -> Dict[str, Any]:
        """Execute a lightweight transactional SQL check."""
        if db_manager.session_factory is None:
            raise AppException(
                message="Database connection is not initialized.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                error_code="DATABASE_UNAVAILABLE",
            )
        async with db_manager.session_factory() as session:
            res = await session.execute(text("SELECT 1"))
            val = res.scalar()
        return {
            "test_id": str(uuid.uuid4()),
            "read_verified": val == 1,
        }
