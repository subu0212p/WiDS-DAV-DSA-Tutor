"""Task 3: meaning search with embeddings.

Level 1: cosine_similarity            -> how close are two lists of numbers?
Level 2: DenseRetriever.build/search  -> embed every chunk once, then find the closest to the question
Level 3: caching, other models, and combining with BM25 (reciprocal_rank_fusion)
"""
from __future__ import annotations

import hashlib
from pathlib import Path

import numpy as np


# ----------------------------------------------------------------------------
# Level 1
# ----------------------------------------------------------------------------
def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """cos(angle between a and b) = (a . b) / (|a| * |b|).  1 = same direction, 0 = unrelated.
    Return 0.0 if either vector is all zeros."""
    # TODO (Task 3, Level 1)   Hint: np.dot and np.linalg.norm
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if na == 0 or nb == 0:
        return 0.0
    return float(np.dot(a, b) / (na * nb))


def normalize_rows(matrix: np.ndarray) -> np.ndarray:
    """Divide every row by its length so each row has length 1 (rows of zeros stay zero).
    After this, cosine similarity is just a dot product."""
    # TODO (Task 3, Level 1)
    # Hint: np.linalg.norm(matrix, axis=1, keepdims=True) gives each row's length.
    #       Replace zero lengths by 1 before dividing (so you don't divide by zero).
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return matrix / norms


# ----------------------------------------------------------------------------
# The embedding model (given)
# ----------------------------------------------------------------------------
class SentenceTransformerEncoder:
    """Turns a list of texts into a (len(texts), dim) numpy array."""

    def __init__(self, model_name: str):
        from sentence_transformers import SentenceTransformer

        self.model_name = model_name
        self.model = SentenceTransformer(model_name)

    def encode(self, texts: list[str], batch_size: int = 64, show_progress: bool = False) -> np.ndarray:
        return np.asarray(self.model.encode(texts, batch_size=batch_size,
                                            show_progress_bar=show_progress, convert_to_numpy=True))


# ----------------------------------------------------------------------------
# Level 2
# ----------------------------------------------------------------------------
class DenseRetriever:
    name = "dense"

    def __init__(self, chunks, encoder, cache_dir: Path | None = None, query_prefix: str = ""):
        self.chunks = chunks
        self.encoder = encoder
        self.cache_dir = cache_dir
        self.query_prefix = query_prefix  # some models (e.g. bge, e5) want a prefix on queries
        self.matrix = self.build()

    def build(self) -> np.ndarray:
        """Embed the index_text() of every chunk and return the row-normalized matrix.
        (Level 3: load from / save to a cache file so we don't recompute every run.)"""
        # TODO (Task 3, Level 2)
        # texts = [c.index_text() for c in self.chunks]
        # embed them with self.encoder.encode(texts, show_progress=True) and normalize the rows.
        #
        # TODO (Task 3, Level 3): caching. Embedding 1000+ chunks takes a while on a laptop.
        # path = self._cache_path(); if it is not None and exists -> return np.load(path)
        # otherwise compute, then save with np.save(path, matrix) (create the folder first).
        path = self._cache_path()
        if path is not None and path.exists():
            return np.load(path)
        texts = [c.index_text() for c in self.chunks]
        matrix = normalize_rows(np.asarray(self.encoder.encode(texts, show_progress=True), dtype=float))
        if path is not None:
            path.parent.mkdir(parents=True, exist_ok=True)
            np.save(path, matrix)
        return matrix

    def _cache_path(self) -> Path | None:
        """A cache file name that changes whenever the model or the chunks change."""
        if self.cache_dir is None:
            return None
        h = hashlib.md5()
        h.update(getattr(self.encoder, "model_name", type(self.encoder).__name__).encode())
        for c in self.chunks:
            h.update(c.id.encode())
            h.update(c.index_text().encode())
        return Path(self.cache_dir) / f"{h.hexdigest()[:16]}.npy"

    def search(self, query: str, k: int = 5):
        """Return [(chunk, similarity), ...] for the k most similar chunks, best first."""
        # TODO (Task 3, Level 2)
        # 1. embed the query: self.encoder.encode([self.query_prefix + query])[0], then normalize it
        # 2. similarities = self.matrix @ q   (one number per chunk; works because rows are normalized)
        # 3. take the k highest (np.argsort(-sims)[:k] is fine; np.argpartition is faster)
        # 4. return [(self.chunks[i], float(sims[i])), ...] best first
        q = np.asarray(self.encoder.encode([self.query_prefix + query])[0], dtype=float)
        q = normalize_rows(q[None, :])[0]
        sims = self.matrix @ q
        order = np.argsort(-sims, kind="stable")[:k]
        return [(self.chunks[i], float(sims[i])) for i in order]


# ----------------------------------------------------------------------------
# Level 3: a first taste of hybrid search (Week 3 goes much further)
# ----------------------------------------------------------------------------
def reciprocal_rank_fusion(rankings: list[list[str]], k: int = 60) -> list[tuple[str, float]]:
    """Combine several ranked lists of chunk ids into one.

    Each list gives every id it contains a score of 1 / (k + rank), with rank starting at 1.
    An id's final score is the sum over all lists. Return (id, score) sorted best first
    (ties: the id that appeared first in the earliest list wins).
    """
    # TODO (Task 3, Level 3)
    # scores = {}; for each ranking, for rank, cid in enumerate(ranking, start=1): add 1/(k + rank)
    # Remember where each id was first seen so you can break ties as described.
    scores, first_seen = {}, {}
    for ranking in rankings:
        for rank, cid in enumerate(ranking, start=1):
            scores[cid] = scores.get(cid, 0.0) + 1 / (k + rank)
            first_seen.setdefault(cid, len(first_seen))
    return sorted(scores.items(), key=lambda item: (-item[1], first_seen[item[0]]))


class HybridRetriever:
    """BM25 + dense, merged with reciprocal rank fusion (given; uses your function)."""
    name = "hybrid"

    def __init__(self, bm25_retriever, dense_retriever, depth: int = 30):
        self.a, self.b, self.depth = bm25_retriever, dense_retriever, depth
        self.by_id = {c.id: c for c in bm25_retriever.chunks}

    def search(self, query: str, k: int = 5):
        ra = [c.id for c, _ in self.a.search(query, self.depth)]
        rb = [c.id for c, _ in self.b.search(query, self.depth)]
        return [(self.by_id[cid], s) for cid, s in reciprocal_rank_fusion([ra, rb])[:k]]
