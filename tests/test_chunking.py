from app.chunking import split_text

def test_empty():
    assert split_text(" \n") == []
    
def test_short_text_is_one_chunk():
    assert split_text("Hello world!", 800, 100) == ["Hello world!"]
    
def test_chunks_respect_size_plus_overlap():
    text = "\n\n".join(f"Paragraph {i}." + "word" *60 for i in range(20))
    chunks = split_text(text, chunk_size=500, overlap= 80)
    assert len(chunks) > 3
    assert all(0 < len(c) <= 500 + 80 + 2 for c in chunks)
    
def test_overlap_carries_context():
    text = "\n\n".join(f"Sentence number {i} is here." + " pad" * 40 for i in range(10))
    chunks = split_text(text, chunk_size=300, overlap=60)
    for a, b in zip(chunks, chunks[1:]):
        assert b[:20].split()[0] in a # first word of next chunk is in previous


def test_giant_sentence_is_hard_split():
    chunks = split_text("x" * 5000, chunk_size=1000, overlap=0)
    assert len(chunks) == 5
