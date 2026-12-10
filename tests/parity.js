// Reads {docs, queries} on stdin; prints chunks and top-10 rankings for every configuration.
const CL = require("../docs/chunklab.js");
let input = "";
process.stdin.on("data", d => (input += d));
process.stdin.on("end", () => {
  const { docs, queries } = JSON.parse(input), out = {};
  for (const strategy of CL.STRATEGIES) for (const title of [false, true]) {
    const chunks = CL.chunkCorpus(docs, strategy, title);
    const entry = { spans: chunks.map(c => [c.doc_id, c.start, c.end]), ranks: {} };
    for (const r of Object.keys(CL.RETRIEVERS)) {
      const ret = new CL.RETRIEVERS[r](chunks.map(c => c.index_text));
      entry.ranks[r] = queries.map(q => { const s = ret.scores(q); return CL.rank(s, 10).map(i => [i, s[i]]); });
    }
    out[`${strategy}|${title}`] = entry;
  }
  process.stdout.write(JSON.stringify(out));
});
