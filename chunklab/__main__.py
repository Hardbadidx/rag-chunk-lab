"""Command line: search a folder of .txt/.md files with any configuration.

    python -m chunklab "How long is the warranty?" --docs my_docs/ --strategy sentence-pack-60 --title --retriever bm25
"""
import argparse
from pathlib import Path

from .chunkers import STRATEGIES, chunk_corpus
from .retrievers import RETRIEVERS, rank


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m chunklab", description="Chunk documents and retrieve the best chunks for a question.")
    ap.add_argument("question")
    ap.add_argument("--docs", required=True, help="folder with .txt or .md files")
    ap.add_argument("--strategy", default="sentence-pack-60", choices=list(STRATEGIES))
    ap.add_argument("--title", action="store_true", help="put each file's first line in front of every chunk")
    ap.add_argument("--retriever", default="bm25", choices=list(RETRIEVERS))
    ap.add_argument("-k", type=int, default=5)
    a = ap.parse_args(argv)
    files = sorted(p for p in Path(a.docs).rglob("*") if p.suffix.lower() in (".txt", ".md"))
    docs = [{"id": str(p), "text": p.read_text(encoding="utf-8", errors="replace")} for p in files]
    if not docs:
        ap.error(f"no .txt or .md files in {a.docs}")
    chunks = chunk_corpus(docs, a.strategy, a.title)
    scores = RETRIEVERS[a.retriever]([c.index_text for c in chunks]).scores(a.question)
    top = rank(scores, a.k)
    print(f"{len(docs)} files, {len(chunks)} chunks ({a.strategy}{' +title' if a.title else ''}, {a.retriever})\n")
    for n, i in enumerate(top, 1):
        c = chunks[i]
        print(f"#{n}  score {scores[i]:.3f}  {c.doc_id}  chars {c.start}-{c.end}\n{c.text}\n")
    if not top:
        print("No chunk shares a word with the question.")


if __name__ == "__main__":
    main()
