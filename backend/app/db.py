import asyncpg

from app.config import settings

_pool: asyncpg.Pool | None = None


async def init_pool() -> None:
    """Initialize a shared asyncpg connection pool on app startup."""
    global _pool
    if not settings.database_url:
        return
    # statement_cache_size=0 is required for Supabase PgBouncer transaction pooler (port 6543)
    _pool = await asyncpg.create_pool(
        dsn=settings.database_url,
        min_size=1,
        max_size=10,
        statement_cache_size=0,
    )


async def close_pool() -> None:
    """Close the shared connection pool on app shutdown."""
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None


def get_pool() -> asyncpg.Pool | None:
    """Return the active connection pool, or None if database_url is not configured."""
    return _pool
