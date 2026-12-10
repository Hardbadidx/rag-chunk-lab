"""Every recorded number must come out of the code again."""
import json
import re

from common import ROOT, load, rounded
from freeze import fingerprint

from chunklab.evaluate import evaluate_all, recommend


def strip(results):
    return rounded(json.loads(json.dumps(results)))


def test_frozen_code_is_unchanged():
    recorded = re.search(r"sha256: ([0-9a-f]{64})", (ROOT / "eval" / "FROZEN.txt").read_text()).group(1)
    assert fingerprint() == recorded


def test_dev_results_reproduce():
    rec = json.loads((ROOT / "eval" / "dev_results.json").read_text(encoding="utf-8"))
    docs, questions = load("dev")
    fresh = evaluate_all(docs, questions)
    for r in fresh:
        r.pop("ranks")
    old = [{k: v for k, v in r.items() if k not in ("ranks", "recall@5_ci95")} for r in rec["results"]]
    assert strip(fresh) == rounded(old)
    assert recommend(fresh) == rec["recommended"] == "sentence-pack-60 +title | bm25"


def test_holdout_first_run_reproduces():
    import run_holdout
    rec = json.loads(run_holdout.OUT.read_text(encoding="utf-8"))
    fresh = json.loads(json.dumps(run_holdout.compute()))
    assert run_holdout.strip(rec) == run_holdout.strip(fresh)
    assert rec["frozen_sha256"] == fingerprint()


def test_site_data_matches_results():
    import build_site_data
    assert (ROOT / "docs" / "site_data.js").read_text(encoding="utf-8") == build_site_data.render()
