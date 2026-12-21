#!/usr/bin/env node
// Opus + web reference answers for the NEW items of boar-bench v0.5 (set == "new").
// Same recipe as bench/v0.1/refs/gen_refs.mjs and the PT29 refs: reference.v1 system prompt (sha d5144343…),
// WebSearch + WebFetch, clean env (no API key), resumable; rate limit -> exit 3, second failure -> exit 4.
// usage: node gen_refs.mjs <questions.public.jsonl> <out.jsonl> [--lang en|pt] [--gap-ms 5000]
import { appendFileSync, existsSync, readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
const BB = "/home/adam/projects/boar-bench";
const { isRateLimited, logSpend, runClaude, sleep } = await import(`${BB}/scorers/vendor/eval-lib/claude-cli.mjs`);
const systemPrompt = readFileSync(`${BB}/prompts/reference.v1.md`, "utf8");
const PROMPT_SHA = "d51443438dfebcc7d2c3a0136340c70a68f495e1214c00a3a8c56bcdbc755972";
if (createHash("sha256").update(systemPrompt).digest("hex") !== PROMPT_SHA) { console.error("ABORT: reference.v1 sha mismatch"); process.exit(2); }
const [qPath, out] = process.argv.slice(2);
const a = process.argv.slice(2); const get = (k, d) => (a.includes(k) ? a[a.indexOf(k) + 1] : d);
const lang = get("--lang"); const gapMs = Number(get("--gap-ms", "5000"));
const qs = readFileSync(qPath, "utf8").trim().split("\n").map((l) => JSON.parse(l)).filter((q) => q.set === "new" && (!lang || q.lang === lang));
const rows = existsSync(out) ? readFileSync(out, "utf8").trim().split("\n").filter(Boolean).map((l) => JSON.parse(l)) : [];
const done = new Set(rows.filter((r) => r.ok).map((r) => r.id));
function split(text) {
  const m = text.match(/\n\**(Sources|Fontes):?\**\s*\n([\s\S]*)$/i);
  return { answer: (m ? text.slice(0, m.index) : text).trim(), sources: [...new Set(((m ? m[2] : text).match(/https?:\/\/[^\s)\]>"']+/g) ?? []))] };
}
console.log(`${qs.length} new items, ${qs.filter((q) => done.has(q.id)).length} done`);
let first = true;
for (const q of qs) {
  if (done.has(q.id)) continue;
  if (!first) await sleep(gapMs); first = false;
  let r;
  for (let attempt = 1; attempt <= 2; attempt++) {
    r = await runClaude({ prompt: q.question, systemPrompt, model: "opus", tools: ["WebSearch", "WebFetch"], timeoutMs: 300000 });
    logSpend(join(dirname(out), "spend.jsonl"), "v05-reference", r);
    if (r.ok && split(r.json?.result ?? "").answer) break;
    if (isRateLimited(r)) { console.error(`RATE LIMITED at ${q.id}`); process.exit(3); }
    if (attempt === 2) { console.error(`FAIL twice at ${q.id}: ${r.error}`); process.exit(4); }
    await sleep(60000);
  }
  const { answer, sources } = split(r.json.result);
  appendFileSync(out, JSON.stringify({ id: q.id, category: q.category, lang: q.lang, question: q.question, ok: true, answer, sources,
    rawResult: r.json.result, model: r.json?.modelUsage ? Object.keys(r.json.modelUsage)[0] : undefined, requestedModel: "opus",
    promptVersion: "reference.v1", promptSha256: PROMPT_SHA, generatedAt: new Date().toISOString() }) + "\n");
  console.log(`${q.id} ok ${(r.wallMs / 1000).toFixed(0)}s`);
}
console.log("DONE");
