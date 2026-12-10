"""Four families of chunking strategies.

Every chunker returns character spans (start, end) into the document, so a
chunk can always be traced back to the exact text it came from. That is what
lets the evaluation check, without any judgement call, whether a retrieved
chunk contains the answer.
"""
from dataclasses import dataclass

from .text import paragraph_spans, sentence_spans, word_spans


@dataclass(frozen=True)
class Chunk:
    doc_id: str
    start: int
    end: int
    text: str        # the exact document text, doc[start:end]
    index_text: str  # what the retriever sees (text, optionally with the title in front)

    @property
    def words(self) -> int:
        return len(self.text.split())


def fixed(text: str, size: int, overlap: int = 0) -> list[tuple[int, int]]:
    """Windows of `size` words; each window starts `size - overlap` words after the last."""
    if not 0 <= overlap < size:
        raise ValueError("overlap must be between 0 and size - 1")
    words = word_spans(text)
    step, spans = size - overlap, []
    for i in range(0, len(words), step):
        window = words[i:i + size]
        spans.append((window[0][0], window[-1][1]))
        if i + size >= len(words):
            break
    return spans


def sentences(text: str, max_words: int = 0, overlap: int = 0) -> list[tuple[int, int]]:
    """Whole sentences, packed together until the next one would pass `max_words`.

    max_words=0 means one sentence per chunk. `overlap` repeats the last N
    sentences of a chunk at the start of the next one.
    """
    sents = sentence_spans(text)
    if max_words <= 0:
        return sents
    lengths = [len(text[s:e].split()) for s, e in sents]
    spans, i, first_new = [], 0, 0
    while i < len(sents):
        j, total = i, 0
        # always take every repeated sentence plus at least one new one
        while j < len(sents) and (j <= first_new or total + lengths[j] <= max_words):
            total += lengths[j]
            j += 1
        spans.append((sents[i][0], sents[j - 1][1]))
        if j >= len(sents):
            break
        i, first_new = max(j - overlap, i + 1), j
    return spans


def paragraphs(text: str) -> list[tuple[int, int]]:
    """One chunk per blank-line-separated block."""
    return paragraph_spans(text)


# name -> (function, keyword arguments). These are the strategies compared in eval/.
STRATEGIES = {
    "fixed-50": (fixed, {"size": 50}),
    "fixed-100": (fixed, {"size": 100}),
    "fixed-200": (fixed, {"size": 200}),
    "overlap-100/50": (fixed, {"size": 100, "overlap": 50}),
    "overlap-200/100": (fixed, {"size": 200, "overlap": 100}),
    "sentence": (sentences, {}),
    "sentence-pack-60": (sentences, {"max_words": 60}),
    "sentence-pack-60+1": (sentences, {"max_words": 60, "overlap": 1}),
    "paragraph": (paragraphs, {}),
}


def chunk_document(doc_id: str, text: str, strategy: str, add_title: bool = False) -> list[Chunk]:
    """Cut one document with a named strategy.

    add_title=True puts the document's first line (its title) in front of every
    chunk's index text, a cheap 'contextual header' trick. The answer check
    still uses only the real span, so the title cannot create a false hit.
    """
    fn, kwargs = STRATEGIES[strategy]
    title = text.split("\n", 1)[0].strip()
    chunks = []
    for s, e in fn(text, **kwargs):
        body = text[s:e]
        index_text = f"{title}\n{body}" if add_title and not body.startswith(title) else body
        chunks.append(Chunk(doc_id, s, e, body, index_text))
    return chunks


def chunk_corpus(docs: list[dict], strategy: str, add_title: bool = False) -> list[Chunk]:
    out = []
    for d in docs:
        out.extend(chunk_document(d["id"], d["text"], strategy, add_title))
    return out
