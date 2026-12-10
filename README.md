# RAG Chunk Lab

Compares ways of cutting documents into chunks (fixed size, sentence, paragraph, overlap) and two search methods (TF-IDF, BM25) on documents where every answer's exact position is known, then recommends a configuration from the data.

[![CI](https://github.com/Hardbadidx/rag-chunk-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/Hardbadidx/rag-chunk-lab/actions/workflows/ci.yml)

**Live demo (try any configuration in your browser):** https://hardbadidx.github.io/rag-chunk-lab/

![RAG Chunk Lab: a question, the five chunks BM25 returns, and the one that contains the answer highlighted](docs/screenshot.png)

## The problem

A RAG (retrieval-augmented generation) system answers questions by first searching your documents for a few relevant pieces ("chunks") and pasting them into the prompt. If the right chunk is not found, the language model never sees the answer, however good the model is.

- In an experience report on three RAG systems, Barnett et al. (2024) list "missed the top ranked documents" as one of seven failure points, and note that chunks that are too small leave some questions unanswerable while long chunks add noise.
- Chroma's evaluation of chunking strategies found that the choice of strategy changed retrieval recall by up to 9%, and that a popular default (800-token chunks with 400 tokens of overlap) had the lowest efficiency of the settings tested (Smith & Troynikov, 2024).

So an LLM application engineer has to choose a chunker, a chunk size and a retriever, usually by guessing. This project turns the choice into a measurement: a small test bench with known answers, a fixed selection rule, and a held-out check of whether the choice still holds on new documents.

## What it does

1. **Cuts documents** with 9 strategies: fixed windows of 50, 100 and 200 words; overlapping windows (100 words every 50, 200 every 100); single sentences; sentences packed up to 60 words, with and without a one-sentence overlap; and paragraphs. Each can optionally put the document's title in front of every chunk.
2. **Searches the chunks** with TF-IDF (cosine similarity) or BM25 (Robertson & Zaragoza, 2009). Both are written from scratch in about 80 lines, with no packages.
3. **Checks every answer exactly.** Every chunk keeps its character positions in the source document. A chunk counts as a hit only if it comes from the right document and fully contains the answer's span, so no human or model has to judge relevance.
4. **Scores 36 configurations** (9 × title on/off × 2 retrievers) with recall@1, @3, @5, MRR, and how many words the top 5 chunks would add to a prompt.
5. **Recommends one** with a rule fixed in code before the held-out run: the highest recall@5 among configurations whose top 5 chunks average at most 400 words; ties go to higher MRR, then fewer words.

The browser demo (`docs/chunklab.js`) is a second implementation of the chunkers and retrievers; a test checks that it produces the same chunks, rankings and scores as the Python package.

## How to use it

Requires Python 3.10+. The package uses only the standard library.

```bash
git clone https://github.com/Hardbadidx/rag-chunk-lab
cd rag-chunk-lab
python -m chunklab "How long is the warranty?" --docs path/to/your_docs --strategy sentence-pack-60 --title --retriever bm25
```

```python
from chunklab import chunk_corpus, BM25Retriever, rank

docs = [{"id": "manual", "text": open("manual.txt", encoding="utf-8").read()}]
chunks = chunk_corpus(docs, "sentence-pack-60", add_title=True)
bm25 = BM25Retriever([c.index_text for c in chunks])
for i in rank(bm25.scores("How long is the warranty?"), 5):
    print(chunks[i].text)
```

Experiments and tests:

```bash
pip install -r requirements.txt
python -m pytest -q                       # 37 tests, no API key, no downloads
python data/generate.py                   # rebuild the dev documents and questions
python eval/run_dev.py                    # compare all 36 configurations on dev
python eval/run_holdout.py --verify       # reproduce the recorded held-out run
python eval/diagnostics.py                # breakdowns and the list of misses
```

## How accurate is it?

**Method.** The dev set is 70 invented documents (product sheets, staff handbooks and IT runbooks; 19,541 words) with 490 questions. I compared all configurations on it and then **froze** the code and the selection rule (SHA-256 in `eval/FROZEN.txt`). Only after that was the **held-out set** written from new templates: 55 documents in three new domains (course handbooks, travel insurance plans, town council FAQs; 8,000 words) with 405 questions, and new layouts the dev set never had (bullet lists, "label ..... value" lines, Q&A pairs, abbreviations like "e.g."). It was run **once** (`eval/holdout_first_run.json`).

**The recommended configuration: sentence-pack-60 + title, BM25**

| | Dev | Held-out (first and only run) |
|---|---|---|
| Recall@1 (answer in the first chunk) | 52.7% | 54.1% |
| Recall@3 | 82.0% | 97.8% |
| Recall@5 | **95.1%** (466/490) | **98.5%** (399/405) |
| 95% bootstrap interval for recall@5 | 93.1% to 96.9% | 97.3% to 99.5% |
| MRR | 0.692 | 0.738 |
| Words the top 5 chunks add to a prompt | 280 | 263 |

It held up, but it was **not** the best choice on the held-out set: it ranked 6th of the configurations inside the 400-word budget. `sentence-pack-60+1 + title, BM25` (the same with a one-sentence overlap) reached 100% (405/405) and found all 6 questions the recommended one missed. On dev the overlap version scored lower (91.6%), so the rule could not have picked it.

**Selected rows from all 36** (full table in the live demo and `eval/*.json`)

| Configuration | Dev R@5 | Dev MRR | Dev words (top 5) | Held-out R@5 | Held-out MRR | Held-out words |
|---|---|---|---|---|---|---|
| sentence-pack-60 + title, BM25 (recommended) | 95.1% | 0.692 | 280 | 98.5% | 0.738 | 263 |
| sentence-pack-60+1 + title, BM25 | 91.6% | 0.704 | 284 | 100.0% | 0.781 | 266 |
| fixed-100 + title, BM25 | 98.8% | 0.776 | 461 | 98.8% | 0.816 | 377 |
| overlap-200/100, BM25 | 98.6% | 0.952 | 922 | 100.0% | 0.998 | 678 |
| sentence-pack-60, BM25 (no title) | 59.0% | 0.419 | 268 | 39.8% | 0.349 | 257 |
| paragraph + title, BM25 | 78.6% | 0.610 | 167 | 92.1% | 0.663 | 126 |
| paragraph, BM25 (no title) | 43.7% | 0.257 | 133 | 11.6% | 0.055 | 98 |
| sentence, BM25 (no title) | 30.4% | 0.221 | 44 | 4.2% | 0.023 | 39 |

**What the numbers say**

- **Adding the document title to every chunk was the biggest single improvement.** Most answer sentences say "it", "the unit" or "the service" instead of the product or service name. Without the title, packed sentences found 59.0% (dev) and 39.8% (held-out) of answers; with it, 95.1% and 98.5%. Plain single sentences without the title found only 4.2% on held-out.
- **Big chunks score well because they hold most of a document.** 200-word windows reach 95.7% to 100% recall@5, but put 675 to 922 words into every prompt. On held-out, where documents average 145 words, a 200-word window is nearly the whole document.
- **BM25 ranked better than TF-IDF:** higher MRR in 17 of 18 pairs on dev and 13 of 18 on held-out (for example 0.692 vs 0.583 for the recommended chunker on dev).
- **Dev questions worded differently from the document were harder:** 91.0% (242/266) for the recommended setup, against 100% (224/224) when the wording was similar.

**Known misses of the recommended setup**

- Held-out (6 of 405), all in council FAQs: the **question line and its answer line ended up in different chunks**, e.g. "Q: How long does a renovation permit take?" at the end of one chunk and "A: Most applications are decided within 45 working days." at the start of the next. Questions about library opening hours and renovation permits were affected.
- Dev (24 of 490): 20 on product sheets, where many sections look alike ("weighs", "warranty", "launched") and the right document was found but the answer chunk ranked 6th to 10th or lower; for example "How loud is the Lumo X200 on its lowest setting?" Questions with different wording, such as "How much warning must I give before leaving Northgate Legal?" for a "notice period" sentence, also missed.

## Limitations

- **All documents are synthetic and short.** They were written from templates by the same author as the code, so the held-out set is new wording and layouts, not an independent benchmark. Held-out documents are about half as long as dev documents (145 vs 279 words on average), which made the held-out set easier for every large-chunk configuration, so higher held-out numbers do not mean the method got better.
- **Only lexical retrievers.** TF-IDF and BM25 match words. Embedding (semantic) search, hybrid search and rerankers would likely handle different wording better and may change which chunker wins.
- **Retrieval only, not answers.** It measures whether the answer reaches the prompt, not whether an LLM then answers correctly.
- **"Words in the top 5" is a rough cost measure.** Real systems count tokens and may retrieve a different number of chunks.
- **The selection rule's budget (400 words) is a judgement call.** A different budget would recommend a different configuration; the full table lets you apply your own.
- **The sentence splitter is deliberately simple** and splits after abbreviations such as "approx.".

## Project layout

```text
rag-chunk-lab/
├── chunklab/
│   ├── text.py          # tokenizer, sentence / paragraph / word spans     (frozen)
│   ├── chunkers.py      # 9 chunking strategies, optional title prefix     (frozen)
│   ├── retrievers.py    # TF-IDF and BM25 from scratch                     (frozen)
│   ├── evaluate.py      # hit check, recall@k, MRR, selection rule         (frozen)
│   └── __main__.py      # command line
├── data/
│   ├── builder.py       # assembles documents and records answer spans
│   ├── pool_a.py        # dev templates
│   ├── pool_b.py        # held-out templates, written after the freeze
│   ├── generate.py      # builds the .jsonl files
│   └── dev_*.jsonl, holdout_*.jsonl
├── eval/
│   ├── run_dev.py, run_holdout.py, diagnostics.py, freeze.py, build_site_data.py, common.py
│   ├── FROZEN.txt       # when the code was frozen + its SHA-256
│   └── dev_results.json, holdout_first_run.json, diagnostics.json
├── docs/                # browser version (chunklab.js), page data, screenshot
├── index.html           # live demo (GitHub Pages)
├── tests/               # 37 pytest tests, incl. Python/JavaScript parity and reproduction of every result file
└── .github/workflows/ci.yml
```

## How this was built

I designed and directed this project and built it with Claude (Anthropic's AI assistant) as a coding partner. Every number above comes from the code and data in this repository and can be reproduced with the tests.

Kshitij Gund · [LinkedIn](https://www.linkedin.com/in/kshitijgund22)

## References

Barnett, S., Kurniawan, S., Thudumu, S., Brannelly, Z., & Abdelrazek, M. (2024). *Seven failure points when engineering a retrieval augmented generation system* (arXiv:2401.05856). arXiv. https://doi.org/10.48550/arXiv.2401.05856

Robertson, S., & Zaragoza, H. (2009). The probabilistic relevance framework: BM25 and beyond. *Foundations and Trends in Information Retrieval, 3*(4), 333–389. https://doi.org/10.1561/1500000019

Smith, B., & Troynikov, A. (2024, July 3). *Evaluating chunking strategies for retrieval* [Technical report]. Chroma. https://research.trychroma.com/evaluating-chunking

## License

MIT, see [LICENSE](LICENSE).
