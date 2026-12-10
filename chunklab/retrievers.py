"""Two classic lexical retrievers, written from scratch (no packages needed).

TF-IDF: each chunk and the question become vectors of word weights; the score
is the cosine of the angle between them.
BM25: the standard ranking formula behind many search engines (Robertson &
Zaragoza, 2009). It rewards rare words, gives diminishing returns for repeated
words, and evens out the advantage of long chunks.
"""
import math
from collections import Counter

from .text import tokenize


class TfidfRetriever:
    name = "tfidf"

    def __init__(self, texts: list[str]):
        self.docs = [Counter(tokenize(t)) for t in texts]
        n = len(self.docs)
        df = Counter()
        for c in self.docs:
            df.update(c.keys())
        # smooth idf, as in scikit-learn: ln((1 + N) / (1 + df)) + 1
        self.idf = {w: math.log((1 + n) / (1 + d)) + 1 for w, d in df.items()}
        self.vecs = [self._vector(c) for c in self.docs]

    def _vector(self, counts: Counter) -> dict:
        vec = {w: (1 + math.log(c)) * self.idf[w] for w, c in counts.items() if w in self.idf}
        norm = math.sqrt(sum(v * v for v in vec.values()))
        return {w: v / norm for w, v in vec.items()} if norm else {}

    def scores(self, query: str) -> list[float]:
        q = self._vector(Counter(tokenize(query)))
        return [sum(v * d.get(w, 0.0) for w, v in q.items()) for d in self.vecs]


class BM25Retriever:
    name = "bm25"

    def __init__(self, texts: list[str], k1: float = 1.2, b: float = 0.75):
        self.k1, self.b = k1, b
        self.docs = [Counter(tokenize(t)) for t in texts]
        self.lens = [sum(c.values()) for c in self.docs]
        n = len(self.docs)
        self.avgdl = (sum(self.lens) / n) if n else 0.0
        df = Counter()
        for c in self.docs:
            df.update(c.keys())
        self.idf = {w: math.log(1 + (n - d + 0.5) / (d + 0.5)) for w, d in df.items()}

    def scores(self, query: str) -> list[float]:
        terms = list(dict.fromkeys(tokenize(query)))  # unique, in order
        out = []
        for c, dl in zip(self.docs, self.lens):
            s = 0.0
            norm = self.k1 * (1 - self.b + self.b * dl / self.avgdl) if self.avgdl else self.k1
            for w in terms:
                tf = c.get(w, 0)
                if tf:
                    s += self.idf[w] * tf * (self.k1 + 1) / (tf + norm)
            out.append(s)
        return out


RETRIEVERS = {"tfidf": TfidfRetriever, "bm25": BM25Retriever}


def rank(scores: list[float], k: int) -> list[int]:
    """Indices of the k best scores; ties go to the earlier chunk. Zero scores are never returned."""
    order = sorted((i for i, s in enumerate(scores) if s > 0), key=lambda i: (-scores[i], i))
    return order[:k]
