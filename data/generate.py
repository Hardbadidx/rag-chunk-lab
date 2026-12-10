"""Build the sample corpora and question sets.

    python data/generate.py            # dev set (template pool A)
    python data/generate.py --holdout  # held-out set (template pool B, written after the freeze)

Output: data/<split>_docs.jsonl and data/<split>_questions.jsonl. The same seed
always gives byte-identical files (checked by the tests).
"""
import argparse
import importlib
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

SPLITS = {"dev": ("pool_a", 20261210), "holdout": ("pool_b", 77001)}


def build(split: str):
    module, seed = SPLITS[split]
    pool = importlib.import_module(module)
    rng = random.Random(seed)
    docs, questions = [], []
    for doc, qs in pool.build(rng):
        docs.append(doc)
        questions.extend(qs)
    return docs, questions


def write(split: str, out_dir: Path = HERE):
    docs, questions = build(split)
    for name, rows in (("docs", docs), ("questions", questions)):
        path = out_dir / f"{split}_{name}.jsonl"
        path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    return docs, questions


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--holdout", action="store_true")
    args = ap.parse_args()
    split = "holdout" if args.holdout else "dev"
    d, q = write(split)
    words = sum(len(x["text"].split()) for x in d)
    print(f"{split}: {len(d)} documents, {words} words, {len(q)} questions")
