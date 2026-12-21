// Pack reader for writing bench questions. usage:
//   node pack.mjs search <pack.sqlite> "<fts query>" [n]   -> matching article titles
//   node pack.mjs text <pack.sqlite> "<title>" [chars]     -> the article's stored text
//   node pack.mjs has <pack.sqlite> "<title>" "<phrase>"... -> which phrases appear in the article (case-insensitive)
import { DatabaseSync } from "node:sqlite";
import { zstdDecompressSync } from "node:zlib";
const [cmd, file, a, ...rest] = process.argv.slice(2);
const db = new DatabaseSync(file, { readOnly: true });
const cache = new Map();
function text(row) {
  let b = cache.get(row.block_id);
  if (!b) { b = zstdDecompressSync(db.prepare("SELECT zdata FROM blocks WHERE id = ?").get(row.block_id).zdata); cache.set(row.block_id, b); }
  return b.subarray(row.off, row.off + row.len).toString("utf8");
}
const byTitle = (t) => db.prepare("SELECT * FROM articles WHERE title = ? COLLATE NOCASE").get(t);
if (cmd === "search") {
  const n = Number(rest[0] ?? 15);
  const rows = db.prepare("SELECT DISTINCT a.title, a.views FROM fts JOIN chunks c ON c.id = fts.rowid JOIN articles a ON a.id = c.article_id WHERE fts MATCH ? LIMIT ?").all(a, n);
  for (const r of rows) console.log(r.title);
} else if (cmd === "text") {
  const r = byTitle(a); if (!r) { console.log("NO ARTICLE"); process.exit(1); }
  console.log(text(r).slice(0, Number(rest[0] ?? 3000)));
} else if (cmd === "has") {
  const r = byTitle(a); if (!r) { console.log("NO ARTICLE"); process.exit(1); }
  const t = text(r).toLowerCase();
  for (const p of rest) console.log((t.includes(p.toLowerCase()) ? "yes " : "NO  ") + p);
}
