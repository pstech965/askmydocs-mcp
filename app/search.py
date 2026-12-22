"""Retrieval: purevector search and hybrid (vector +keyboard) search with RRF."""
from psycopg.rows import dict_row

from .db import get_pool
from .embeddings import embed_query

VECTOR_SQL = """
SELECT c.id, d.source, d.title, c.chunk_index, c.content,
(1 - (c.embedding <=> %(qvec)s)) ::float8 AS score
FROM chunks c
JOIN documents d ON d.id=c.document_id
WHERE (%(source)s ::text IS NULL OR d.source = %(source)s)
ORDER BY c.embedding <=> %(qvec)s
LIMIT %(k)s
"""

HYBRID_SQL = """
WITH semantic AS (
    SELECT
        c.id,
        ROW_NUMBER() OVER (
            ORDER BY c.embedding <=> %(qvec)s
        ) AS rank
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    WHERE (%(source)s::text IS NULL OR d.source = %(source)s)
    ORDER BY c.embedding <=> %(qvec)s
    LIMIT %(n)s
),
keyword AS (
    SELECT
        c.id,
        ROW_NUMBER() OVER (
            ORDER BY ts_rank_cd(c.tsv, q.query) DESC
        ) AS rank
    FROM chunks c
    JOIN documents d ON d.id = c.document_id
    CROSS JOIN websearch_to_tsquery('english', %(query)s) AS q(query)
    WHERE c.tsv @@ q.query
      AND (%(source)s::text IS NULL OR d.source = %(source)s)
    ORDER BY ts_rank_cd(c.tsv, q.query) DESC
    LIMIT %(n)s
),
fused AS (
    SELECT
        id,
        SUM(1.0 / (60 + rank)) AS score
    FROM (
        SELECT id, rank FROM semantic
        UNION ALL
        SELECT id, rank FROM keyword
    ) AS results
    GROUP BY id
)
SELECT
    c.id,
    d.source,
    d.title,
    c.chunk_index,
    c.content,
    f.score
FROM fused f
JOIN chunks c ON c.id = f.id
JOIN documents d ON d.id = c.document_id
ORDER BY f.score DESC
LIMIT %(k)s
"""

def _run(sql: str, params: dict) -> list[dict]:
    with get_pool().connection() as conn:
        with conn.cursor(row_factory=dict_row) as cur:
            cur.execute(sql, params)
            return cur.fetchall()
        
def vector_search(query: str, k: int = 5, source: str | None = None) -> list[dict]:
    return _run(VECTOR_SQL, {"qvec": embed_query(query), "k": k, "source": source})


def hybrid_search(query: str, k: int = 5, source: str | None = None,
        candidates: int = 30) -> list[dict]:
    return _run(HYBRID_SQL, {
        "qvec": embed_query(query), "query": query,
        "k": k, "n": candidates, "source": source,
    })


