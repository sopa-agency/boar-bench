#!/bin/bash
# Simple v0.5: GPU runs (Qwen3 4B, Ling; EN then PT, one at a time) while Opus+web references for the new items run
# (EN and PT in parallel); then merge references per language, traces, and the Haiku judge (two at a time). Resumable.
set -u
cd "$(dirname "$0")/.."
export PATH=/home/adam/.local/node-v24.23.0-linux-x64/bin:$PATH
M=/home/adam/.local/share/boar-test-models
runs() {
  for lang in en pt; do
    [ -n "$(/bin/ls run/out-qwen4b-s-$lang/eval-*.jsonl 2>/dev/null)" ] || run/run.sh qwen4b-s-$lang $M/qwen3-4b-instruct-2507-q4km.gguf $lang "$PWD/run/request-s-$lang.json" > run/qwen4b-s-$lang.log 2>&1 || return 1
    [ -n "$(/bin/ls run/out-ling-s-$lang/eval-*.jsonl 2>/dev/null)" ] || run/run.sh ling-s-$lang $M/ling-3.0-tiny-q4_0.gguf $lang "$PWD/run/request-s-$lang.json" > run/ling-s-$lang.log 2>&1 || return 1
  done
}
runs & r=$!
node tools/gen_refs.mjs build-s/questions.public.jsonl refs/refs-s-new-en.jsonl --lang en > refs/gen-s-en.log 2>&1 & a=$!
node tools/gen_refs.mjs build-s/questions.public.jsonl refs/refs-s-new-pt.jsonl --lang pt > refs/gen-s-pt.log 2>&1 & b=$!
wait $r; rr=$?; wait $a; ra=$?; wait $b; rb=$?
echo "runs exit $rr, refs en $ra, pt $rb"; [ $rr -eq 0 ] && [ $ra -eq 0 ] && [ $rb -eq 0 ] || exit 2
for lang in en pt; do
  python3 -I tools/merge_refs.py build-s-$lang/questions.public.jsonl refs/refs-s-$lang.jsonl refs/refs-s-new-$lang.jsonl || exit 3
  for m in qwen4b ling; do
    python3 -I tools/to-traces.py "$(/bin/ls run/out-$m-s-$lang/eval-*.jsonl | grep -v manifest | head -1)" build-s/questions.public.jsonl > traces/$m-s-$lang.jsonl
  done
done
j() { node ~/projects/boar-bench/harness/judge.mjs --traces traces/$1-s-$2.jsonl --out judge/$1-s-$2.jsonl --bench build-s-$2 --refs refs/refs-s-$2.jsonl --judge-model haiku --strict --floor-errored > judge/$1-s-$2.log 2>&1; echo "$1-s-$2 exit $?"; }
j qwen4b en & j ling en & wait
j qwen4b pt & j ling pt & wait
echo "ALL DONE $(date -u)"
