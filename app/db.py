
"""Connection pool for Neon PostgreSQL + pgvector."""

import atexit
import logging
from threading import Lock

from pgvector.psycopg import register_vector
from psycopg_pool import ConnectionPool

from .config import DATABASE_URL

logger = logging.getLogger(__name__)

_pool: ConnectionPool | None = None
_pool_lock = Lock()


def _configure(conn) -> None:
    """Register pgvector support on every new connection."""
    register_vector(conn)
    conn.commit()
    


def get_pool() -> ConnectionPool:
    """Create and return a shared PostgreSQL connection pool."""

    global _pool

    if _pool is not None:
        return _pool

    with _pool_lock:
        # Check again after acquiring the lock.
        if _pool is not None:
            return _pool

        if not DATABASE_URL:
            raise RuntimeError(
                "DATABASE_URL is not set. Check your .env file."
            )

        pool = ConnectionPool(
            conninfo=DATABASE_URL,
            min_size=1,
            max_size=5,
            max_idle=240,
            timeout=30,
            configure=_configure,
            check=ConnectionPool.check_connection,
            kwargs={
                "prepare_threshold": None,
                "connect_timeout": 15,
            },
            open=False,
        )

        try:
            pool.open(wait=True, timeout=30)
        except Exception:
            pool.close()
            logger.exception("Failed to initialize Neon connection pool")
            raise

        _pool = pool
        atexit.register(pool.close)

        logger.info("Neon PostgreSQL connection pool initialized.")

    return _pool


def close_pool() -> None:
    """Close the shared connection pool."""

    global pool

    with _pool_lock:
        if _pool is not None:
            _pool.close()
            _pool = None
            logger.info("Neon connection pool closed.")
