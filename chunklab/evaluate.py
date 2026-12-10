"""Score every chunking + retrieval configuration against questions with known answers.

A retrieved chunk is a HIT when it comes from the right document and its
character span fully covers the answer's span. No model or human judges
anything, so the numbers are exactly reproducible.
"""
import json
import math
import random
from pathlib import Path

from .chunkers import STRATEGIES, chunk_corpus
from .retrievers import RETRIEVERS, rank

KS = (1, 3, 5)
DEPTH = 10            # MRR looks at the top 10 chunks
CONTEXT_K = 5         # "words sent to the LLM" is measured for the top 5 chunks

SELECTION_RULE = {
    "metric": "recall@5",
    "max_context_words": 400,
    "tie_break": ["mrr", "fewer context words"],
    "text": "Pick the highest recall@5 among configurations whose top-5 chunks average at most "
            "400 words (a modest prompt budget). Ties: higher MRR, then fewer words.",
}


def configs():
    for strategy in STRATEGIES:
        for add_title in (False, True):
            for retriever in RETRIEVERS:
                yield strategy, add_title, retriever


def config_name(strategy: str, add_title: bool, retriever: str) -> str:
    return f"{strategy}{' +title' if add_title else ''} | {retriever}"


def is_hit(chunk, q) -> bool:
    return chunk.doc_id == q["doc_id"] and chunk.start <= q["answer_start"] and chunk.end >= q["answer_end"]


def run_config(docs, questions, strategy, add_title, retriever):
    chunks = chunk_corpus(docs, strategy, add_title)
    r = RETRIEVERS[retriever]([c.index_text for c in chunks])
    per_q = []
    for q in questions:
        top = rank(r.scores(q["question"]), DEPTH)
        first = next((i + 1 for i, ci in enumerate(top) if is_hit(chunks[ci], q)), None)
        ctx = sum(len(chunks[ci].index_text.split()) for ci in top[:CONTEXT_K])
        answer_exists = any(is_hit(c, q) for c in chunks if c.doc_id == q["doc_id"])
        per_q.append({"id": q["id"], "rank": first, "context_words": ctx, "answerable": answer_exists})
    return chunks, per_q


def summarise(per_q, n_chunks=None, avg_chunk_words=None):
    n = len(per_q)
    out = {"questions": n}
    for k in KS:
        hits = sum(1 for p in per_q if p["rank"] is not None and p["rank"] <= k)
        out[f"recall@{k}"] = hits / n if n else 0.0
        out[f"hits@{k}"] = hits
    out["mrr"] = sum(1 / p["rank"] for p in per_q if p["rank"]) / n if n else 0.0
    out["context_words"] = sum(p["context_words"] for p in per_q) / n if n else 0.0
    out["answer_split"] = sum(1 for p in per_q if not p["answerable"])
    if n_chunks is not None:
        out["chunks"] = n_chunks
        out["avg_chunk_words"] = avg_chunk_words
    return out


def evaluate_all(docs, questions):
    results = []
    for strategy, add_title, retriever in configs():
        chunks, per_q = run_config(docs, questions, strategy, add_title, retriever)
        avg = sum(c.words for c in chunks) / len(chunks)
        s = summarise(per_q, len(chunks), avg)
        s.update(config=config_name(strategy, add_title, retriever), strategy=strategy,
                 title=add_title, retriever=retriever)
        s["by_type"] = by_type(questions, per_q)
        s["ranks"] = {p["id"]: p["rank"] for p in per_q}
        results.append(s)
    return results


def by_type(questions, per_q):
    """Recall@5 split by the two automatically computed question properties."""
    groups = {}
    for q, p in zip(questions, per_q):
        for key in (q["context"], q["wording"]):
            g = groups.setdefault(key, [0, 0])
            g[1] += 1
            if p["rank"] is not None and p["rank"] <= 5:
                g[0] += 1
    return {k: {"hits": h, "n": n, "recall@5": h / n} for k, (h, n) in sorted(groups.items())}


def recommend(results, rule=SELECTION_RULE):
    ok = [r for r in results if r["context_words"] <= rule["max_context_words"]]
    ok.sort(key=lambda r: (-r["recall@5"], -r["mrr"], r["context_words"], r["config"]))
    return ok[0]["config"] if ok else None


def bootstrap_ci(ranks: list, k: int = 5, n_boot: int = 2000, seed: int = 0) -> tuple[float, float]:
    """95% bootstrap interval for recall@k, resampling questions."""
    rng = random.Random(seed)
    hits = [1 if (r is not None and r <= k) else 0 for r in ranks]
    n = len(hits)
    stats = sorted(sum(hits[rng.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    return stats[int(0.025 * n_boot)], stats[int(math.ceil(0.975 * n_boot)) - 1]


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in Path(path).read_text(encoding="utf-8").splitlines() if line.strip()]
