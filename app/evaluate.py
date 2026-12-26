"""Day 9: measure retrieval quality. python -m app.evaluate"""
import json

from .config import ROOT
from .search import hybrid_search, vector_search

def evaluate(fn, cases:list[dict], k:int =5) -> tuple[float, float]:
    hits, rr =0, 0.0
    for case in cases:
        sources = [r["source"] for r in fn(case["question"], k=k)]
        if case["expected_source"] in sources:
            hits += 1
            rr += 1.0 / (sources.index(case["expected_source"]) + 1)
    n = len(cases)
    return hits / n, rr / n

if __name__ == "__main__":
    cases = json.loads((ROOT / "data" / "eval.json").read_text())
    for name, fn in [("vector", vector_search), ("hybrid", hybrid_search)]:
        hit, mrr = evaluate(fn, cases)
        print(f"{name:7s} hit@5 = {hit:.2f} MRR = {mrr:.2f}")