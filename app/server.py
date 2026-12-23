"""MCP server exposing the Neon RAG knowledge base.
NEVER print() to stdout in stdio mode - stdout carries the MCP protocol.
Log to stderr only.
"""
import logging
import os 
import sys

from mcp.server.fastmcp import FastMCP

from .db import get_pool
from .ingest import ingest_text as _ingest_text
from .search import hybrid_search

logging.basicConfig(stream=sys.stderr, level=logging.INFO),
format="%(asctime)s %(levelname)s %(name)s:  %(message)s"

log= logging.getLogger("neon-rag")


#Set READ_ONLY=1 in production to hide the tools that change data.
READ_ONLY = os.getenv("READA_ONLY", "0") == "1"

mcp = FastMCP(
    "neon-rag",
    instructions=(
        "Knowledge base backed by Neon Postgres + pgvector. Call search_documents "
        "before answering questions about the user's documents, and cite results "
        "as [source#chunk]."
    ),
    host = os.getenv("HOST", "127.0.0.1"),
    port=int(os.getenv("PORT", "8000")),
)

def _format(hits: list[dict]) -> str:
    if not hits:
        return "No relevant chunks found."
    blocks = []
    
    for i, h in enumerate(hits, 1):
        blocks.append(
            f"[{i}] {h['source']} # {h['chunk_index']} (score {h['score'] :.4f})\n"
            f"{h['content']}"
        )
    return "\n\n---\n\n".join(blocks)

@mcp.tool()
def search_documents(query: str, top_k: int = 5, source: str | None = None) -> str:
    """Search the knowledge base (hybrid semantic + keyword search).
    
    Args:
    query: Natural-language question or keywords.
    top_k: Number of chunks to return (1-20).
    source: Optional. Restrict the search to one document (see list_documents).
    """
    top_k = max(1, min(int(top_k), 20))
    log.info("search_documents query=%r top_k=%d source=%r", query, top_k, source)
    return _format(hybrid_search(query, k=top_k, source=source))

@mcp.tool()
def list_documents() -> str:
    """List every indexed document with its number of chunks."""
    with get_pool().connection() as conn:
        rows = conn.execute(
            """SELECT d.source, d.title, COUNT(c.id)
            FROM documents d LEFT JOIN chunks c ON c.document_id = d.id
            GROUP BY d.id ORDER BY d.source"""
        ).fetchall()
    if not rows:
        return "The knowledge base is empty."
    return "\n".join(f"- {s} ({t}) - {n} chunks" for s, t, n in rows)

def add_document(source: str, text: str, title: str | None = None) -> str:
    """Add or update a text document in the knowledge base.
    Args:
        source: Unique name, e.g. 'notes/meeting-2026-01-05.md'.
        text: The full text content.
        title: Optional human-readable title.
    """
    res = _ingest_text(source, text, title=title)
    return f"{res['source']}: {res['status']} ({res['chunks']} chunks)"


def delete_document(source: str) -> str:
    """Delete a document (and all its chunks) by its source name."""
    with get_pool().connection() as conn:
        n = conn.execute("DELETE FROM documents WHERE source = %s", (source,)).rowcount
    return f"Deleted {source}" if n else f"No document named {source}"


if not READ_ONLY:
    mcp.tool()(add_document)
    mcp.tool()(delete_document)
    
    
@mcp.resource("rag://documents")
def documents_resource() -> str:
    """Index of all documents (readable by clients as a resource)."""
    return list_documents()


@mcp.prompt()
def answer_from_kb(question: str) -> str:
    """Prompt template: answer a question using only the knowledge base."""
    return (
        f"Use the search_documents tool to find evidence for this question, then "
        f"answer using only what you found. Cite sources as [source#chunk]. "
        f"If the evidence is missing, say so.\n\nQuestion: {question}"
    )
    
    
def main() -> None:
    transport = os.getenv("MCP_TRANSPORT", "stdio") # stdio | streamable-http
    log.info("Starting neon-rag MCP server (%s)", transport)
    mcp.run(transport=transport)
    
    
if __name__ == "__main__":
    main()
