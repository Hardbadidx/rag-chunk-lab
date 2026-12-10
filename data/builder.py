"""Small helper that assembles a document and records exactly where each answer is.

A sentence template may contain {V} once: that is the answer value. The
builder writes the document text and remembers the value's character span, so
a question's ground truth is a precise span rather than a fuzzy string match.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from chunklab.text import tokenize  # noqa: E402


class Fact:
    def __init__(self, sentence: str, value: str, question: str, mentions_entity: bool):
        self.sentence, self.value, self.question, self.mentions_entity = sentence, value, question, mentions_entity


class DocBuilder:
    def __init__(self, doc_id: str, title: str, entity: str, domain: str):
        self.id, self.title, self.entity, self.domain = doc_id, title, entity, domain
        self.parts = [title]
        self.pos = len(title)
        self.facts = []
        self._section_open = False

    def section(self, heading: str):
        self._add("\n\n" + heading)
        self._section_open = True

    def sentence(self, text: str):
        sep = "\n" if self._section_open else " "
        self._section_open = False
        self._add(sep + text)

    def fact(self, f: Fact):
        sep = "\n" if self._section_open else " "
        self._section_open = False
        before, after = f.sentence.split("{V}")
        start = self.pos + len(sep) + len(before)
        self._add(sep + before + f.value + after)
        self.facts.append({"question": f.question, "answer": f.value, "answer_start": start,
                           "answer_end": start + len(f.value), "answer_sentence": before + f.value + after,
                           "mentions_entity": f.mentions_entity})

    def raw(self, text: str):
        """Append text verbatim (used for lists and other formats)."""
        self._add(text)
        self._section_open = False

    def raw_fact(self, prefix: str, value: str, suffix: str, question: str, mentions_entity: bool):
        start = self.pos + len(prefix)
        self._add(prefix + value + suffix)
        self._section_open = False
        line = (prefix + value + suffix).strip()
        self.facts.append({"question": question, "answer": value, "answer_start": start,
                           "answer_end": start + len(value), "answer_sentence": line,
                           "mentions_entity": mentions_entity})

    def _add(self, s: str):
        self.parts.append(s)
        self.pos += len(s)

    def build(self) -> tuple[dict, list[dict]]:
        text = "".join(self.parts)
        ent = set(tokenize(self.entity))
        questions = []
        for n, f in enumerate(self.facts):
            assert text[f["answer_start"]:f["answer_end"]] == f["answer"], (self.id, f)
            sent_toks = set(tokenize(f["answer_sentence"]))
            q_toks = [t for t in tokenize(f["question"]) if t not in ent]
            overlap = sum(1 for t in q_toks if t in sent_toks) / len(q_toks) if q_toks else 0.0
            questions.append({
                "id": f"{self.id}-q{n + 1}", "doc_id": self.id, "domain": self.domain,
                "question": f["question"], "answer": f["answer"],
                "answer_start": f["answer_start"], "answer_end": f["answer_end"],
                # Two labels computed from the text, not chosen by hand:
                "context": "self-contained" if ent & sent_toks else "needs-context",
                "wording": "similar wording" if overlap >= 0.5 else "different wording",
                "word_overlap": round(overlap, 3),
            })
        return {"id": self.id, "title": self.title, "domain": self.domain, "text": text}, questions
