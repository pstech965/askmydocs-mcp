"""Local embedding with fastembed (ONNX, no GPU, no API key)."""
from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding

from .config import EMBED_MODEL, MODEL_CACHE

@lru_cache(maxsize= 1)
def _model() -> TextEmbedding:
    return TextEmbedding(model_name=EMBED_MODEL, cache_dir= MODEL_CACHE)

def embed_documents(texts: list[str]) ->list[np.ndarray]:
    return[np.array(v, dtype=np.float32) for v in _model ().passage_embed(texts)]

def embed_query(text: str) -> np.ndarray:
    return np.array(next(iter(_model().query_embed([text]))), dtype=np.float32)