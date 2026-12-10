"""The browser demo must cut and rank exactly like the Python package."""
import json
import shutil
import subprocess
from pathlib import Path

import pytest

from chunklab.chunkers import STRATEGIES, chunk_corpus
from chunklab.retrievers import RETRIEVERS, rank
from common import load

EXTRA_DOCS = [
    {"id": "x1", "text": "Title only"},
    {"id": "x2", "text": "Odd   spacing.  Two\tspaces!\n\n\n  Lead space? yes\n\nEnd"},
    {"id": "x3", "text": "Café policy: naïve users approx. 3 min. wait. Ünïcode words here.\nLine two"},
]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js not installed")
def test_python_and_javascript_agree():
    docs, questions = load("dev")
    docs = docs[:25] + EXTRA_DOCS
    queries = [q["question"] for q in questions[:60]] + ["", "the of and", "café", "X200 weight?"]
    run = subprocess.run(["node", str(Path(__file__).with_name("parity.js"))],
                         input=json.dumps({"docs": docs, "queries": queries}).encode(), capture_output=True, check=True)
    js = json.loads(run.stdout)
    for strategy in STRATEGIES:
        for title in (False, True):
            entry = js[f"{strategy}|{'true' if title else 'false'}"]
            chunks = chunk_corpus(docs, strategy, title)
            assert [[c.doc_id, c.start, c.end] for c in chunks] == entry["spans"], strategy
            for name, cls in RETRIEVERS.items():
                r = cls([c.index_text for c in chunks])
                for q, js_top in zip(queries, entry["ranks"][name], strict=True):
                    s = r.scores(q)
                    py_top = rank(s, 10)
                    assert py_top == [i for i, _ in js_top], (strategy, title, name, q)
                    for i, js_score in js_top:
                        assert s[i] == pytest.approx(js_score, rel=1e-12, abs=1e-12)
