import math

import pytest

from chunklab.retrievers import BM25Retriever, TfidfRetriever, rank

TEXTS = ["The X200 weighs 3 kg.", "The X300 weighs 5 kg and is quiet.", "Replace the filter every 6 months.", "Unrelated text."]


@pytest.mark.parametrize("cls", [TfidfRetriever, BM25Retriever])
def test_rare_matching_word_wins(cls):
    r = cls(TEXTS)
    assert rank(r.scores("How much does the X300 weigh?"), 2)[0] == 1
    assert rank(r.scores("filter replacement"), 1) == [2]


@pytest.mark.parametrize("cls", [TfidfRetriever, BM25Retriever])
def test_no_overlap_means_no_results(cls):
    assert rank(cls(TEXTS).scores("banana"), 5) == []
    assert rank(cls(TEXTS).scores(""), 5) == []


def test_tfidf_is_cosine_between_zero_and_one():
    r = TfidfRetriever(TEXTS)
    s = r.scores("The X200 weighs 3 kg.")
    assert s[0] == pytest.approx(1.0) and all(0 <= x <= 1 + 1e-12 for x in s)


def test_bm25_matches_hand_calculation():
    r = BM25Retriever(["apple banana", "apple apple cherry cherry"])
    n, df, avgdl = 2, 1, 3.0
    idf = math.log(1 + (n - df + 0.5) / (df + 0.5))
    norm = 1.2 * (1 - 0.75 + 0.75 * 4 / avgdl)
    assert r.scores("cherry")[1] == pytest.approx(idf * 2 * 2.2 / (2 + norm))
    assert r.scores("cherry")[0] == 0


def test_rank_breaks_ties_by_position():
    assert rank([1.0, 2.0, 2.0, 0.0, 1.0], 10) == [1, 2, 0, 4]
