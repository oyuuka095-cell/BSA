#!/usr/bin/env bash
set -eu
cd "$HOME/BSA-FINAL"
for e in EXP-{01..12}; do
  [ -f "$e/current_run.txt" ] || continue
  r=$(cat "$e/current_run.txt")
  [[ "$r" = /* ]] || r="$e/$r"
  printf '\n===== %s =====\n' "$e"
  find "$r/results" -maxdepth 1 -name '*.csv' -printf '%f\n'
  [ ! -f "$r/results/windows.csv" ] || cat "$r/results/windows.csv"
done
