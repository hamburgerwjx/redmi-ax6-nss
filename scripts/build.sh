#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../work/tree"
export LC_ALL=C
jobs=${JOBS:-$(nproc)}
timing=../logs/timing.txt
printf 'Build times for %s (%s parallel jobs)\n' "$(cat ../logs/profile.txt)" "$jobs" > "$timing"
record_time() {
  local elapsed=$((SECONDS - $2))
  printf '%s %dm %02ds (%s)\n' "$1" "$((elapsed / 60))" "$((elapsed % 60))" "$3" | tee -a "$timing"
}
run_stage() {
  local stage=$1 start=$SECONDS
  echo "Starting $stage"
  shift
  if ! make "$@" >"../logs/$stage.log" 2>&1; then
    record_time "$stage" "$start" failed
    tail -n 70 "../logs/$stage.log"
    return 1
  fi
  record_time "$stage" "$start" ok
}
run_stage download -j8 download || run_stage download-retry -j3 download V=s
df -h .
# Show ongoing progress even when compiling a large host tool.
tail -n 0 -F ../logs/build.log 2>/dev/null | grep --line-buffered -E '^(make\[[123]\]:|ERROR:)' &
monitor=$!
trap 'kill "$monitor" 2>/dev/null || true' EXIT
run_stage build -j"$jobs" || run_stage retry -j1 V=s
start=$SECONDS
python3 ../../scripts/collect.py
record_time collect "$start" ok
