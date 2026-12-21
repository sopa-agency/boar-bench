#!/usr/bin/env python3
"""Merge frozen old references (v0.1, v0.4 claude family, PT29) with the new v0.5 references into one file.
usage: python3 -I merge_refs.py <questions.public.jsonl> <out.jsonl> <new-refs.jsonl>...
Exits 1 when any question has no ok reference."""
import json, sys
from pathlib import Path
H = Path.home()
OLD = [H / "projects/boar-bench/bench/v0.1/refs/refs.jsonl", H / "projects/boar-bench/bench/v0.4/refs/v2/claude.jsonl",
       H / "Desktop/handoff/files/boar-bench-desktop-runner-20261201/pt-judge/bench/refs/refs.jsonl"]
qp, out, *new = sys.argv[1:]
ids = [json.loads(l)["id"] for l in open(qp) if l.strip()]
refs = {}
for f in OLD + [Path(p) for p in new]:
    for l in open(f):
        if l.strip():
            r = json.loads(l)
            if r.get("ok") and r["id"] in ids and r.get("answer"):
                refs.setdefault(r["id"], {"id": r["id"], "ok": True, "answer": r["answer"], "refFile": f.name if hasattr(f, "name") else str(f)})
miss = [i for i in ids if i not in refs]
with open(out, "w") as o:
    for i in ids:
        if i in refs:
            o.write(json.dumps(refs[i], ensure_ascii=False) + "\n")
print(len(refs), "refs;", len(miss), "missing", miss[:10])
sys.exit(1 if miss else 0)
