"""Integration tests - they run against your real Neon database."""
import pytest 

from app.config import DATABASE_URL

pytestmark = pytest.mark.skipif(not DATABASE_URL, reason= "DATABASE_URL not set")

from app.db import get_pool
from app.ingest import ingest_text
from app.search import hybrid_search, vector_search

SOURCE = "pytest/tmp-doc.md"
TEXT = (
    "Zebrafish embryos are transparent, which makes them ideal for microscopy.\n\n"
    "The quokka is a small marsupial found on Rottnest Island."
)

@pytest.fixture(autouse= True)
def cleanup():
    yield
    with get_pool().connection() as conn:
        conn.execute("DELETE FROM documents WHERE source = %s", (SOURCE,))
        
def test_ingest_is_idempotent():
    assert ingest_text(SOURCE,TEXT)["status"] == "indexed"
    assert ingest_text(SOURCE,TEXT)["status"] == "unchanged"
    
    
def test_search_finds_the_document():
    ingest_text(SOURCE, TEXT)
    for fn in (vector_search, hybrid_search):
        hits = fn("small marsupial on an island", k=3, source=SOURCE)
        assert hits and hits[0]["source"] == SOURCE
        assert "quokka" in hits[0]["content"]
        
def test_source_filter_excludes_others():
    ingest_text(SOURCE, TEXT)
    assert hybrid_search("quokka", k=5, source="does-not-exist.md") == []
