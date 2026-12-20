"""Day 2: create tables and indexes (safe to run many times)."""
import psycopg
from app.config import DATABASE_URL, EMBED_DIM, ROOT
def main() -> None:
    sql = (ROOT / "sql" / "schema.sql").read_text()
    sql = sql.replace("{{EMBED_DIM}}", str(EMBED_DIM))
    with psycopg.connect(DATABASE_URL, autocommit=True, connect_timeout=30) as conn:
        conn.execute(sql)
        rows = conn.execute(
            "SELECT tablename FROM pg_tables WHERE schemaname = 'public' ORDER BY 1"
        ).fetchall()
        print("Schema ready. Tables:", [r[0] for r in rows])
        
        
if __name__ == "__main__":
 main()