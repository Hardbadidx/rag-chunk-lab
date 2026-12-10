"""Write docs/site_data.js for the live demo from the recorded result files.

    python eval/build_site_data.py
"""
import json

from common import ROOT, load

KEEP = ("config", "strategy", "title", "retriever", "recall@1", "recall@3", "recall@5", "mrr", "context_words",
        "hits@5", "questions", "chunks", "avg_chunk_words", "answer_split", "by_type", "recall@5_ci95")


def render() -> str:
    dev = json.loads((ROOT / "eval" / "dev_results.json").read_text(encoding="utf-8"))
    hold = json.loads((ROOT / "eval" / "holdout_first_run.json").read_text(encoding="utf-8"))
    diag = json.loads((ROOT / "eval" / "diagnostics.json").read_text(encoding="utf-8"))
    frozen = (ROOT / "eval" / "FROZEN.txt").read_text(encoding="utf-8")
    corpora = {}
    for split in ("dev", "holdout"):
        docs, qs = load(split)
        corpora[split] = {"docs": [{"id": d["id"], "title": d["title"], "domain": d["domain"], "text": d["text"]} for d in docs],
                          "questions": [{k: q[k] for k in ("id", "doc_id", "question", "answer", "answer_start", "answer_end",
                                                           "context", "wording")} for q in qs]}
    data = {
        "recommended": dev["recommended"], "rule": dev["selection_rule"]["text"],
        "sha": hold["frozen_sha256"], "recorded": hold["recorded_at"],
        "holdout_rank_in_budget": hold["dev_recommended_rank_within_budget"],
        "best_in_budget_holdout": hold["best_within_budget_on_holdout"],
        "results": {s: [{k: r[k] for k in KEEP} for r in res["results"]] for s, res in (("dev", dev), ("holdout", hold))},
        "title_effect": diag["title_effect"], "misses": diag["misses"], "corpora": corpora,
        "frozen_line": frozen.splitlines()[0],
    }
    return "window.DATA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    (ROOT / "docs" / "site_data.js").write_text(render(), encoding="utf-8")
    print("wrote docs/site_data.js", len(render()) // 1024, "KB")
