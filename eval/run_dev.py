"""Compare every configuration on the DEV set and apply the selection rule.

    python eval/run_dev.py           # writes eval/dev_results.json
"""
from common import ROOT, dump, load, table

from chunklab.evaluate import SELECTION_RULE, bootstrap_ci, evaluate_all, recommend


def main():
    docs, questions = load("dev")
    results = evaluate_all(docs, questions)
    pick = recommend(results)
    for r in results:
        r["recall@5_ci95"] = bootstrap_ci(list(r["ranks"].values()))
    out = {"split": "dev", "documents": len(docs), "questions": len(questions),
           "selection_rule": SELECTION_RULE, "recommended": pick, "results": results}
    dump(out, ROOT / "eval" / "dev_results.json")
    print(table(sorted(results, key=lambda r: -r["recall@5"])))
    print("\nrecommended:", pick)


if __name__ == "__main__":
    main()
