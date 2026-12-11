#!/usr/bin/env bash
# Export existing experiment folders, without running or changing experiments.
set -euo pipefail
ROOT="${1:-$HOME/BSA-FINAL}"
OUT="${2:-$HOME/BSA-EXP00-12-originals-$(date -u +%Y%m%dT%H%M%SZ).tar.gz}"
cd "$ROOT"
dirs=()
for i in $(seq -w 0 12); do
  if [[ -d "EXP-$i" ]]; then dirs+=("EXP-$i"); else printf 'MISSING: EXP-%s\n' "$i" >&2; fi
done
((${#dirs[@]})) || exit 1
umask 077
tar -czf "$OUT" -- "${dirs[@]}"
tar -tzf "$OUT" >/dev/null
sha256sum "$OUT"
printf 'PRIVATE ARCHIVE: %s\n' "$OUT"
printf 'Review credentials, tokens, PCAP and configs before sharing.\n'
