#!/usr/bin/env bash
set -euo pipefail
cd "$HOME/BSA-FINAL/EXP-02"
run="$PWD/runs/20261209T043452Z"
test -d "$run/results"
mkdir -p "$run/evidence"
# Preserve the exact scripts and result CSVs, not raw PCAPs or tokens.
tar -czf "$run/evidence/EXP-02-original-scripts-results.tar.gz" \
  -C "$PWD" scripts/run_exp02.py \
  -C "$run" scripts results
sha256sum "$run/evidence/EXP-02-original-scripts-results.tar.gz"
