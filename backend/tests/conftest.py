import os
import uuid
import httpx
import pytest
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.core.rate_limiter import (
    certificate_verify_rate_limiter,
    community_post_rate_limiter,
    course_write_rate_limiter,
    custom_skill_rate_limiter,
    login_rate_limiter,
    matching_rate_limiter,
    messaging_rate_limiter,
    recovery_rate_limiter,
)
from app.db.models import Base
from app.db.repositories import PostgresDatabaseAdapter
from app.db.session import db_manager
from app.main import app


@pytest.fixture(autouse=True)
async def isolated_test_db(monkeypatch, tmp_path):
    """Provide an isolated real SQLAlchemy relational database (PostgreSQL when TEST_POSTGRES_URL is set, else async SQLite)."""
    pg_url = os.environ.get("TEST_POSTGRES_URL")
    if pg_url:
        engine = create_async_engine(pg_url, echo=False)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.drop_all)
            await conn.run_sync(Base.metadata.create_all)
    else:
        db_file = tmp_path / "test_skillswap.db"
        engine = create_async_engine(f"sqlite+aiosqlite:///{db_file}", echo=False)
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False,
        autoflush=False,
    )

    async def _mock_connect() -> None:
        db_manager.engine = engine
        db_manager.session_factory = session_factory
        db_manager.last_error = None

    async def _mock_close() -> None:
        db_manager.engine = None
        db_manager.session_factory = None
        db_manager.last_error = None

    monkeypatch.setattr("app.main.connect_to_postgres", _mock_connect)
    monkeypatch.setattr("app.main.close_postgres_connection", _mock_close)

    login_rate_limiter.reset()
    recovery_rate_limiter.reset()
    custom_skill_rate_limiter.reset()
    course_write_rate_limiter.reset()
    matching_rate_limiter.reset()
    community_post_rate_limiter.reset()
    messaging_rate_limiter.reset()
    certificate_verify_rate_limiter.reset()

    adapter = PostgresDatabaseAdapter()
    async with app.router.lifespan_context(app):
        yield adapter

    await engine.dispose()


@pytest.fixture
async def async_client():
    """Async HTTP client bound directly to the FastAPI ASGI app."""
    async with httpx.AsyncClient(
        transport=httpx.ASGITransport(app=app),
        base_url="http://testserver",
    ) as client:
        yield client
