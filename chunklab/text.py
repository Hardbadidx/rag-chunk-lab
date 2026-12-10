"""Text helpers shared by the chunkers and retrievers.

Everything here is deliberately simple and deterministic, so that the browser
version (docs/chunklab.js) can reproduce it exactly.
"""
import re

WORD_RE = re.compile(r"\S+")
LINE_RE = re.compile(r"[^\n]+")
SENT_END_RE = re.compile(r"[.!?]\s+")
PARA_RE = re.compile(r"\n[ \t]*\n")
TOKEN_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = frozenset("""
a about above after again all also am an and any are as at be been before being below between both but by can could
did do does doing down during each few for from further had has have having he her here hers him his how i if in into
is it its itself just me more most my no nor not now of off on once only or other our ours out over own same she should
so some such than that the their theirs them then there these they this those through to too under until up very was
we were what when where which while who whom why will with would you your yours
""".split())


def stem(tok: str) -> str:
    """A tiny plural stripper: 'policies' -> 'policy', 'filters' -> 'filter'."""
    if len(tok) > 4 and tok.endswith("ies"):
        return tok[:-3] + "y"
    if len(tok) > 3 and tok.endswith("s") and not tok.endswith("ss"):
        return tok[:-1]
    return tok


def tokenize(text: str) -> list[str]:
    """Lower-case, keep letters and digits, drop common words, strip plurals."""
    return [stem(t) for t in TOKEN_RE.findall(text.lower()) if t not in STOPWORDS]


def word_spans(text: str) -> list[tuple[int, int]]:
    """Character spans of every whitespace-separated word."""
    return [m.span() for m in WORD_RE.finditer(text)]


def sentence_spans(text: str) -> list[tuple[int, int]]:
    """Split on line breaks, and after . ! ? followed by whitespace.

    A heading on its own line becomes its own 'sentence'. Abbreviations such as
    'approx.' are split too: this is a known weakness, kept on purpose so the
    chunker behaves like the simple splitters many projects start with.
    """
    spans = []
    for line in LINE_RE.finditer(text):
        start, end = line.span()
        cursor = start
        for m in SENT_END_RE.finditer(text, start, end):
            spans.append((cursor, m.start() + 1))
            cursor = m.end()
        spans.append((cursor, end))
    out = []
    for s, e in spans:
        while s < e and text[s].isspace():
            s += 1
        while e > s and text[e - 1].isspace():
            e -= 1
        if e > s:
            out.append((s, e))
    return out


def paragraph_spans(text: str) -> list[tuple[int, int]]:
    """Blocks separated by a blank line (a heading line stays with its body)."""
    spans, cursor = [], 0
    for m in PARA_RE.finditer(text):
        spans.append((cursor, m.start()))
        cursor = m.end()
    spans.append((cursor, len(text)))
    out = []
    for s, e in spans:
        while s < e and text[s].isspace():
            s += 1
        while e > s and text[e - 1].isspace():
            e -= 1
        if e > s:
            out.append((s, e))
    return out
