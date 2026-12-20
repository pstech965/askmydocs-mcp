"""Dependency-free text chunker: paragraph -> sentences -> words, with overlap."""
import re 
def _split_long(paragraph: str, size: int) -> list[str]:
    sentences = re.split(r"(?<=[.!?])\s+", paragraph)
    out: list[str] = []
    cur = ""
    
    for s in sentences: 
        while len(s) > size:
            if cur:
                out.append(cur)
                cur = ""
            cut = s.rfind(" ", 0, size)
            if cut <= 0:
                cut = size
            out.append(s[:cut].strip())
            s = s[cut:].strip()
            
        if not cur:
            cur = s
        elif len(cur) + 1 + len(s) <= size:
            cur += "" + s
        else:
            out.append(cur)
            cur = s
    
    if cur:
        out.append(cur)
    return [o for o in out if o]

def split_text(text: str, chunk_size: int =800, overlap: int =120) -> list[str]:
    """Split text into chunks of roughly 'chunk_size'characters.
    
    Eacch chuunk starts with the tail of the previous one ('overlap' chars) so that
    facts can be nboundary are not lost. A chunk can therefore be up to
    chunk_size + overlap characters long.
    """
    text = text.replace("\r\n", "\n").replace("\r", "\n").strip()
    
    if not text:
        return []
    units: list[str] = []
    for p in re.split(r"\n\s*\n", text):
        p = p.strip()
        if not p:
            continue
        units.extend([p] if len(p) <= chunk_size else _split_long(p, chunk_size))
        
    chunks: list[str] = []
    cur = ""
    for u in units:
        if not cur:
            cur = u
        elif len(cur) + 2 + len(u) <= chunk_size:
            cur += "\n\n" + u
        else:
            chunks.append(cur)
            tail =cur[-overlap:] if overlap > 0 else ""
            if " " in tail:
                tail = tail[tail.index(" ") + 1:]
            cur =f"{tail}\n\n{u}" if tail else u
    if cur:
        chunks.append(cur)
    return chunks