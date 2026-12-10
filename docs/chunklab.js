/* Browser port of chunklab (text.py, chunkers.py, retrievers.py).
   tests/test_js_parity.py checks that it gives the same chunks and rankings as Python. */
(function (root) {
  "use strict";
  const STOP = new Set(("a about above after again all also am an and any are as at be been before being below between both but by can could " +
    "did do does doing down during each few for from further had has have having he her here hers him his how i if in into " +
    "is it its itself just me more most my no nor not now of off on once only or other our ours out over own same she should " +
    "so some such than that the their theirs them then there these they this those through to too under until up very was " +
    "we were what when where which while who whom why will with would you your yours").split(" "));

  function stem(t) {
    if (t.length > 4 && t.endsWith("ies")) return t.slice(0, -3) + "y";
    if (t.length > 3 && t.endsWith("s") && !t.endsWith("ss")) return t.slice(0, -1);
    return t;
  }
  function tokenize(text) {
    const out = [], re = /[a-z0-9]+/g, low = text.toLowerCase();
    let m;
    while ((m = re.exec(low))) if (!STOP.has(m[0])) out.push(stem(m[0]));
    return out;
  }
  const isSpace = c => /\s/.test(c);
  function trimSpans(text, spans) {
    const out = [];
    for (let [s, e] of spans) {
      while (s < e && isSpace(text[s])) s++;
      while (e > s && isSpace(text[e - 1])) e--;
      if (e > s) out.push([s, e]);
    }
    return out;
  }
  function wordSpans(text) {
    const out = [], re = /\S+/g;
    let m;
    while ((m = re.exec(text))) out.push([m.index, m.index + m[0].length]);
    return out;
  }
  function sentenceSpans(text) {
    const spans = [], lineRe = /[^\n]+/g;
    let line;
    while ((line = lineRe.exec(text))) {
      const start = line.index, end = start + line[0].length, endRe = /[.!?]\s+/g;
      let cursor = start, m;
      while ((m = endRe.exec(line[0]))) {
        spans.push([cursor, start + m.index + 1]);
        cursor = start + m.index + m[0].length;
      }
      spans.push([cursor, end]);
    }
    return trimSpans(text, spans);
  }
  function paragraphSpans(text) {
    const spans = [], re = /\n[ \t]*\n/g;
    let cursor = 0, m;
    while ((m = re.exec(text))) { spans.push([cursor, m.index]); cursor = m.index + m[0].length; }
    spans.push([cursor, text.length]);
    return trimSpans(text, spans);
  }
  const nWords = s => (s.match(/\S+/g) || []).length;

  function fixed(text, size, overlap = 0) {
    const w = wordSpans(text), step = size - overlap, spans = [];
    for (let i = 0; i < w.length; i += step) {
      const win = w.slice(i, i + size);
      spans.push([win[0][0], win[win.length - 1][1]]);
      if (i + size >= w.length) break;
    }
    return spans;
  }
  function sentences(text, maxWords = 0, overlap = 0) {
    const s = sentenceSpans(text);
    if (maxWords <= 0) return s;
    const len = s.map(([a, b]) => nWords(text.slice(a, b))), spans = [];
    let i = 0, firstNew = 0;
    while (i < s.length) {
      let j = i, total = 0;
      while (j < s.length && (j <= firstNew || total + len[j] <= maxWords)) { total += len[j]; j++; }
      spans.push([s[i][0], s[j - 1][1]]);
      if (j >= s.length) break;
      i = Math.max(j - overlap, i + 1); firstNew = j;
    }
    return spans;
  }
  const STRATEGIES = {
    "fixed-50": t => fixed(t, 50), "fixed-100": t => fixed(t, 100), "fixed-200": t => fixed(t, 200),
    "overlap-100/50": t => fixed(t, 100, 50), "overlap-200/100": t => fixed(t, 200, 100),
    "sentence": t => sentences(t), "sentence-pack-60": t => sentences(t, 60), "sentence-pack-60+1": t => sentences(t, 60, 1),
    "paragraph": t => paragraphSpans(t),
  };
  function chunkDocument(docId, text, strategy, addTitle) {
    const title = text.split("\n", 1)[0].trim();
    return STRATEGIES[strategy](text).map(([s, e]) => {
      const body = text.slice(s, e);
      return { doc_id: docId, start: s, end: e, text: body,
               index_text: addTitle && !body.startsWith(title) ? title + "\n" + body : body };
    });
  }
  function chunkCorpus(docs, strategy, addTitle) {
    const out = [];
    for (const d of docs) out.push(...chunkDocument(d.id, d.text, strategy, addTitle));
    return out;
  }
  function counter(toks) { const m = new Map(); for (const t of toks) m.set(t, (m.get(t) || 0) + 1); return m; }

  class Tfidf {
    constructor(texts) {
      this.docs = texts.map(t => counter(tokenize(t)));
      const n = this.docs.length, df = new Map();
      for (const c of this.docs) for (const w of c.keys()) df.set(w, (df.get(w) || 0) + 1);
      this.idf = new Map();
      for (const [w, d] of df) this.idf.set(w, Math.log((1 + n) / (1 + d)) + 1);
      this.vecs = this.docs.map(c => this.vector(c));
    }
    vector(c) {
      const v = new Map();
      for (const [w, k] of c) if (this.idf.has(w)) v.set(w, (1 + Math.log(k)) * this.idf.get(w));
      let ss = 0; for (const x of v.values()) ss += x * x;
      const norm = Math.sqrt(ss), out = new Map();
      if (norm) for (const [w, x] of v) out.set(w, x / norm);
      return out;
    }
    scores(q) {
      const qv = this.vector(counter(tokenize(q)));
      return this.vecs.map(d => { let s = 0; for (const [w, x] of qv) s += x * (d.get(w) || 0); return s; });
    }
  }
  class BM25 {
    constructor(texts, k1 = 1.2, b = 0.75) {
      this.k1 = k1; this.b = b;
      this.docs = texts.map(t => counter(tokenize(t)));
      this.lens = this.docs.map(c => { let s = 0; for (const x of c.values()) s += x; return s; });
      const n = this.docs.length, df = new Map();
      this.avgdl = n ? this.lens.reduce((a, b) => a + b, 0) / n : 0;
      for (const c of this.docs) for (const w of c.keys()) df.set(w, (df.get(w) || 0) + 1);
      this.idf = new Map();
      for (const [w, d] of df) this.idf.set(w, Math.log(1 + (n - d + 0.5) / (d + 0.5)));
    }
    scores(q) {
      const terms = [...new Set(tokenize(q))];
      return this.docs.map((c, i) => {
        const norm = this.avgdl ? this.k1 * (1 - this.b + this.b * this.lens[i] / this.avgdl) : this.k1;
        let s = 0;
        for (const w of terms) { const tf = c.get(w) || 0; if (tf) s += this.idf.get(w) * tf * (this.k1 + 1) / (tf + norm); }
        return s;
      });
    }
  }
  function rank(scores, k) {
    const idx = [];
    scores.forEach((s, i) => { if (s > 0) idx.push(i); });
    idx.sort((a, b) => (scores[b] - scores[a]) || (a - b));
    return idx.slice(0, k);
  }
  const RETRIEVERS = { tfidf: Tfidf, bm25: BM25 };
  root.ChunkLab = { tokenize, sentenceSpans, paragraphSpans, wordSpans, chunkDocument, chunkCorpus, rank,
                    RETRIEVERS, STRATEGIES: Object.keys(STRATEGIES) };
  if (typeof module !== "undefined") module.exports = root.ChunkLab;
})(typeof window !== "undefined" ? window : globalThis);
