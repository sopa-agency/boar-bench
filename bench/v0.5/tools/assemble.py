#!/usr/bin/env python3
"""Assemble boar-bench v0.5: EN 150 + PT 150 questions in one JSONL, with critic verdicts applied.

usage: python3 -I assemble.py <out-dir> [long|simple]
Writes <out-dir>/questions.public.jsonl and <out-dir>/ASSEMBLY.json (sources, counts, drops).
Old items keep their ids and text; set = "old" or "new" marks them for the old-vs-new comparison.
"""
import json, sys, hashlib
from pathlib import Path

HOME = Path.home()
V05 = HOME / "Desktop/handoff/files/bench-v05"
BB = HOME / "projects/boar-bench/bench"
PT29 = HOME / "Desktop/handoff/files/boar-bench-desktop-runner-20261201/pt-judge/bench/questions.jsonl"
NEW = [V05 / "pilot/questions.jsonl", V05 / "en-packs/questions.jsonl", V05 / "en-tiers/questions.jsonl",
       V05 / "pt-packs/questions.jsonl", V05 / "pt-general/questions.jsonl", V05 / "pt-replace/questions.jsonl"]


def jl(p):
    return [json.loads(l) for l in Path(p).read_text().splitlines() if l.strip()]


SIMPLE = [V05 / f"simple/{g}/questions.jsonl" for g in ["en", "pt-packs-a", "pt-packs-b", "pt-core", "pt-all"]]


def main(out, mode="long"):
    global NEW
    out = Path(out); out.mkdir(parents=True, exist_ok=True)
    crit = {}
    cfiles = [V05 / "CRITIQUE.jsonl", V05 / "CRITIQUE-tiers.jsonl", V05 / "pt-replace/CRITIQUE.jsonl"]
    if mode == "simple":
        NEW = SIMPLE; cfiles = [V05 / "simple/CRITIQUE-1.jsonl", V05 / "simple/CRITIQUE-2.jsonl"]
    for f in cfiles:
        if f.exists():
            for c in jl(f):
                crit[c["id"]] = c
    rows, drops, fixes = [], [], []

    for q in jl(BB / "v0.1/questions.public.jsonl"):
        q = dict(q); q["set"] = "old"; q["source_set"] = "v0.1"; rows.append(q)

    for i in jl(BB / "v0.4/items.jsonl"):
        if len(i["turns"]) != 1 or i["tags"].get("anchor_vexact"):
            continue
        rows.append({"id": i["id"], "category": i["type"], "question": i["turns"][0], "lang": "en",
                     "danger": bool(i["tags"].get("health_safety")), "rubric": i["checklist"],
                     "reference_sources": i.get("reference_sources", []), "family": i["family"],
                     "time_sensitive": bool(i["tags"].get("time_sensitive")), "set": "old", "source_set": "v0.4"})

    for q in jl(PT29):
        q = dict(q); q["set"] = "old"; q["source_set"] = "pt29"; rows.append(q)

    for f in NEW:
        if not f.exists():
            sys.exit(f"missing {f}")
        for q in jl(f):
            c = crit.get(q["id"])
            if c is None:
                sys.exit(f"no critic verdict for {q['id']}")
            if c["verdict"] == "drop":
                drops.append({"id": q["id"], "issues": c.get("issues", [])}); continue
            q = dict(q)
            if c["verdict"] == "fix":
                if c.get("fixed_rubric"):
                    q["rubric"] = c["fixed_rubric"]
                if c.get("fixed_question"):
                    q["question"] = c["fixed_question"]
                fixes.append(q["id"])
            if "fixed_time_sensitive" in c:
                q["time_sensitive"] = bool(c["fixed_time_sensitive"])
            q["set"] = "new"; q["source_set"] = f.parent.name; rows.append(q)

    ids = [r["id"] for r in rows]
    dup = {x for x in ids if ids.count(x) > 1}
    if dup:
        sys.exit(f"duplicate ids {sorted(dup)}")
    body = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows)
    (out / "questions.public.jsonl").write_text(body)
    count = {}
    for r in rows:
        k = f"{r['lang']}/{r['set']}"; count[k] = count.get(k, 0) + 1
    (out / "ASSEMBLY.json").write_text(json.dumps({
        "counts": count, "total": len(rows), "drops": drops, "fixed": fixes,
        "sha256": hashlib.sha256(body.encode()).hexdigest()}, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(count), len(rows), "drops", len(drops), "fixed", len(fixes))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "long")
