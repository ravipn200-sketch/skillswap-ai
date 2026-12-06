import logging
import ssl
from pathlib import Path
from typing import Any, AsyncGenerator, Dict, Optional
from urllib.parse import urlparse

from sqlalchemy import text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import get_settings

logger = logging.getLogger(__name__)


class PostgresDatabaseManager:
    """Manages SQLAlchemy 2.x AsyncEngine and AsyncSession factory."""

    engine: Optional[AsyncEngine] = None
    session_factory: Optional[async_sessionmaker[AsyncSession]] = None
    last_error: Optional[str] = None


db_manager = PostgresDatabaseManager()


def _build_engine_kwargs(url: str) -> Dict[str, Any]:
    settings = get_settings()
    if url.startswith("sqlite"):
        return {"echo": False, "future": True}

    connect_args: Dict[str, Any] = {"timeout": settings.DATABASE_POOL_TIMEOUT}
    parsed = urlparse(url)
    host = (parsed.hostname or "").lower()
    if settings.DATABASE_SSL and host not in ("localhost", "127.0.0.1", "postgres"):
        ca_cert_path = settings.resolved_ssl_ca_cert
        if ca_cert_path and Path(ca_cert_path).is_file():
            ssl_ctx = ssl.create_default_context(cafile=ca_cert_path)
        else:
            ssl_ctx = ssl.create_default_context()
        connect_args["ssl"] = ssl_ctx
    if "pooler" in host or parsed.port == 6543:
        # Disable asyncpg prepared statement cache for Supabase Shared Pooler / PgBouncer compatibility
        connect_args["statement_cache_size"] = 0

    return {
        "echo": False,
        "pool_pre_ping": False,
        "pool_recycle": 300,
        "pool_size": settings.DATABASE_POOL_SIZE,
        "max_overflow": settings.DATABASE_MAX_OVERFLOW,
        "pool_timeout": settings.DATABASE_POOL_TIMEOUT,
        "connect_args": connect_args,
    }


async def connect_to_postgres() -> None:
    """Initialize SQLAlchemy AsyncEngine and verify connectivity."""
    settings = get_settings()
    url = settings.async_database_url
    db_manager.last_error = None
    try:
        kwargs = _build_engine_kwargs(url)
        db_manager.engine = create_async_engine(url, **kwargs)
        db_manager.session_factory = async_sessionmaker(
            bind=db_manager.engine,
            class_=AsyncSession,
            expire_on_commit=False,
            autoflush=False,
        )
        async with db_manager.engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        logger.info("Connected to PostgreSQL database successfully.")
    except Exception as exc:
        db_manager.last_error = type(exc).__name__
        logger.warning(
            "PostgreSQL connection failed at startup (%s). Endpoints requiring persistence will return 503 until reachable.",
            type(exc).__name__,
        )


async def close_postgres_connection() -> None:
    """Dispose SQLAlchemy AsyncEngine cleanly on shutdown."""
    if db_manager.engine is not None:
        await db_manager.engine.dispose()
        db_manager.engine = None
        db_manager.session_factory = None
        db_manager.last_error = None
        logger.info("PostgreSQL engine disposed.")


async def ping_database() -> bool:
    """Execute lightweight SELECT 1 to verify PostgreSQL readiness."""
    if db_manager.engine is None:
        return False
    try:
        async with db_manager.engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        db_manager.last_error = None
        return True
    except Exception as exc:
        db_manager.last_error = type(exc).__name__
        return False


async def get_db_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding an async SQLAlchemy session with automatic commit/rollback."""
    if db_manager.session_factory is None:
        raise RuntimeError("Database session factory is not initialized.")
    async with db_manager.session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
