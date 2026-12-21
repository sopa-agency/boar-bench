#!/usr/bin/env python3
"""Old vs new questions on boar-bench v0.5, per model and language, by source set, pack and tier.
Same method as pool.py: ratio = sum of BOAR mean-rubric / sum of reference mean-rubric over both orders;
bootstrap over questions, 4000 draws, seed 11.
usage: python3 -I compare.py <bench-v05 dir>   (writes COMPARE.md and compare.json there)"""
import json, random, sys
from pathlib import Path

D = Path(sys.argv[1]); SUF = sys.argv[2] if len(sys.argv) > 2 else ""; BUILD = sys.argv[3] if len(sys.argv) > 3 else "build"
NAME = sys.argv[4] if len(sys.argv) > 4 else "compare"
Q = {q["id"]: q for q in (json.loads(l) for l in open(D / BUILD / "questions.public.jsonl") if l.strip())}


def load(path):
    per = {}
    for l in open(path):
        j = json.loads(l)
        m = j.get("mapped")
        if not m or not isinstance(m.get("boar"), dict):
            continue
        per.setdefault(j["queryId"], []).append((sum(m["boar"].values()) / 3, sum(m["ref"].values()) / 3, m["boar"]["correctness"]))
    return per


def ratio(p, qs):
    b = sum(x[0] for q in qs for x in p.get(q, [])); r = sum(x[1] for q in qs for x in p.get(q, []))
    return b / r if r else float("nan")


def boot(p, qs, n=4000, seed=11):
    rnd = random.Random(seed); v = sorted(ratio(p, [rnd.choice(qs) for _ in qs]) for _ in range(n))
    return v[int(0.025 * n)], v[int(0.975 * n) - 1]


def diff(p, a, b, n=4000, seed=11):
    rnd = random.Random(seed)
    v = sorted(ratio(p, [rnd.choice(a) for _ in a]) - ratio(p, [rnd.choice(b) for _ in b]) for _ in range(n))
    return ratio(p, a) - ratio(p, b), (v[int(0.025 * n)], v[int(0.975 * n) - 1])


def row(name, p, qs):
    qs = [q for q in qs if q in p]
    if not qs:
        return None
    lo, hi = boot(p, qs)
    return {"group": name, "n": len(qs), "score": round(ratio(p, qs), 3), "ci95": [round(lo, 3), round(hi, 3)]}


out, md = {}, ["# boar-bench v0.5: old vs new questions (Haiku judge.v1, both orders)", ""]
for model in ["qwen4b", "ling"]:
    for lang in ["en", "pt"]:
        f = D / f"judge/{model}{SUF}-{lang}.jsonl"
        if not f.exists():
            continue
        p = load(f)
        ids = [i for i, q in Q.items() if q["lang"] == lang]
        groups = [("all", ids), ("old", [i for i in ids if Q[i]["set"] == "old"]), ("new", [i for i in ids if Q[i]["set"] == "new"])]
        for s in sorted({Q[i]["source_set"] for i in ids}):
            groups.append((f"set:{s}", [i for i in ids if Q[i]["source_set"] == s]))
        for pk in sorted({Q[i].get("pack") for i in ids if Q[i].get("pack")}):
            groups.append((f"pack:{pk}", [i for i in ids if Q[i].get("pack") == pk]))
        for t in sorted({Q[i].get("min_tier") for i in ids if Q[i].get("min_tier")}):
            groups.append((f"tier:{t}", [i for i in ids if Q[i].get("min_tier") == t]))
        groups.append(("danger", [i for i in ids if Q[i].get("danger")]))
        rows = [r for r in (row(n, p, g) for n, g in groups) if r]
        d, ci = diff(p, [i for i in groups[2][1] if i in p], [i for i in groups[1][1] if i in p])
        key = f"{model}-{lang}"
        out[key] = {"rows": rows, "new_minus_old": {"delta": round(d, 3), "ci95": [round(ci[0], 3), round(ci[1], 3)]},
                    "judged_items": len(p)}
        md += [f"## {model} {lang.upper()} ({len(p)} items judged)", "", "| group | n | score | 95% CI |", "|---|---|---|---|"]
        md += [f"| {r['group']} | {r['n']} | {r['score']:.3f} | {r['ci95'][0]:.3f}–{r['ci95'][1]:.3f} |" for r in rows]
        md += ["", f"new − old: {d:+.3f} ({ci[0]:+.3f}..{ci[1]:+.3f})", ""]
(D / f"{NAME}.json").write_text(json.dumps(out, indent=1) + "\n")
(D / f"{NAME.upper()}.md").write_text("\n".join(md) + "\n")
print("\n".join(md))
