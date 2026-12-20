"""Day 3: see how a file is chunked. python -m scripts.show_chunks data/docs/neon.md"""
import sys
from pathlib import Path

from app.chunking import split_text

text = Path(sys.argv[1]).read_text(encoding="utf-8")
for i, chunk in enumerate(split_text(text, chunk_size=300, overlap=50)):
    print(f"--- chunk {i} ({len(chunk)} chars) ---\n{chunk}\n")