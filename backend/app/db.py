from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import settings


class Base(DeclarativeBase):
    """SQLAlchemy declarative base for ORM models."""


_engine: AsyncEngine | None = None
_session_maker: async_sessionmaker[AsyncSession] | None = None


def _to_async_pg_url(dsn: str) -> str:
    if dsn.startswith("postgresql+asyncpg://"):
        return dsn
    if dsn.startswith("postgresql://"):
        return dsn.replace("postgresql://", "postgresql+asyncpg://", 1)
    if dsn.startswith("postgres://"):
        return dsn.replace("postgres://", "postgresql+asyncpg://", 1)
    return dsn


async def init_pool() -> None:
    """Initialize SQLAlchemy async engine & connection pool once on app startup."""
    global _engine, _session_maker
    if not settings.database_url:
        return

    async_url = _to_async_pg_url(settings.database_url)
    # statement_cache_size=0 is required for Supabase PgBouncer transaction pooler (port 6543)
    _engine = create_async_engine(
        async_url,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
        connect_args={"statement_cache_size": 0},
    )
    import app.models.db_models  # noqa: F401

    async with _engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    _session_maker = async_sessionmaker(_engine, expire_on_commit=False)


async def close_pool() -> None:
    """Dispose the SQLAlchemy engine and all pooled connections on shutdown."""
    global _engine, _session_maker
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        _session_maker = None


def get_session_maker() -> async_sessionmaker[AsyncSession] | None:
    """Return the active async_sessionmaker, or None if database_url is not configured."""
    return _session_maker
