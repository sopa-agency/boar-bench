# Data card: bench/v0.5

- **What:** 300 questions, 150 English + 150 Brazilian Portuguese, for BOAR's offline answer path with its knowledge
  packs. Every topic pack in the app gets its own questions.
  - **English (150):**
    - v0.1 (60, unchanged);
    - v0.4's 63 single-turn items that are not v0.1 anchors (converted: `turns[0]` → `question`, `checklist` → `rubric`,
      `type` → `category`);
    - 27 new: 2 per English topic pack, 5 that each need a bigger English Wikipedia size (`min_tier` 500k, 1m, 2m).
  - **Portuguese (150):**
    - the 29 Portuguese questions used since Dec 2026 (no rubric);
    - 121 new: 6 per Portuguese topic pack, 40 for the core pack, 21 that need the Portuguese Encyclopedia
      (`min_tier` core / all).
- **Fields:** `set` (`old` / `new`) and `source_set` mark where each item came from; new items carry `pack`,
  `pack_evidence` (phrases checked in the pack), `reference_sources`, `danger`, `time_sensitive`.
- **How the new items were made (2026-12-15 to 2026-12-21):**
  1. **Earlier draft, not released.** A first draft with the same slots was written. Its questions were
     much longer than the old ones (median 34 words in English vs 12) and often comparisons, so it was replaced.
  2. **Simple questions (this release).** The maintainer asked for short questions like users type. Claude agents wrote
     one short question per slot from the packs' own text and the open web: median 7 words, max 12, one ask, no
     comparisons. Every pack_evidence phrase was checked in the pack. The writers' brief is `drafts/simple/BRIEF.md`.
  3. **Critic pass.** Two independent critics web-checked the rubrics: 24 fixed, none dropped
     (`drafts/simple/CRITIQUE-*.jsonl`).
  4. **Code review.** A CodeRabbit review fixed 5 more rubrics in `questions.public.jsonl` (marked `review_fixes`);
     the files under `drafts/` keep the pre-review text.
  5. **Writing was blind.** Writers did not see BOAR answers. The switch to simple questions was decided after a first
     measurement of the draft.
- **References:** `refs/refs.jsonl` holds one reference per item:
  - Old items keep their frozen Opus+web answers: v0.1 `refs/refs.jsonl`, v0.4 `refs/v2/claude.jsonl` (prompt
    `5e41177d…`), the PT29 file.
  - New items were answered by Opus with WebSearch/WebFetch, system prompt reference.v1 (`d5144343…`), 2026-12-21
    (`refs/new-*.full.jsonl` keep the raw results and sources).
- **Judge:** `harness/judge.mjs` (judge.v1, both orders, `--strict --floor-errored`), Haiku by default. The rubric is
  passed to the judge as notes.
  - Judge one language at a time: pass `--ids`, or a copy of the bench dir with only that language's questions.
    `--strict` stops when an id has no trace.
  - 3 v0.1 items (`grading.type` venue-list) are not judged, so English counts 147.
- **Not done:**
  - No held-out split.
  - No second-family (non-Claude) writer or critic. Every new item is Claude-written and Claude-checked.
  - `drafts/PACK-ISSUES.md` lists wrong or risky pack content found while writing. The packs are not fixed, apart from
    Vida prática 2027.01 (SAMU 192).
- **Tools:** `tools/` has the scripts used, as a record. Their paths point at the maintainer's machine.
- **Licence:** as the repository's data (CC BY 4.0). Reference answers may quote their cited pages.
