"""Post-hoc analysis of the recorded results (changes nothing that was frozen).

    python eval/diagnostics.py      # writes eval/diagnostics.json
"""
import json

from common import ROOT, dump, load

from chunklab.chunkers import STRATEGIES, chunk_corpus
from chunklab.retrievers import RETRIEVERS, rank


def by_domain(questions, ranks):
    out = {}
    for q in questions:
        g = out.setdefault(q["domain"], [0, 0])
        g[1] += 1
        r = ranks[q["id"]]
        g[0] += 1 if r is not None and r <= 5 else 0
    return {k: {"hits": h, "n": n} for k, (h, n) in sorted(out.items())}


def misses(docs, questions, config, ranks):
    strategy, rest = config.split(" | ")[0], config.split(" | ")[1]
    add_title = strategy.endswith(" +title")
    strategy = strategy.replace(" +title", "")
    chunks = chunk_corpus(docs, strategy, add_title)
    r = RETRIEVERS[rest]([c.index_text for c in chunks])
    titles = {d["id"]: d["title"] for d in docs}
    out = []
    for q in questions:
        rk = ranks[q["id"]]
        if rk is not None and rk <= 5:
            continue
        top = rank(r.scores(q["question"]), 1)
        got = chunks[top[0]] if top else None
        out.append({"id": q["id"], "question": q["question"], "answer": q["answer"], "rank": rk,
                    "context": q["context"], "wording": q["wording"],
                    "top_chunk_doc": titles[got.doc_id] if got else None,
                    "top_chunk": got.text if got else None})
    return out


def main():
    dev = json.loads((ROOT / "eval" / "dev_results.json").read_text(encoding="utf-8"))
    hold = json.loads((ROOT / "eval" / "holdout_first_run.json").read_text(encoding="utf-8"))
    pick = dev["recommended"]
    out = {"recommended": pick, "title_effect": {}, "by_domain": {}, "misses": {}}
    for split, res in (("dev", dev), ("holdout", hold)):
        docs, questions = load(split)
        idx = {r["config"]: r for r in res["results"]}
        for s in STRATEGIES:
            for ret in RETRIEVERS:
                row = out["title_effect"].setdefault(f"{s} | {ret}", {})
                row[split] = {"without": idx[f"{s} | {ret}"]["recall@5"], "with": idx[f"{s} +title | {ret}"]["recall@5"]}
        out["by_domain"][split] = {c: by_domain(questions, idx[c]["ranks"]) for c in
                                   (pick, "fixed-100 +title | bm25", "overlap-200/100 | bm25", "sentence-pack-60 | bm25")}
        out["misses"][split] = misses(docs, questions, pick, idx[pick]["ranks"])
        # paired comparison with the best in-budget configuration on this split
        within = sorted((r for r in res["results"] if r["context_words"] <= 400),
                        key=lambda r: (-r["recall@5"], -r["mrr"], r["context_words"]))
        best = within[0]
        a, b = idx[pick]["ranks"], best["ranks"]
        hit = lambda r: r is not None and r <= 5  # noqa: E731
        out.setdefault("vs_best_in_budget", {})[split] = {
            "best": best["config"], "only_recommended_hits": sum(hit(a[k]) and not hit(b[k]) for k in a),
            "only_best_hits": sum(hit(b[k]) and not hit(a[k]) for k in a)}
    dump(out, ROOT / "eval" / "diagnostics.json")
    print(json.dumps({k: v for k, v in out.items() if k not in ("misses",)}, indent=1)[:4000])
    for split in ("dev", "holdout"):
        print(split, "misses:", len(out["misses"][split]))
        for m in out["misses"][split][:40]:
            print("  ", m["question"], "->", m["answer"], "| rank", m["rank"], "| top:", m["top_chunk_doc"], "::", (m["top_chunk"] or "")[:90].replace("\n", " / "))


if __name__ == "__main__":
    main()
