#!/bin/bash
# BOAR 2.3.0 (v2.3.0, integrate-23 worktree at ac493a20) on boar-bench v0.5, desktop GPU runner, style detailed.
# EN: English 2M + 10 English topic packs + mixed business + crypto v3.
# PT: Portuguese Encyclopedia (wiki-all-pt) + 10 Portuguese topic packs + Vida pratica 2027.01 (patched SAMU).
# usage: run.sh <name> <model.gguf> <en|pt> <request.json>
set -u
W="$(cd "$(dirname "$0")" && pwd)"; name=$1; model=$2; lang=$3; req=$4
cd /home/adam/projects/boar-worktrees/integrate-23/android-native || exit 1
export JAVA_HOME=/home/adam/jdk/jdk-17.0.14+7
if [ "$lang" = en ]; then
  T=/home/adam/.cache/boar-topic-en
  PACKS=/home/adam/.cache/boar-tiers/wiki-top2m-en-5500c-r2.sqlite:$(/bin/ls $T/*-r2-2026.12.sqlite | tr '\n' ':')/home/adam/.cache/boar-topic-packs/upload/mixed-business-en-topic-r2-2026.12.sqlite:/home/adam/.cache/boar-topic-packs/packs/topic-crypto-en.v3-published.sqlite
  KB=/home/adam/.cache/boar-desktop-runner/v05en_knowledge.db
else
  T=/home/adam/.cache/boar-topic-pt
  PACKS=/home/adam/.cache/boar-1m/wiki-all-pt-6000c-r2.sqlite:$(/bin/ls $T/*-r2-2026.12.sqlite | grep -v -e wiki-core-pt -e vida-pratica | tr '\n' ':')/home/adam/.cache/boar-pack-patch/wiki-vida-pratica-pt-topic-r2-2027.01.sqlite
  KB=/home/adam/.cache/boar-desktop-runner/v05pt_knowledge.db
fi
echo "packs: $PACKS"
LLAMA_CUDART=/home/adam/.local/share/eliza-toolchain/llama-b12823/cudart-llama-b12823-bin-ubuntu-cuda-12.8-x64 LLAMA_SERVER=/home/adam/.local/share/eliza-toolchain/llama-b12823/llama-b12823/llama-server engine/desktop/serve.sh "$model" 18081 || exit 1
BOAR_DESKTOP_SERVER=http://127.0.0.1:18081 BOAR_DESKTOP_MODEL="$model" BOAR_DESKTOP_PACKS="$PACKS" \
  BOAR_DESKTOP_KB="$KB" BOAR_DESKTOP_STYLE=detailed \
  engine/desktop/run.sh "$req" "$W/out-$name"
rc=$?
kill "$(cat "${XDG_RUNTIME_DIR:-${TMPDIR:-/tmp}}/boar-serve-18081.pid")"
exit $rc
