""" connection pool for Neon (Postgres + pgvector)."""
import atexit

from pgvector.psycopg import register_vector
from psycopg_pool import ConnectionPool

from .config import DATABASE_URL   

_pool: ConnectionPool | None = None

def _configure(conn)->None:
    register_vector(conn)
    conn.commit()
    
def get_pool() -> ConnectionPool:
    global _pool
    if _pool is None:
        if not DATABASE_URL:
            raise RuntimeError("DATABASE_URL is not set (see .env.example)")
        _pool =ConnectionPool(
            conninfo=DATABASE_URL,
            min_size=1,
            max_size=5,
            max_idle=240,
            configure=_configure,
            check=ConnectionPool.check_connection,  #drop dead connections
            # prepare_threshold=None -> no server-side prepared statements,
            # which keeps us safe behind Neon's PgBouncer (-pooler) endpoint.
            kwargs={"prepare_threshold": None, "connect_timeout": 30},
            open=False,
        )
        
        _pool.open(wait=True, timeout=60)
        atexit.register(_pool.close)
    return _pool      
    