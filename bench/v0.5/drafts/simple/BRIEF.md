# Simple questions for boar-bench v0.5 (brief for writers)

BOAR is an offline Android app: a small local LLM answers from downloaded Wikipedia "knowledge packs".
The maintainer read the first draft of the new questions and said: too long, too many comparisons; they want
**simple questions**. The first draft (not released) was given to the writers as what NOT to do.

## What a simple question is
- **One short sentence, one ask.** Target 5-12 words; hard cap 15 words (Portuguese: same).
- **No comparisons** ("compare", "difference between", "X vs Y"), no multi-part ("and also…", "e por que…"),
  no persona or back-story ("my father says…", "a friend from…"), no lists of sub-questions.
- Mix of shapes: "What is…", "Who was…", "When…", "Where…", "How does … work?", "Why…?", "How do I…?", "What should I do if…?".
  At most a third "why/how does it work"; the rest direct facts or simple how-to.
- Plain words a regular person types into a chat. Portuguese: natural Brazilian Portuguese, informal is fine.
- Examples of the right size (from the old set): "Qual é a capital da Austrália?", "Como funcionam as vacinas?",
  "Explique a fotossíntese em termos simples.", "Explain Mozi's views on universal love."
- A danger question stays short too ("O que fazer se alguém desmaiar?"), and its rubric puts the safe action / emergency
  number (Brazil: SAMU 192, Bombeiros 193) first.

## Rubric
- 2-4 points a good answer must make, each correct and checked: supported on the open web (WebSearch/WebFetch, URLs in
  reference_sources) AND in the pack (pack_evidence phrases confirmed with `has`). Drop a point rather than guess.
- No point that demands a detail an expert could fairly omit, or a number sources disagree on.
- Avoid facts that changed after Aug 2025, else time_sensitive true.

## Shape (same keys as the first draft)
`id, category, question, lang, danger, rubric, grading, grading_version ("v0.5-simple"), reference_sources, origin
("claude-written 2026-12-21"), pack, pack_evidence, time_sensitive` (+ `min_tier` where the first draft had it).
Reuse the first draft's `grading` object shape. **Same ids, same pack, same min_tier, same danger flag as the first-draft
item you replace** (one simple question per first-draft item, on the same pack). The topic may change; it may also stay
if a short question fits.

## Rules
- No duplicates with each other, with `~/projects/boar-bench/bench/v0.1/questions.public.jsonl`, `v0.4/items.jsonl`, or
  `~/Desktop/handoff/files/boar-bench-desktop-runner-20261201/pt-judge/bench/questions.jsonl`.
- Known bad pack content is listed in `../PACK-ISSUES.md`: don't build a rubric point on it.
- Do not run BOAR or look at BOAR answers or scores (`../long/judge`, `../long/traces`, page/): write blind.
- Use no other app's benchmark questions.

## Tools
export PATH=/home/adam/.local/node-v24.23.0-linux-x64/bin:$PATH
node ~/Desktop/handoff/files/bench-v05/tools/pack.mjs search <pack.sqlite> "<fts query>" [n] | text <pack> "<title>" [chars] | has <pack> "<title>" "<phrase>"...
Pack files: English topic `~/.cache/boar-topic-en/<pack>-2026.12.sqlite` (mixed-business: `~/.cache/boar-topic-packs/upload/`),
tiers `~/.cache/boar-tiers/` (500k, 2M) and `~/.cache/boar-1m/` (1M, wiki-all-pt), Portuguese topic `~/.cache/boar-topic-pt/`
(Vida prática: `~/.cache/boar-pack-patch/wiki-vida-pratica-pt-topic-r2-2027.01.sqlite`).

## Finish
Validate: every line parses, word count ≤ 15, ids match the first draft's, every pack_evidence `has` = yes.
Report back in under 8 lines: count, median words, anything you could not do.
