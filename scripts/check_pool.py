"""Day 2: verify the connection pool and pgvector registration."""
from app.db import get_pool

with get_pool().connection() as conn:
    print("documents:", conn.execute("SELECT count(*) FROM documents").fetchone()[0])
    print("chunks :", conn.execute("SELECT count(*) FROM chunks").fetchone()[0])
    print("pool OK")