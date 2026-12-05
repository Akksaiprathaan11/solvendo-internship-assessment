#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -ne 3 ]; then
    echo "Usage: ./run.sh register_a.csv register_b.csv matches.csv" >&2
    exit 2
fi

SCRIPT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
PYTHON="${PYTHON:-python3}"

"$PYTHON" "$SCRIPT_DIR/run_matching.py" \
    --a "$1" \
    --b "$2" \
    --out "$3" \
    --top-k 48 \
    --threshold 85 \
    --margin 4
