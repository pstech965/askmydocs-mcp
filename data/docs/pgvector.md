# pgvector

pgvector is a Postgres extension that adds a vector column type and similarity search
operators. The operator <=> computes cosine distance, <-> computes Euclidean distance
and <#> computes negative inner product.

Two index types speed up nearest-neighbour search. HNSW builds a multi-layer graph and
gives excellent recall and speed, but uses more memory and takes longer to build.
IVFFlat clusters vectors into lists and builds faster but needs data in the table before
it is created.

The parameter hnsw.ef_search controls how many candidates are examined at query time.
Raising it improves recall at the cost of latency.
