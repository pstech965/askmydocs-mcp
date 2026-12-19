# """Day 1: verify the Neon connection and pgvector. """
import psycopg
from app.config import DATABASE_URL

if not DATABASE_URL:
    raise SystemExit("DATABASE_URL is empty. Copy .env.example to .env and fill it in.")

with psycopg.connect(DATABASE_URL, connect_timeout=30) as conn:
    print(conn.execute("SELECT version ()").fetchone()[0])
    conn.execute("CREATE EXTENSION IF NOT EXISTS vector")
    row = conn.execute(
        "SELECT extversion FROM pg_extension WHERE extname ='vector'"
    ).fetchone ()
    print("pgvector version:", row[0])
    print("OK -Neon connection works.")


    
    
    