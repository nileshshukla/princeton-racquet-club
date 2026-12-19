#!/bin/sh
# Serve docs/ at http://localhost:8765/princeton-racquet-club/ (same path as GitHub Pages).
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
D="$(mktemp -d)"; ln -s "$ROOT/docs" "$D/princeton-racquet-club"
cd "$D" && exec python3 -m http.server "${PRC_PORT:-8765}"
