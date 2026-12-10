"""Score the HELD-OUT set once with the frozen code and record the first run.

    python eval/run_holdout.py            # first run: writes eval/holdout_first_run.json (refuses to overwrite)
    python eval/run_holdout.py --verify   # re-run and check the result matches the recorded file exactly
"""
import json
import sys
from datetime import datetime, timezone

from common import ROOT, dump, load, rounded, table
from freeze import fingerprint

from chunklab.evaluate import bootstrap_ci, evaluate_all

OUT = ROOT / "eval" / "holdout_first_run.json"


def compute():
    docs, questions = load("holdout")
    dev = json.loads((ROOT / "eval" / "dev_results.json").read_text(encoding="utf-8"))
    results = evaluate_all(docs, questions)
    for r in results:
        r["recall@5_ci95"] = bootstrap_ci(list(r["ranks"].values()))
    pick = dev["recommended"]
    order = sorted(results, key=lambda r: (-r["recall@5"], -r["mrr"], r["context_words"], r["config"]))
    within = [r for r in order if r["context_words"] <= dev["selection_rule"]["max_context_words"]]
    return {
        "split": "holdout", "documents": len(docs), "questions": len(questions),
        "frozen_sha256": fingerprint(),
        "dev_recommended": pick,
        "dev_recommended_rank_overall": 1 + [r["config"] for r in order].index(pick),
        "dev_recommended_rank_within_budget": 1 + [r["config"] for r in within].index(pick),
        "best_within_budget_on_holdout": within[0]["config"] if within else None,
        "results": results,
    }


def strip(d):
    return rounded({k: v for k, v in d.items() if k != "recorded_at"})


def main():
    if "--verify" in sys.argv:
        recorded = json.loads(OUT.read_text(encoding="utf-8"))
        fresh = json.loads(json.dumps(compute()))
        assert strip(recorded) == strip(fresh), "held-out results differ from the recorded first run"
        print("OK: re-run matches", OUT.name)
        return
    if OUT.exists():
        sys.exit(f"{OUT.name} already exists: the held-out set is run once. Use --verify to reproduce it.")
    out = compute()
    out["recorded_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    dump(out, OUT)
    print(table(sorted(out["results"], key=lambda r: -r["recall@5"])))
    print({k: v for k, v in out.items() if k != "results"})


if __name__ == "__main__":
    main()
