"""Shared helpers for the eval scripts."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from chunklab.evaluate import load_jsonl  # noqa: E402


def load(split: str):
    return load_jsonl(ROOT / "data" / f"{split}_docs.jsonl"), load_jsonl(ROOT / "data" / f"{split}_questions.jsonl")


def dump(obj, path: Path):
    path.write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def table(results, keys=("recall@1", "recall@3", "recall@5", "mrr", "context_words")):
    lines = [f"{'config':34s} " + " ".join(f"{k:>9s}" for k in keys)]
    for r in results:
        lines.append(f"{r['config']:34s} " + " ".join(
            f"{r[k]:9.1f}" if k == "context_words" else f"{r[k]:9.3f}" for k in keys))
    return "\n".join(lines)


def rounded(obj, nd: int = 10):
    """Round every float, so results compare equal across Python versions.

    Python 3.12 made sum() of floats more precise, so averages such as MRR can
    differ in the 16th digit between Python 3.10 and 3.13. Ten decimals is far
    beyond anything reported.
    """
    if isinstance(obj, float):
        return round(obj, nd)
    if isinstance(obj, dict):
        return {k: rounded(v, nd) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [rounded(v, nd) for v in obj]
    return obj
