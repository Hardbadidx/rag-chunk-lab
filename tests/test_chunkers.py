import pytest

from chunklab.chunkers import STRATEGIES, chunk_document, fixed, paragraphs, sentences
from chunklab.text import paragraph_spans, sentence_spans, stem, tokenize

DOC = "Kettle K100: product sheet\n\nOverview\nIt boils fast. It is quiet!\n\nWarranty\nThe K100 has a 2-year warranty. Keep the receipt."


def texts(text, spans):
    return [text[s:e] for s, e in spans]


def test_tokenize_drops_stopwords_and_plurals():
    assert tokenize("How many Filters does the X200 use?") == ["many", "filter", "x200", "use"]
    assert stem("policies") == "policy" and stem("glass") == "glass" and stem("bus") == "bus"


def test_sentences_split_on_punctuation_and_lines():
    assert texts(DOC, sentence_spans(DOC)) == [
        "Kettle K100: product sheet", "Overview", "It boils fast.", "It is quiet!", "Warranty",
        "The K100 has a 2-year warranty.", "Keep the receipt."]


def test_paragraphs_keep_heading_with_body():
    assert texts(DOC, paragraph_spans(DOC)) == [
        "Kettle K100: product sheet", "Overview\nIt boils fast. It is quiet!",
        "Warranty\nThe K100 has a 2-year warranty. Keep the receipt."]
    assert paragraphs(DOC) == paragraph_spans(DOC)


def test_fixed_windows_and_overlap():
    text = " ".join(f"w{i}" for i in range(10))
    assert texts(text, fixed(text, 4)) == ["w0 w1 w2 w3", "w4 w5 w6 w7", "w8 w9"]
    assert texts(text, fixed(text, 4, 2)) == ["w0 w1 w2 w3", "w2 w3 w4 w5", "w4 w5 w6 w7", "w6 w7 w8 w9"]
    with pytest.raises(ValueError):
        fixed(text, 4, 4)


def test_sentence_packing_respects_budget_and_overlap():
    text = "One two three. Four five. Six seven eight nine. Ten."
    assert texts(text, sentences(text, max_words=5)) == ["One two three. Four five.", "Six seven eight nine. Ten."]
    assert texts(text, sentences(text, max_words=5, overlap=1)) == [
        "One two three. Four five.", "Four five. Six seven eight nine.", "Six seven eight nine. Ten."]
    # without overlap, the same text gives two chunks; overlap never yields a chunk of only repeated text
    # a sentence longer than the budget is kept whole rather than cut
    assert texts(text, sentences(text, max_words=2))[0] == "One two three."


@pytest.mark.parametrize("strategy", list(STRATEGIES))
def test_every_chunk_is_an_exact_slice_and_covers_all_words(strategy):
    chunks = chunk_document("d", DOC, strategy)
    for c in chunks:
        assert DOC[c.start:c.end] == c.text
    covered = set()
    for c in chunks:
        covered.update(range(c.start, c.end))
    assert all(i in covered for i, ch in enumerate(DOC) if not ch.isspace())


def test_title_prefix_only_changes_index_text():
    plain = chunk_document("d", DOC, "sentence")
    titled = chunk_document("d", DOC, "sentence", add_title=True)
    assert [(c.start, c.end, c.text) for c in plain] == [(c.start, c.end, c.text) for c in titled]
    assert titled[2].index_text == "Kettle K100: product sheet\nIt boils fast."
    assert titled[0].index_text == titled[0].text  # the title chunk is not doubled
