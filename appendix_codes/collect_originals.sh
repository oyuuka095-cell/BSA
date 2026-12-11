#!/usr/bin/env bash
set -euo pipefail
cd "$HOME/BSA-FINAL"
find EXP-* -type f \( -name '*.py' -o -name '*.sh' -o -name '*.flux' \) -print0 |
 tar --null -T - -czf "$HOME/BSA-original-scripts.tar.gz"
