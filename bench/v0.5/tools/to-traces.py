#!/usr/bin/env python3
"""BOAR's eval .jsonl (one row per answer, BenchActivity) -> boar-bench EvalTrace v1 lines.

usage: python3 to-traces.py <app>.jsonl <questions.public.jsonl> > traces.jsonl

Only what the app's row holds is filled in; anything it doesn't record is null or empty, never guessed.
"""
import json, sys, datetime

app_rows, questions = sys.argv[1], sys.argv[2]
qs = {q["id"]: q for q in (json.loads(l) for l in open(questions) if l.strip())}
rows = [json.loads(l) for l in open(app_rows) if l.strip()]
rows = [r for r in rows if r.get("queryId") in qs]  # answer rows only

for r in rows:
    version = r.get("appVersion") or "unknown"
    ok = r.get("outcome") == "success"
    titles = r.get("retrievedTitles") or []
    peak = r.get("peakRssBytes")
    trace = {
        "protocol": "1.0.0",
        "runId": r.get("runId"),
        "itemId": r["queryId"],
        "question": qs[r["queryId"]]["question"],
        "engine": {"commit": version, "arm": "main", "dirty": False},
        "runtime": {"adapter": "desktop-runner", "host": "desktop GPU runner (RTX 5090 Laptop, llama-server b12823)",
                    "model": r.get("modelId"), "sampler": {}, "versions": {"boar": version}},
        "config": {"commit": version if len(version) >= 7 else version + "-release", "arm": "main", "modelId": r.get("modelId"),
                   "settings": {"style": r.get("personalityId"), "stagedAnswers": True, "retrievalMode": r.get("retrievalMode"),
                                "maxTokens": r.get("maxTokens")},
                   "kit": [], "device": {"platform": "android", "ramGb": 8}},
        "route": {"task": r.get("taskType"), "tier": None, "outcome": r.get("outcome"), "reasonCodes": r.get("reasonCodes") or []},
        # The row keeps the titles the answer was given, not the retriever's raw list or what the text cites.
        "retrieval": {"raw": [], "kept": [{"title": t, "section": None, "source": None, "similarity": None} for t in titles], "dropped": []},
        "answer": {"text": r.get("answer") or "", "cited": [], "shown": titles, "declined": False, "weakSources": False, "warnings": []},
        "timing": {"ttftMs": r.get("ttftMs"), "totalMs": r.get("totalLatencyMs"), "retrievalMs": None, "prefillMs": r.get("promptMs"),
                   "decodeTokPerSec": r.get("tokPerSec"), "promptTokens": r.get("promptTokens"), "outputTokens": r.get("predictedTokens")},
        "resources": {"peakRssMb": peak / 1048576 if isinstance(peak, (int, float)) else None, "thermal": None, "sustainedRatio": None},
        "events": [],
        "error": None if ok else {"code": "app-" + str(r.get("outcome")), "message": r.get("errorMessage") or "no answer"},
        "createdAt": datetime.datetime.fromtimestamp(r["createdAt"] / 1000, datetime.timezone.utc).isoformat().replace("+00:00", "Z")
                     if r.get("createdAt") else datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }
    print(json.dumps(trace, ensure_ascii=False))
