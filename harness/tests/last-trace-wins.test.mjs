// Issue #1: TRACE-FORMAT.md and scorers/trace.py read_traces() take the last trace per itemId. Both judge adapters
// used to keep an earlier ok trace when a later one failed (without --floor-errored), so the judge graded one attempt
// while the scorer read another, and --strict didn't notice. Preflight only (--dry-run): no model call.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const HARNESS = fileURLToPath(new URL('..', import.meta.url));
const ok = { itemId: 'synthetic-1', runId: 'synthetic', answer: { text: '4' }, error: null };
const failed = { ...ok, answer: { text: '' }, error: { code: 'SYNTHETIC_FAILURE', message: 'later failure' } };

function preflight(adapter, rows, extra = [], outRows = []) {
  const dir = mkdtempSync(join(tmpdir(), 'last-trace-'));
  try {
    writeFileSync(join(dir, 'bench.json'), JSON.stringify({ questions: 'questions.jsonl', refs: 'refs.jsonl' }));
    writeFileSync(join(dir, 'questions.jsonl'), JSON.stringify({ id: 'synthetic-1', question: '2 + 2?', category: 'test', rubric: ['Addition'] }) + '\n');
    writeFileSync(join(dir, 'refs.jsonl'), JSON.stringify({ id: 'synthetic-1', ok: true, answer: '4' }) + '\n');
    writeFileSync(join(dir, 'traces.jsonl'), rows.map((r) => JSON.stringify(r)).join('\n') + '\n');
    if (outRows.length) writeFileSync(join(dir, 'out.jsonl'), outRows.map((r) => JSON.stringify(r)).join('\n') + '\n');
    return spawnSync(process.execPath, [join(HARNESS, adapter), '--bench', dir, '--traces', join(dir, 'traces.jsonl'),
      "--out", join(dir, "out.jsonl"), "--dry-run", ...(extra.includes("--no-strict") ? extra.filter((x) => x !== "--no-strict") : ["--strict", ...extra])], { encoding: 'utf8' });
  } finally { rmSync(dir, { recursive: true, force: true }); }
}

for (const adapter of ['judge.mjs', 'judge-codex.mjs']) {
  test(`${adapter}: a later failure replaces an earlier success (last trace wins)`, () => {
    assert.equal(preflight(adapter, [ok, failed]).status, 5, 'strict stops: the item\'s last trace errored');
    assert.equal(preflight(adapter, [failed]).status, 5);
  });
  test(`${adapter}: a later success still replaces an earlier failure, and --floor-errored keeps the failure`, () => {
    assert.equal(preflight(adapter, [failed, ok]).status, 0);
    assert.equal(preflight(adapter, [ok]).status, 0);
    assert.equal(preflight(adapter, [ok, failed], ['--floor-errored']).status, 0);
  });
}

// CodeRabbit: an --out judged under the old rule (earlier success kept) still holds ok rows for an item whose last trace
// now failed. Those rows aren't "planned" any more, so the provenance check skipped them and the scorer would pool them.
for (const adapter of ['judge.mjs', 'judge-codex.mjs']) {
  test(`${adapter}: ok rows already in --out for an item whose last trace failed stop the resume (exit 7)`, () => {
    const old = ['boarA', 'boarB'].map((order) => ({ queryId: 'synthetic-1', order, ok: true, mapped: {} }));
    // Without --strict (with it, the dropped item already stops the run with exit 5).
    assert.equal(preflight(adapter, [ok, failed], ['--no-strict'], old).status, 7);
    assert.equal(preflight(adapter, [ok, failed], ['--no-strict']).status, 0, 'no old rows: the item is dropped with a warning');
  });
}
