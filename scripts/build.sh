#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../work/tree"
export LC_ALL=C
jobs=${JOBS:-$(nproc)}
run_stage() {
  local stage=$1
  shift
  if ! make "$@" >"../logs/$stage.log" 2>&1; then
    tail -n 70 "../logs/$stage.log"
    return 1
  fi
}
run_stage download -j8 download || run_stage download-retry -j3 download V=s
df -h .
# Show ongoing progress even when compiling a large host tool.
tail -n 0 -F ../logs/build.log 2>/dev/null | grep --line-buffered -E '^(make\[[123]\]:|ERROR:)' &
monitor=$!
trap 'kill "$monitor" 2>/dev/null || true' EXIT
run_stage build -j"$jobs" || run_stage retry -j1 V=s
python3 ../../scripts/collect.py
