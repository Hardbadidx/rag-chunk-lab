from chunklab.chunkers import Chunk
from chunklab.evaluate import bootstrap_ci, configs, is_hit, recommend, run_config, summarise

DOCS = [{"id": "a", "text": "Alpha guide\n\nWeight\nThe Alpha weighs 2 kg."},
        {"id": "b", "text": "Beta guide\n\nWeight\nThe Beta weighs 7 kg."}]
QS = [{"id": "q1", "doc_id": "b", "question": "How much does the Beta weigh?", "answer": "7 kg",
       "answer_start": DOCS[1]["text"].index("7 kg"), "answer_end": DOCS[1]["text"].index("7 kg") + 4,
       "context": "self-contained", "wording": "similar wording"}]


def test_hit_needs_right_document_and_full_answer_span():
    q = QS[0]
    s, e = q["answer_start"], q["answer_end"]
    assert is_hit(Chunk("b", s - 3, e, "", ""), q)
    assert not is_hit(Chunk("a", s - 3, e, "", ""), q)        # wrong document
    assert not is_hit(Chunk("b", s + 1, e + 5, "", ""), q)    # answer cut in half


def test_run_config_finds_answer():
    _, per_q = run_config(DOCS, QS, "paragraph", False, "bm25")
    assert per_q[0]["rank"] == 1 and per_q[0]["answerable"]


def test_summary_metrics():
    per_q = [{"rank": 1, "context_words": 10, "answerable": True}, {"rank": 4, "context_words": 30, "answerable": True},
             {"rank": None, "context_words": 20, "answerable": False}]
    s = summarise(per_q)
    assert s["recall@1"] == 1 / 3 and s["recall@3"] == 1 / 3 and s["recall@5"] == 2 / 3
    assert s["mrr"] == (1 + 0.25) / 3 and s["context_words"] == 20 and s["answer_split"] == 1


def test_selection_rule_respects_budget_and_ties():
    rs = [{"config": "big", "recall@5": 0.99, "mrr": 0.9, "context_words": 900},
          {"config": "b", "recall@5": 0.90, "mrr": 0.7, "context_words": 300},
          {"config": "a", "recall@5": 0.90, "mrr": 0.8, "context_words": 350}]
    assert recommend(rs) == "a"
    assert recommend([rs[0]]) is None


def test_bootstrap_interval_contains_estimate():
    lo, hi = bootstrap_ci([1, 2, None, 6, 1, 1, None, 3, 2, 1])
    assert lo <= 0.7 <= hi


def test_config_grid_size():
    assert len(list(configs())) == 9 * 2 * 2
