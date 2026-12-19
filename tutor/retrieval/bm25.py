"""Task 2: keyword search, built from scratch.

Level 1: tokenize + overlap_score  -> "how many question words appear in this chunk?"
Level 2: BM25                      -> the three common-sense rules, as a formula
Level 3: BM25 with a fast matrix version + tuning k1 and b (see task2 Level 3)
"""
from __future__ import annotations

import math
import re
from collections import Counter

import numpy as np

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "of", "to", "in", "on", "for",
    "and", "or", "it", "this", "that", "with", "as", "by", "at", "from", "we", "you", "i",
    "how", "what", "why", "when", "which", "do", "does", "can", "if", "then", "so", "its",
    "there", "their", "these", "those", "will", "would", "should", "into", "than", "not", "but",
    "me", "my", "our", "us", "use", "using",
}


# ----------------------------------------------------------------------------
# Level 1
# ----------------------------------------------------------------------------
def tokenize(text: str) -> list[str]:
    """Turn text into a list of lowercase word tokens.

    - lowercase everything
    - a token is a run of letters/digits (regex [a-z0-9]+); everything else separates tokens
    - drop tokens that are in STOPWORDS
    tokenize("What is the Fenwick tree? O(log n)!") -> ["fenwick", "tree", "o", "log", "n"]
    """
    # TODO (Task 2, Level 1)
    # Hint: re.findall(r"[a-z0-9]+", text.lower()) gives you the words. Then filter out STOPWORDS.
    return [t for t in re.findall(r"[a-z0-9]+", text.lower()) if t not in STOPWORDS]

def overlap_score(query_tokens: list[str], doc_tokens: list[str]) -> int:
    """The simplest possible search score: how many DISTINCT query words appear in the doc."""
    # TODO (Task 2, Level 1)   Hint: Python sets.
    return len(set(query_tokens) & set(doc_tokens))


# ----------------------------------------------------------------------------
# Level 2
# ----------------------------------------------------------------------------
class BM25:
    """BM25 scoring over a list of tokenized documents.

    For a query q and a document d:
        score(q, d) = sum over each query token t of   idf(t) * tf_part(t, d)

        idf(t)      = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))       # rule 1: rare words matter more
        tf_part     = tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(d) / avgdl))
                      # rule 2: repeats help, but less and less  (controlled by k1)
                      # rule 3: long documents don't win just by being long (controlled by b)
    where
        N      = number of documents
        df(t)  = number of documents containing t at least once
        tf     = how many times t occurs in d
        avgdl  = average document length (in tokens)
    A query token that appears twice in the query counts twice.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b

    def fit(self, docs_tokens: list[list[str]]) -> "BM25":
        """Precompute everything that does not depend on the query."""
        # TODO (Task 2, Level 2) Compute and store on self:
        #   self.N         number of documents
        #   self.doc_lens  numpy array with the length (in tokens) of every document
        #   self.avgdl     average document length
        #   self.tfs       list of Counter objects, one per document (collections.Counter(tokens))
        #   self.df        dict: token -> number of documents containing it (count each doc once!)
        #   self.idf       dict: token -> self._idf(df)
        # then `return self` so you can write BM25().fit(docs).
        self.N = len(docs_tokens)
        self.doc_lens = np.array([len(d) for d in docs_tokens], dtype=float)
        self.avgdl = float(self.doc_lens.mean()) if self.N else 0.0
        self.tfs = [Counter(d) for d in docs_tokens]
        self.df = {}
        for tf in self.tfs:
            for t in tf:
                self.df[t] = self.df.get(t, 0) + 1
        self.idf = {t: self._idf(df) for t, df in self.df.items()}
        return self

    def _idf(self, df: int) -> float:
        # TODO (Task 2, Level 2): rule 1, the idf formula from the class docstring. Use math.log.
         return math.log(1 + (self.N - df + 0.5) / (df + 0.5))

    def score(self, query_tokens: list[str]) -> np.ndarray:
        """Return an array of length N with the BM25 score of every document."""
        # TODO (Task 2, Level 2)
        # scores = np.zeros(self.N)
        # for every token t in the query (skip tokens with no idf, they appear in no document):
        #     for every document i: add  idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len_i / avgdl))
        # Start with plain Python loops. Level 3 asks you to make it faster with numpy.
        scores = np.zeros(self.N)
        for t in query_tokens:
            if t not in self.idf:
                continue
            for i in range(self.N):
                tf = self.tfs[i].get(t, 0)
                if tf == 0:
                    continue
                norm = self.k1 * (1 - self.b + self.b * self.doc_lens[i] / self.avgdl)
                scores[i] += self.idf[t] * tf * (self.k1 + 1) / (tf + norm)
        return scores

    def top_k(self, query_tokens: list[str], k: int = 5) -> list[tuple[int, float]]:
        """Indices and scores of the k best documents, best first (ties: lower index first)."""
        # TODO (Task 2, Level 2)
        # Hint: scores = self.score(query_tokens); sort the indices by score, highest first;
        #       for equal scores the smaller index comes first.
        scores = self.score(query_tokens)
        order = np.argsort(-scores, kind="stable")[:k]
        return [(int(i), float(scores[i])) for i in order]


# ----------------------------------------------------------------------------
# Wrapper used by the rest of the project (given)
# ----------------------------------------------------------------------------
class BM25Retriever:
    name = "bm25"

    def __init__(self, chunks, k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.bm25 = BM25(k1, b).fit([tokenize(c.index_text()) for c in chunks])

    def search(self, query: str, k: int = 5):
        """Return [(chunk, score), ...] best first."""
        return [(self.chunks[i], s) for i, s in self.bm25.top_k(tokenize(query), k)]
