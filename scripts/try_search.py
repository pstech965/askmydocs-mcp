"""Days 5-6: try retrieval from the terminal,

    python -m scripts.try_search "your question"
    python -m scripts.try_search "your question" --mode hybrid
    
"""

import argparse

def main()-> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("query", nargs ="+")
    ap.add_argument("--mode", choices=["vector", "hybrid"], default="vector")
    ap.add_argument("-k", type=int, default=3)
    args = ap.parse_args()
    query = " ".join(args.query)
    
    if args.mode == "hybrid":
        from app.search import hybrid_search as fn
    else:
        from app.search import vector_search as fn
        
    for h in fn (query, k=args.k):
        preview = h["content"][:90].replace("\n", " ")
        print(f"{h['score']:.4f} {h['source']}#{h['chunk_index']}: {preview}...")
        
if __name__ == "__main__":
    main()