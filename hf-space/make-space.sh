#!/usr/bin/env bash
# Usage: hf-space/make-space.sh <output-dir>
# Assembles a Hugging Face Space repo (Dockerfile + services) into <output-dir>.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; ROOT="$(dirname "$HERE")"; OUT="$1"
mkdir -p "$OUT"
rsync -a --delete --exclude '.venv' --exclude '__pycache__' --exclude '*.db' --exclude 'uploads/*' --exclude '.env' "$ROOT/services/" "$OUT/services/"
cp "$HERE/Dockerfile" "$HERE/start.sh" "$HERE/README.md" "$OUT/"
echo "Space repo assembled in $OUT"
