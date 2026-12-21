"""Ingest files into Neon: python -m app.ingest data/docs"""

import argparse
import hashlib
import logging
from pathlib import Path

from psycopg.types.json import Jsonb
from pypdf import PdfReader

from .chunking import split_text
from .config import CHUNK_OVERLAP, CHUNK_SIZE
from .db import get_pool
from .embeddings import embed_documents

log = logging.getLogger("ingest")
SUPPORTED = {".md", ".txt", ".pdf"}


def read_file(path: Path) -> str:
    """Read a file and return its text content."""
    if path.suffix == ".pdf":
        reader = PdfReader(path)
        return "\n\n".join(page.extract_text() or "" for page in reader.pages)
    return path.read_text(encoding="utf-8", errors="ignore")


def ingest_text(
    source: str, text: str, title: str | None = None, metadata: dict | None = None
) -> dict:
    """Ingest text into Neon. Insert or update one document. Skips work if the content is unchanged."""
    content_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
    pool = get_pool()

    with pool.connection() as conn:
        row = conn.execute(
            "SELECT content_hash FROM documents WHERE source = %s", (source,)
        ).fetchone()
    if row and row[0] == content_hash:
        return {"source": source, "status": "unchanged", "chunks": 0}

    chunks = split_text(text, CHUNK_SIZE, CHUNK_OVERLAP)
    if not chunks:
        return {"source": source, "status": "empty", "chunks": 0}

    vectors = embed_documents(chunks)  # slow part: do it outside the DB txn

    with pool.connection() as conn:  # one transaction, commits on exit
        doc_id = conn.execute(
            """INSERT INTO documents (source, title, content_hash, metadata)
               VALUES (%s, %s, %s, %s)
               ON CONFLICT (source) DO UPDATE
                 SET title = EXCLUDED.title,
                    content_hash = EXCLUDED.content_hash,
                    metadata = EXCLUDED.metadata
                RETURNING id""",
            (source, title or source, content_hash, Jsonb(metadata or {})),
        ).fetchone()[0]
        
        conn.execute("DELETE FROM chunks WHERE document_id = %s", (doc_id,))
        with conn.cursor() as cur:
            cur.executemany(
                """INSERT INTO chunks (document_id, chunk_index, content, embedding)
                   VALUES (%s, %s, %s, %s)""",
                ((doc_id, i, c, v) for i, (c, v) in enumerate(zip(chunks, vectors))),
                
            )
        return {"source": source, "status": "indexed", "chunks": len(chunks)} 


def ingest_path(root:Path) -> list[dict]:
    root = root.resolve()
    files =[root] if root.is_file() else sorted(
        p for p in root.rglob("*") if p.suffix.lower() in SUPPORTED
    )
    base = root.parent if root.is_file() else root
    results = []
    for f in files:
        source =f.relative_to(base).as_posix()
        res = ingest_text(source, read_file(f), title=f.stem)
        results.append(res)
    return results

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    ap = argparse.ArgumentParser(description="Ingest files into Neon.")
    ap.add_argument("path", type=Path, help="File or directory to ingest(.md .txt .pdf)")
    results = ingest_path(ap.parse_args().path)
    print(f"Done: {sum(r['chunks'] for r in results)} chunks from {len(results)} files.")
    